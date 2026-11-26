"""live-sync: discover, classify, propose, and safely ingest edits made by other Wikisource editors.

    rh.py live-sync scan [PAGES|BOOKS…] [--index INDEX] [--ignore-user USER] [--out DIR]
                         [--state FILE] [--since TS] [--full-history] [--delay S] [--update-state]
    rh.py live-sync propose BUNDLE_DIR [PAGES…] [--out DIR] [--repo R] [--xml X]
                            [--no-odr] [--no-xml] [--verify-ocr] [--include-all]
    rh.py live-sync apply QUEUE_DIR [BOOKS…] [--write] [--only ID,…] [--accept-pages N,…]
                          [--skip-pages N,…] [--regen] [--update-frozen] [--repo R] [--xml X]
                          [--fixes D] [--state FILE] [--allow-loss/--allow-shift … --reason …]
    rh.py live-sync mark PAGES --status accepted|rejected|wikisource-only|deferred
                         [--revid N] [--reason TEXT] [--state FILE] [--index INDEX]
    rh.py live-sync mark --from-bundle DIR --only-ws-only [--state FILE] [--reason TEXT]
    rh.py live-sync status [--state FILE] [--bundle DIR]

Read-only against en.wikisource (never posts, never reverts another editor's change: RULES §7.2).
All data writes go through the fixes ledger (`rh.py fix apply` / `fixes.apply`), holding the data
lock and using `jsonfmt.write_like()` (RULES §6.2, §6.5).
"""
from dataclasses import dataclass, field
import datetime
import difflib
import json
from pathlib import Path
import re
import sys
import tempfile
import time

from . import config, fidelity, fixes, fixlive, lint, loc as locmod, paths, reconcile, sources, text, wikifetch, wikipost
from .jsonfmt import write_like
from .lock import data_lock, lock_path

DEFAULT_IGNORE_USERS = ('Sokonok',)
_PQ_RE = re.compile(r'<pagequality\s+level="(\d+)"\s+user="([^"]*)"\s*/?>')
_PARTS_RE = re.compile(r'^(<noinclude>.*?</noinclude>)(.*)(<noinclude>.*?</noinclude>\n?)$', re.S)
_LAYOUT_WRAP_TPLS = frozenset({
    'c', 'center', 'block center', 'smallrefs', 'float center', 'right', 'left',
})
_SIZE_TPLS = frozenset({
    'larger', 'x-larger', 'xx-larger', 'xxx-larger', 'smaller', 'x-smaller', 'large', 'small',
})
_LAYOUT_DROP_TPLS = frozenset({
    'nop', 'sidenotes begin', 'sidenotes end', 'br', 'dhr', 'rule', 'gap', 'clear',
})
_MARGIN_TPLS = frozenset({'outside l', 'outside r', 'outside rl', 'marginnote'})
_PRINT_MARKS_RE = re.compile(r'[*∷‖†⊣]')
_TYPO_RE = re.compile(r"(?<!')''(?!')|⟨SC:[^⟩]*⟩|⟨GRC:[^⟩]*⟩|⟨SUP:[^⟩]*⟩|⟨SIZE:[^⟩]*⟩")
_VERSE_TAG_RE = re.compile(r'⟨V:\d+:\d+⟩')
_MN_TAG_RE = re.compile(r'⟨MN:[^⟩]*⟩')


# ---- ProofreadPage quality helpers ----

def extract_pagequality(wikitext):
    """Return (level: int | None, user: str) from <pagequality level="..." user="..." />."""
    m = _PQ_RE.search(wikitext or '')
    return (int(m.group(1)), m.group(2)) if m else (None, '')


def split_page(wikitext):
    """Split a Page: wikitext into (header, body, footer). Falls back to ('', wikitext, '')."""
    t = text.nfc(wikitext or '')
    m = _PARTS_RE.match(t)
    if m:
        return m.group(1), m.group(2), m.group(3)
    return '', t, ''


# ---- Classification: wikisource-only vs substantive ----

@dataclass
class EditClassification:
    kind: str  # 'identical' | 'pagequality-only' | 'wikisource-only' | 'substantive'
    categories: list = field(default_factory=list)
    pq_before: tuple = (None, '')
    pq_after: tuple = (None, '')
    pq_upgraded: bool = False
    pq_downgraded: bool = False
    fidelity_findings: list = field(default_factory=list)

    def to_dict(self):
        return {
            'kind': self.kind,
            'categories': list(self.categories),
            'pq_before': {'level': self.pq_before[0], 'user': self.pq_before[1]},
            'pq_after': {'level': self.pq_after[0], 'user': self.pq_after[1]},
            'pq_upgraded': self.pq_upgraded,
            'pq_downgraded': self.pq_downgraded,
            'fidelity_findings': list(self.fidelity_findings),
        }


def _semantic_body(body):
    """Canonical representation of body text that strips pure Wikisource layout/page-break markup
    while preserving 1582 orthography ({{ls}}->ſ), italics (''), small caps, Greek, print marks,
    verse numbers, and margin-note text (independent of L/R side or template name)."""
    s = text.wiki_to_ls(text.nfc(body))
    s = re.sub(r'<br\s*/?>', ' ', s, flags=re.I)
    s = re.sub(r'<nowiki\s*/>', '', s, flags=re.I)
    s = _expand_semantic_templates(s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def _expand_semantic_templates(s):
    out, pos = [], 0
    for start, end, name, args_str in fixlive._find_templates(s):
        out.append(s[pos:start])
        if name in _LAYOUT_DROP_TPLS:
            out.append(' ')
        elif name in ('hws', 'hwe'):
            parts = fixlive._split_top_pipes(args_str)
            pos_args = [p for p in parts if not re.match(r'^\s*[a-zA-Z][\w-]*\s*=', p)]
            frag = _expand_semantic_templates(pos_args[0]) if pos_args else ''
            full = _expand_semantic_templates(pos_args[1]) if len(pos_args) > 1 else ''
            title_val = ''
            for p in parts:
                mt = re.match(r'^\s*title\s*=(.*)$', p, re.S)
                if mt:
                    title_val = mt.group(1).strip()
                    break
            # Ignore pure layout params like hyph=- while preserving frag, full word, and title=
            out.append(f'⟨HW:{frag}|{full}|{title_val}⟩')
        elif name in ('dropinitial', 'di'):
            parts = fixlive._split_top_pipes(args_str)
            # Also capture {{verse|...}} if nested inside fl=
            for p in parts[1:]:
                if 'verse|' in p.lower():
                    out.append(_expand_semantic_templates(p))
            out.append(parts[0] if parts else '')
        elif name == 'verse':
            mc = fixlive._CHAP_PARAM.search(args_str)
            mv = fixlive._VERSE_PARAM.search(args_str)
            if mc and mv:
                out.append(f' ⟨V:{int(mc.group(1))}:{int(mv.group(1))}⟩ ')
            else:
                out.append(f' ⟨V:{args_str}⟩ ')
        elif name == 'verseline':
            parts = fixlive._split_top_pipes(args_str)
            if len(parts) >= 2 and parts[0].strip().isdigit() and parts[1].strip().isdigit():
                out.append(f' ⟨V:{int(parts[0].strip())}:{int(parts[1].strip())}⟩ ')
            else:
                out.append(f' ⟨V:{args_str}⟩ ')
        elif name in _MARGIN_TPLS:
            inner = fixlive._margin_note_inner(name, args_str)
            inner_sem = re.sub(r'\s+', ' ', _expand_semantic_templates(inner)).strip()
            out.append(f' ⟨MN:{inner_sem}⟩ ')
        elif name == 'sc':
            parts = fixlive._split_top_pipes(args_str)
            inner = _expand_semantic_templates(parts[0] if parts else '')
            out.append(f'⟨SC:{inner}⟩')
        elif name == 'lang':
            parts = fixlive._split_top_pipes(args_str)
            lang = (parts[0] if parts else '').strip()
            inner = _expand_semantic_templates(parts[1] if len(parts) > 1 else '')
            out.append(f'⟨GRC:{inner}⟩' if lang == 'grc' else f'⟨LANG:{lang}:{inner}⟩')
        elif name == 'sup':
            parts = fixlive._split_top_pipes(args_str)
            inner = _expand_semantic_templates(parts[0] if parts else '')
            out.append(f'⟨SUP:{inner}⟩')
        elif name in _SIZE_TPLS:
            parts = fixlive._split_top_pipes(args_str)
            pos_args = [p for p in parts if not re.match(r'^\s*[a-zA-Z][\w-]*\s*=', p)]
            inner = _expand_semantic_templates(pos_args[0] if pos_args else '')
            out.append(f'⟨SIZE:{name}:{inner}⟩')
        elif name in _LAYOUT_WRAP_TPLS:
            parts = fixlive._split_top_pipes(args_str)
            # First positional arg
            pos_args = [p for p in parts if not re.match(r'^\s*[a-zA-Z][\w-]*\s*=', p)]
            inner = pos_args[0] if pos_args else ''
            out.append(_expand_semantic_templates(inner))
        elif name == '+-':
            # e.g. {{+-|e|n}} used on front matter pages for macrons
            out.append(s[start:end])
        else:
            out.append(s[start:end])
        pos = end
    out.append(s[pos:])
    return ''.join(out)


def classify_edit(before_wiki, after_wiki):
    """Classify a Wikisource edit from before_wiki -> after_wiki."""
    a = text.nfc(before_wiki or '')
    b = text.nfc(after_wiki or '')
    pq_a = extract_pagequality(a)
    pq_b = extract_pagequality(b)
    pq_up = (pq_b[0] is not None and pq_a[0] is not None and pq_b[0] > pq_a[0]) or (pq_a[0] is None and pq_b[0] is not None)
    pq_down = pq_b[0] is not None and pq_a[0] is not None and pq_b[0] < pq_a[0]

    findings = [
        {'feature': f.feature, 'kind': f.kind, 'before': f.before, 'after': f.after}
        for f in fidelity.compare(a, b)
    ]

    if a == b:
        return EditClassification('identical', [], pq_a, pq_b, pq_up, pq_down, findings)

    if text.pagequality_bare(a) == text.pagequality_bare(b):
        cats = ['pagequality'] if pq_a != pq_b else []
        return EditClassification('pagequality-only', cats, pq_a, pq_b, pq_up, pq_down, findings)

    ha, ba, fa = split_page(a)
    hb, bb, fb = split_page(b)
    cats = []
    if pq_a != pq_b:
        cats.append('pagequality')
    if text.pagequality_bare(ha) != text.pagequality_bare(hb):
        cats.append('header')
    if fa.strip() != fb.strip():
        cats.append('footer')

    sa, sb = _semantic_body(ba), _semantic_body(bb)
    if sa == sb and not findings:
        if ba != bb:
            cats.append('layout')
        return EditClassification('wikisource-only', cats, pq_a, pq_b, pq_up, pq_down, findings)
    if sa == sb and findings:
        cats.append('fidelity')
        return EditClassification('substantive', cats, pq_a, pq_b, pq_up, pq_down, findings)

    # Substantive change: determine fine-grained categories
    if _MN_TAG_RE.findall(sa) != _MN_TAG_RE.findall(sb):
        cats.append('margin-note')
    if _VERSE_TAG_RE.findall(sa) != _VERSE_TAG_RE.findall(sb):
        cats.append('verse-marker')
    if _PRINT_MARKS_RE.findall(sa) != _PRINT_MARKS_RE.findall(sb):
        cats.append('print-mark')
    if _TYPO_RE.findall(sa) != _TYPO_RE.findall(sb):
        cats.append('typography')

    # Word-level diff: distinguish pure 1582 orthography vs wording/content text
    wa_body, na_notes = fixlive._extract_body_and_notes(a)
    wb_body, nb_notes = fixlive._extract_body_and_notes(b)
    words_a = [w for w, _ in wa_body] + [w for _, ws in na_notes for w in ws]
    words_b = [w for w, _ in wb_body] + [w for _, ws in nb_notes for w in ws]
    if words_a != words_b:
        has_orth, has_text = False, False
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, words_a, words_b, autojunk=False).get_opcodes():
            if tag == 'equal':
                continue
            if fixlive.is_spelling_only(words_a[i1:i2], words_b[j1:j2]):
                has_orth = True
            else:
                has_text = True
        if has_text:
            cats.append('text')
        if has_orth:
            cats.append('orthography')

    if not any(c in cats for c in ('text', 'orthography', 'typography', 'margin-note', 'print-mark', 'verse-marker')):
        cats.append('text')

    return EditClassification('substantive', cats, pq_a, pq_b, pq_up, pq_down, findings)


# ---- Incremental State Management ----

def load_state(path, index=wikifetch.INDEX, strict_index=False):
    p = Path(path)
    if not p.exists():
        return {'version': 1, 'index': index, 'last_scan': None, 'pages': {}}
    data = json.loads(p.read_text())
    existing_index = data.get('index')
    if strict_index and existing_index and index and existing_index != index:
        raise ValueError(
            f'state file {p} tracks index {existing_index!r}, not {index!r}; '
            f'pass a separate --state FILE for {index!r}'
        )
    if 'pages' not in data:
        data['pages'] = {}
    return data


def save_state(path, state):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    ordered = {
        'version': state.get('version', 1),
        'index': state.get('index', wikifetch.INDEX),
        'last_scan': state.get('last_scan'),
        'pages': {str(k): state['pages'][str(k)] for k in sorted(state['pages'], key=lambda x: int(x))},
    }
    p.write_text(json.dumps(ordered, indent=2, ensure_ascii=False) + '\n')


def page_watermark(page, state, manifest, index=wikifetch.INDEX):
    """Return (watermark_revid, reviewed_revid, manifest_revid) for page."""
    st = state.get('pages', {}).get(str(page), {})
    reviewed = int(st.get('reviewed_revid') or 0)
    checked = int(st.get('checked_revid') or 0)
    man_rev = int(manifest.get(str(page), {}).get('revid') or 0) if index == wikifetch.INDEX else 0
    return max(reviewed, checked, man_rev), reviewed, man_rev


def record_decision(state, page, revid, status, user='', note='', entries=None, date=None):
    """Record a review decision for a page/revision in state.

    Only accepted, rejected, and wikisource-only advance reviewed_revid; deferred keeps the edit
    pending so it will not be silently skipped on future scans.
    """
    valid = ('accepted', 'rejected', 'wikisource-only', 'deferred')
    if status not in valid:
        raise ValueError(f'unknown status {status!r}; expected one of {", ".join(valid)}')
    key = str(page)
    ent = dict(state.setdefault('pages', {}).get(key, {}))
    revid = int(revid)
    ent['status'] = status
    ent['decided_at'] = date or datetime.date.today().isoformat()
    if user:
        ent['user'] = user
    if note:
        ent['note'] = note
    if entries is not None:
        ent['entries'] = list(entries)
    if status in ('accepted', 'rejected', 'wikisource-only'):
        ent['reviewed_revid'] = max(int(ent.get('reviewed_revid') or 0), revid)
        ent['checked_revid'] = max(int(ent.get('checked_revid') or 0), revid)
    else:
        ent['deferred_revid'] = revid
    state['pages'][key] = ent
    return ent


# ---- Page / Book spec parsing ----

def parse_targets(specs, manifest=None, repo=None):
    """Parse page specs (1-800, 15,42, matthew, acts) into a sorted, deduplicated list of ints."""
    books = config.books(repo)
    if not specs:
        if manifest:
            return sorted(int(k) for k in manifest if str(k).isdigit())
        return list(range(1, 801))
    nums = set()
    for sp in specs:
        for part in sp.split(','):
            part = part.strip()
            if not part:
                continue
            if part in books:
                b = books[part]
                nums.update(range(b.first, b.last + 1))
            elif '-' in part and all(x.isdigit() for x in part.split('-', 1)):
                a, b = map(int, part.split('-', 1))
                nums.update(range(a, b + 1))
            elif part.isdigit():
                nums.add(int(part))
            else:
                raise ValueError(f'unknown page range or book: {part!r}')
    return sorted(nums)


# ---- Phase 1 & 2 Discovery ----

def scan_pages(
    nums,
    index=wikifetch.INDEX,
    ignore_users=DEFAULT_IGNORE_USERS,
    state=None,
    manifest=None,
    since=None,
    full_history=False,
    delay=0.2,
    repo=None,
    fetcher=None,
):
    """Discover all unreviewed edits made by users not in ignore_users across `nums`.

    Two-phase strategy:
      1. Batch metadata-only head scan (50 pages/request) compared against manifest + state watermarks.
      2. Revision history fetch ONLY for pages whose head revid moved past watermark (or has an
         unreviewed non-ignored head revision).

    Returns a structured dict suitable for JSON serialization (`scan.json`) plus in-memory texts.
    """
    ignore_set = {u.strip() for u in ignore_users if u.strip()}
    state = state if state is not None else {'version': 1, 'index': index, 'pages': {}}
    manifest = manifest if manifest is not None else (sources.manifest() if index == wikifetch.INDEX else {})
    api = fetcher or wikifetch

    heads = api.fetch_heads(nums, index=index, delay=delay)
    to_inspect = []
    missing = []
    skipped_unchanged = 0

    for n in nums:
        h = heads.get(n)
        if h is None:
            missing.append(n)
            continue
        wm, reviewed, man_rev = page_watermark(n, state, manifest, index)
        live_revid = h['revid']
        live_user = h['user']
        if not full_history and wm > 0 and live_revid <= wm:
            if live_user in ignore_set or reviewed >= live_revid:
                skipped_unchanged += 1
                continue
        to_inspect.append((n, h, wm, reviewed, man_rev))

    findings = []
    texts = {}  # {n: {'before': str, 'after': str, 'live': str}}
    ignored_only_advances = {}  # {n: live_revid}

    for idx_i, (n, head, wm, reviewed, man_rev) in enumerate(to_inspect):
        if delay and idx_i > 0:
            time.sleep(delay)
        stop_revid = 0 if full_history else wm
        # If we need the exact manifest rev itself (unreviewed non-ignored rev equal to man_rev), step one further back
        if not full_history and reviewed == 0 and man_rev > 0 and head['revid'] == man_rev and head['user'] not in ignore_set:
            stop_revid = max(0, man_rev - 1)
        hist = api.fetch_history(n, index=index, stop_revid=stop_revid, since=since, delay=delay)
        if not hist:
            continue

        # Determine strict cutoff for which revisions are unreviewed
        if full_history:
            cutoff = 0
        elif reviewed > 0:
            cutoff = reviewed
        elif man_rev > 0:
            if head['revid'] == man_rev and head['user'] not in ignore_set:
                cutoff = man_rev - 1
            else:
                cutoff = man_rev
        else:
            cutoff = 0

        # hist is newest -> oldest; partition unreviewed non-ignored revisions into contiguous runs
        # so an interleaved ignored-user (Sokonok) revision is NEVER mixed into a human edit diff.
        by_revid = {r['revid']: r for r in hist}
        runs = []
        cur_run = []
        for r in reversed(hist):
            if r['revid'] <= cutoff:
                continue
            if since and r['timestamp'] < since:
                continue
            if r['user'] in ignore_set:
                if cur_run:
                    runs.append(cur_run)
                    cur_run = []
            else:
                cur_run.append(r)
        if cur_run:
            runs.append(cur_run)

        other_revs = [r for run in runs for r in run]
        if not other_revs:
            # All new revisions since watermark were by ignored users (e.g., Sokonok)
            ignored_only_advances[n] = hist[0]['revid']
            continue

        # Ensure we have the `before` baseline content for every contiguous non-ignored run
        missing_parents = [
            run[0].get('parentid', 0)
            for run in runs
            if run[0].get('parentid', 0) and run[0].get('parentid', 0) not in by_revid
        ]
        if missing_parents:
            by_revid.update(api.fetch_revids(missing_parents, delay=delay))

        latest_live = hist[0]
        latest_live_text = latest_live['content']

        # Build per-run records and classify each run independently (never mixing interleaved Sokonok edits)
        run_records = []
        run_texts = []
        rev_records = []
        best_cls = None
        kind_rank = {'identical': 0, 'pagequality-only': 1, 'wikisource-only': 2, 'substantive': 3}
        for run_idx, run in enumerate(runs):
            r_base_id = run[0].get('parentid', 0)
            r_base_txt = by_revid[r_base_id]['content'] if r_base_id in by_revid else ''
            r_head_rev = run[-1]
            r_head_txt = r_head_rev['content']
            r_cls = classify_edit(r_base_txt, r_head_txt)
            if best_cls is None or kind_rank[r_cls.kind] >= kind_rank[best_cls.kind]:
                best_cls = r_cls
            run_records.append({
                'run_index': run_idx,
                'base_revid': r_base_id,
                'head_revid': r_head_rev['revid'],
                'users': sorted({r['user'] for r in run}),
                'classification': r_cls.to_dict(),
            })
            run_texts.append({'before': r_base_txt, 'after': r_head_txt})
            for r in run:
                pid = r.get('parentid', 0)
                pcontent = by_revid[pid]['content'] if pid in by_revid else ''
                pq_b = extract_pagequality(pcontent)
                pq_a = extract_pagequality(r['content'])
                rev_records.append({
                    'revid': r['revid'],
                    'parentid': pid,
                    'run_index': run_idx,
                    'user': r['user'],
                    'timestamp': r['timestamp'],
                    'comment': r.get('comment', ''),
                    'before_pq': {'level': pq_b[0], 'user': pq_b[1]},
                    'after_pq': {'level': pq_a[0], 'user': pq_a[1]},
                    'diff_url': f'https://en.wikisource.org/w/index.php?diff={r["revid"]}',
                })

        # Primary before/after correspond to the latest non-ignored run (identical to the only run when len(runs)==1)
        last_run_rec = run_records[-1]
        base_revid = last_run_rec['base_revid']
        head_rev = runs[-1][-1]
        base_text = run_texts[-1]['before']
        head_text = run_texts[-1]['after']
        cls = best_cls
        frozen = bool(manifest.get(str(n), {}).get('source') == 'frozen') if index == wikifetch.INDEX else False
        book = fixlive.book_of(n, repo) if index == wikifetch.INDEX else None
        xml_books = fixlive.xml_books_for_page(n, repo) if index == wikifetch.INDEX else []

        findings.append({
            'page': n,
            'title': f'Page:{index}/{n}',
            'book': book,
            'xml_books': xml_books,
            'frozen': frozen,
            'base_revid': base_revid,
            'head_revid': head_rev['revid'],
            'latest_live_revid': latest_live['revid'],
            'latest_live_user': latest_live['user'],
            'superseded_by_ignored': latest_live['revid'] != head_rev['revid'],
            'has_interleaved_ignored': len(runs) > 1,
            'runs': run_records,
            'users': sorted({r['user'] for r in other_revs}),
            'revisions': rev_records,
            'classification': cls.to_dict(),
        })
        texts[n] = {'before': base_text, 'after': head_text, 'live': latest_live_text, 'runs': run_texts}

    return {
        'meta': {
            'index': index,
            'scanned_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'pages_scanned': len(nums),
            'missing_pages': len(missing),
            'skipped_unchanged': skipped_unchanged,
            'inspected_history': len(to_inspect),
            'ignored_only_advances': ignored_only_advances,
            'ignore_users': sorted(ignore_set),
        },
        'pages': findings,
    }, texts


def _unified_diff(a, b, label_a, label_b, max_lines=60):
    lines = list(difflib.unified_diff(
        (a or '').splitlines(),
        (b or '').splitlines(),
        fromfile=label_a,
        tofile=label_b,
        lineterm='',
    ))
    if len(lines) > max_lines:
        return '\n'.join(lines[:max_lines]) + f'\n... ({len(lines) - max_lines} more diff lines truncated)'
    return '\n'.join(lines)


def write_scan_bundle(out_dir, scan_data, texts):
    """Write a self-contained review bundle to out_dir (compatible with propose and fix propose-live)."""
    out = Path(out_dir)
    (out / 'pages').mkdir(parents=True, exist_ok=True)
    (out / 'scan.json').write_text(json.dumps(scan_data, indent=2, ensure_ascii=False) + '\n')

    revs_compat = {}
    md_lines = [
        f'# Wikisource Live Edits Scan Report ({scan_data["meta"]["index"]})',
        '',
        f'- Scanned at: `{scan_data["meta"]["scanned_at"]}`',
        f'- Pages scanned: `{scan_data["meta"]["pages_scanned"]}` '
        f'(unchanged skipped: `{scan_data["meta"]["skipped_unchanged"]}`, '
        f'history inspected: `{scan_data["meta"]["inspected_history"]}`, '
        f'missing: `{scan_data["meta"]["missing_pages"]}`)',
        f'- Ignored users: `{", ".join(scan_data["meta"]["ignore_users"])}`',
        f'- Pages with non-ignored edits: `{len(scan_data["pages"])}`',
        '',
    ]

    for item in scan_data['pages']:
        n = item['page']
        t = texts[n]
        (out / 'pages' / f'{n}.before.wiki').write_text(t['before'])
        (out / 'pages' / f'{n}.after.wiki').write_text(t['after'])
        (out / 'pages' / f'{n}.live.wiki').write_text(t['live'])
        for r_idx, rt in enumerate(t.get('runs') or []):
            if len(t.get('runs') or []) > 1:
                (out / 'pages' / f'{n}.run{r_idx}.before.wiki').write_text(rt['before'])
                (out / 'pages' / f'{n}.run{r_idx}.after.wiki').write_text(rt['after'])
        # Legacy fixlive compatibility: <n>.wiki and revs.json
        (out / f'{n}.wiki').write_text(t['after'])
        last_r = item['revisions'][-1]
        revs_compat[str(n)] = {
            'revid': last_r['revid'],
            'parentid': item['base_revid'],
            'user': last_r['user'],
            'timestamp': last_r['timestamp'],
            'comment': last_r['comment'],
        }

        cls = item['classification']
        tag = cls['kind']
        cats = ', '.join(cls['categories']) or 'none'
        frozen_s = ' [FROZEN]' if item['frozen'] else ''
        sup_s = f' [SUPERSEDED BY {item["latest_live_user"]} rev {item["latest_live_revid"]}]' if item['superseded_by_ignored'] else ''
        md_lines.append(f'## Page {n} ({item["book"] or "front/back"}){frozen_s} — `{tag}` ({cats}){sup_s}')
        md_lines.append('')
        for r in item['revisions']:
            pq_b = r['before_pq']
            pq_a = r['after_pq']
            pq_s = f' (PQ {pq_b["level"]}→{pq_a["level"]} {pq_a["user"]})' if pq_b != pq_a else ''
            md_lines.append(
                f'- [rev {r["revid"]}]({r["diff_url"]}) by **{r["user"]}** at `{r["timestamp"]}`{pq_s}: '
                f'{r["comment"] or "(no edit summary)"}'
            )
        if cls['fidelity_findings']:
            md_lines.append('')
            for f in cls['fidelity_findings']:
                md_lines.append(f'- **FIDELITY ALERT**: `{f["feature"]}:{f["kind"]}` ({f["before"]} → {f["after"]})')
        if item.get('has_interleaved_ignored') and t.get('runs'):
            md_lines.append('')
            md_lines.append(f'- **NOTE**: {len(t["runs"])} separate non-ignored edit runs (interleaved ignored-user edit excluded from diffs)')
            for r_rec, rt in zip(item.get('runs', []), t['runs']):
                diff_txt = _unified_diff(rt['before'], rt['after'], f'rev-{r_rec["base_revid"]}', f'rev-{r_rec["head_revid"]}')
                if diff_txt:
                    md_lines.extend(['', f'### Run {r_rec["run_index"] + 1} (`{r_rec["base_revid"]}→{r_rec["head_revid"]}`)', '', '```diff', diff_txt, '```'])
        else:
            diff_txt = _unified_diff(t['before'], t['after'], f'rev-{item["base_revid"]}', f'rev-{item["head_revid"]}')
            if diff_txt:
                md_lines.extend(['', '```diff', diff_txt, '```'])
        md_lines.append('')

    (out / 'revs.json').write_text(json.dumps(revs_compat, indent=1, ensure_ascii=False) + '\n')
    (out / 'report.md').write_text('\n'.join(md_lines) + '\n')
    return out


# ---- Offline OCR verification hint ----

def _ocr_hint(book, page, old_text, new_text, ocr_cache):
    """Cheap offline hint from local Transkribus/Vision/Tesseract OCR (never reads scan images)."""
    if not book:
        return None
    if book not in ocr_cache:
        by_src = {}
        for src in ('transkribus', 'vision', 'tesseract'):
            try:
                by_src[src] = sources.ocr_by_page(book, src)
            except Exception:
                by_src[src] = {}
        ocr_cache[book] = by_src

    old_f = ' '.join(text.fold_word(w) for w in re.sub(r'<[^>]+>', ' ', old_text).split() if text.fold_word(w))
    new_f = ' '.join(text.fold_word(w) for w in re.sub(r'<[^>]+>', ' ', new_text).split() if text.fold_word(w))
    if not old_f or not new_f or old_f == new_f:
        return None

    votes = []
    for src, pages_map in ocr_cache[book].items():
        ptxt = pages_map.get(page, '')
        if not ptxt:
            continue
        folded_page = ' '.join(text.fold_word(w) for w in ptxt.split() if text.fold_word(w))
        has_old = old_f in folded_page
        has_new = new_f in folded_page
        if has_new and not has_old:
            votes.append(f'{src}:new')
        elif has_old and not has_new:
            votes.append(f'{src}:old')
    return ', '.join(votes) if votes else None


# ---- Proposal Queue Generation ----

def build_proposals(
    bundle_dir,
    pages=None,
    repo=None,
    xml_path=None,
    use_odr=True,
    use_xml=True,
    verify_ocr=False,
    include_all=False,
):
    """Build a multi-target reviewable proposal queue from a scan bundle (or legacy fetch dir)."""
    bundle = Path(bundle_dir)
    repo_p = Path(repo) if repo else paths.REPO
    manifest = sources.manifest() if repo_p == paths.REPO else {}

    scan_file = bundle / 'scan.json'
    if scan_file.exists():
        scan = json.loads(scan_file.read_text())
        page_items = scan['pages']
        index_name = scan['meta'].get('index', wikifetch.INDEX)
    else:
        # Legacy fetch dir fallback: revs.json + <n>.wiki
        revs = json.loads((bundle / 'revs.json').read_text())
        index_name = wikifetch.INDEX
        page_items = []
        for k in sorted(revs, key=lambda x: int(x)):
            n = int(k)
            r = revs[k]
            live_txt = (bundle / f'{n}.wiki').read_text()
            comm_txt = sources.committed_page(n) if (paths.PAGES / f'{n}.wiki').exists() else ''
            cls = classify_edit(comm_txt, live_txt)
            page_items.append({
                'page': n,
                'title': f'Page:{index_name}/{n}',
                'book': fixlive.book_of(n, repo_p if repo_p != paths.REPO else None),
                'xml_books': fixlive.xml_books_for_page(n, repo_p if repo_p != paths.REPO else None),
                'frozen': bool(manifest.get(str(n), {}).get('source') == 'frozen'),
                'base_revid': r.get('parentid', 0),
                'head_revid': r['revid'],
                'latest_live_revid': r['revid'],
                'latest_live_user': r['user'],
                'superseded_by_ignored': False,
                'users': [r['user']],
                'revisions': [{
                    'revid': r['revid'],
                    'parentid': r.get('parentid', 0),
                    'user': r['user'],
                    'timestamp': r.get('timestamp', ''),
                    'comment': r.get('comment', ''),
                    'diff_url': f'https://en.wikisource.org/w/index.php?diff={r["revid"]}',
                }],
                'classification': cls.to_dict(),
            })

    if pages:
        want = set(pages)
        page_items = [it for it in page_items if it['page'] in want]

    xml_text = None
    if use_xml:
        xp = Path(xml_path) if xml_path else (sources.xml_path() if repo_p == paths.REPO else None)
        if xp and xp.exists():
            xml_text = xp.read_text()

    orig_stores, odr_stores, taken = {}, {}, {}
    ocr_cache = {}
    entries_by_book = {}  # {book: [Entry]}
    entry_meta = {}       # {entry.id: {page, fidelity_warnings, ocr_hint, diff_url, user, comment}}
    unplaced = []
    ws_only_pages = []
    frozen_updates = []
    notes = []

    def get_taken(bk):
        if bk not in taken:
            ledger = (repo_p / 'wikisource/1582-rhemes-nt/fixes' / f'{bk}.jsonl') if repo_p != paths.REPO else (paths.FIXES / f'{bk}.jsonl')
            taken[bk] = {e.id for e in fixes.load_ledger(bk, ledger.parent)} if ledger.exists() else set()
        return taken[bk]

    for item in page_items:
        n = item['page']
        cls = item['classification']
        kind = cls['kind']
        if kind in ('identical', 'pagequality-only', 'wikisource-only') and not include_all:
            ws_only_pages.append({
                'page': n,
                'book': item.get('book'),
                'frozen': item.get('frozen', False),
                'head_revid': item['head_revid'],
                'users': item['users'],
                'kind': kind,
                'categories': cls['categories'],
                'pq_before': cls.get('pq_before'),
                'pq_after': cls.get('pq_after'),
                'diff_url': item['revisions'][-1]['diff_url'],
            })
            continue

        before_p = bundle / 'pages' / f'{n}.before.wiki'
        after_p = bundle / 'pages' / f'{n}.after.wiki'
        before_txt = before_p.read_text() if before_p.exists() else (
            sources.committed_page(n) if (paths.PAGES / f'{n}.wiki').exists() else ''
        )
        after_txt = after_p.read_text() if after_p.exists() else (bundle / f'{n}.wiki').read_text()

        book = item.get('book')
        xbooks = item.get('xml_books') or fixlive.xml_books_for_page(n, repo_p if repo_p != paths.REPO else None)
        frozen = bool(item.get('frozen'))
        last_rev = item['revisions'][-1]

        orig_st, odr_st = None, None
        if book and not frozen:
            if book not in orig_stores:
                orig_root = repo_p / fixes.ROOTS['odr-original']
                if (orig_root / f'{book}.json').exists():
                    orig_stores[book] = locmod.load_store(orig_root, book)
                else:
                    orig_stores[book] = None
                odr_root = repo_p / fixes.ROOTS['odr']
                if use_odr and (odr_root / f'{book}.json').exists():
                    odr_stores[book] = locmod.load_store(odr_root, book)
                else:
                    odr_stores[book] = None
            orig_st, odr_st = orig_stores[book], odr_stores[book]

        # Collect existing IDs across relevant books so generated IDs never collide
        primary_bk = book or (xbooks[0] if xbooks else 'front')
        tset = get_taken(primary_bk)
        for xb in xbooks:
            tset |= get_taken(xb)

        # Build per-run (before, after, rev_meta) pairs so interleaved ignored-user revisions are never mixed
        run_specs = []
        if item.get('has_interleaved_ignored') and item.get('runs'):
            for r_rec in item['runs']:
                r_idx = r_rec['run_index']
                r_kind = r_rec.get('classification', {}).get('kind', 'substantive')
                if r_kind in ('identical', 'pagequality-only', 'wikisource-only') and not include_all:
                    continue
                rb = bundle / 'pages' / f'{n}.run{r_idx}.before.wiki'
                ra = bundle / 'pages' / f'{n}.run{r_idx}.after.wiki'
                if rb.exists() and ra.exists():
                    r_revs = [r for r in item['revisions'] if r.get('run_index') == r_idx]
                    run_specs.append((
                        rb.read_text(),
                        ra.read_text(),
                        r_revs[-1] if r_revs else last_rev,
                        r_rec['base_revid'],
                        r_rec['head_revid'],
                    ))
        if not run_specs:
            run_specs = [(before_txt, after_txt, last_rev, item['base_revid'], item['head_revid'])]

        for r_before, r_after, r_meta, r_base_id, r_head_id in run_specs:
            res = fixlive.propose_live_multi(
                n, r_after, r_before, r_meta,
                orig_store=orig_st, odr_store=odr_st, xml_text=xml_text,
                book=book if not frozen else None, xml_books=xbooks, taken=tset,
            )
            notes.extend(res.notes)

            for e in res.entries:
                ebk = e.book
                get_taken(ebk).add(e.id)
                entries_by_book.setdefault(ebk, []).append(e)
                fid_warns = [p for t in e.target for p in fixes._fidelity(e, t)]
                val_errs = fixes.validate(e, set(), ebk)
                hint = _ocr_hint(book, n, str(e.old), str(e.new), ocr_cache) if verify_ocr else None
                entry_meta[e.id] = {
                    'page': n,
                    'book': ebk,
                    'target': list(e.target),
                    'head_revid': item['head_revid'],
                    'run_head_revid': r_head_id,
                    'user': r_meta['user'],
                    'comment': r_meta.get('comment', ''),
                    'diff_url': r_meta['diff_url'],
                    'fidelity_warnings': fid_warns,
                    'validation_errors': val_errs,
                    'ocr_hint': hint,
                }

            for u in res.unplaced:
                ud = u.to_dict()
                ud['diff'] = _unified_diff(r_before, r_after, f'rev-{r_base_id}', f'rev-{r_head_id}', max_lines=30)
                unplaced.append(ud)

        if frozen:
            frozen_updates.append({
                'page': n,
                'head_revid': item['head_revid'],
                'users': item['users'],
                'after_file': str(after_p if after_p.exists() else (bundle / f'{n}.wiki')),
                'classification': cls,
                'diff_url': last_rev['diff_url'],
                'comment': last_rev.get('comment', ''),
            })

    queue = {
        'index': index_name,
        'bundle_dir': str(bundle.resolve()),
        'generated_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'entries_by_book': {bk: [e.to_dict() for e in es] for bk, es in sorted(entries_by_book.items())},
        'entry_meta': entry_meta,
        'unplaced': unplaced,
        'ws_only_pages': ws_only_pages,
        'frozen_updates': frozen_updates,
        'notes': notes,
        'scanned_pages': {str(it['page']): {'head_revid': it['head_revid'], 'users': it['users']} for it in page_items},
    }
    return queue, entries_by_book


def write_proposal_queue(out_dir, queue, entries_by_book):
    """Write queue.json, out_dir/fixes/<book>.jsonl, and review.md."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'queue.json').write_text(json.dumps(queue, indent=2, ensure_ascii=False) + '\n')
    fdir = out / 'fixes'
    fdir.mkdir(exist_ok=True)
    for bk, es in sorted(entries_by_book.items()):
        fixes.write_ledger(fdir / f'{bk}.jsonl', es)

    total_entries = sum(len(es) for es in entries_by_book.values())
    lines = [
        f'# Live-Edit Proposal Queue ({queue["index"]})',
        '',
        f'- Generated: `{queue["generated_at"]}`',
        f'- Proposed ledger entries: `{total_entries}` across `{len(entries_by_book)}` book(s)',
        f'- Unplaced / manual-review items: `{len(queue["unplaced"])}`',
        f'- Frozen page updates: `{len(queue["frozen_updates"])}`',
        f'- Wikisource-only / pagequality-only pages: `{len(queue["ws_only_pages"])}`',
        '',
    ]

    if entries_by_book:
        lines.append('## Proposed Ledger Entries')
        lines.append('')
        for bk, es in sorted(entries_by_book.items()):
            lines.append(f'### `{bk}` (`fixes/{bk}.jsonl`)')
            lines.append('')
            for e in es:
                m = queue['entry_meta'][e.id]
                tgts = ', '.join(e.target)
                lines.append(
                    f'- **`{e.id}`** (`{tgts}`) @ `{e.loc}` — p. {m["page"]} '
                    f'([rev {m["head_revid"]}]({m["diff_url"]}) by **{m["user"]}**)'
                )
                lines.append(f'  - `old` → `new`: `{e.old}` → `{e.new}`')
                if e.odr_new is not None:
                    lines.append(f'  - `odr`: `{e.odr_old or e.old}` → `{e.odr_new}`')
                if m.get('ocr_hint'):
                    lines.append(f'  - OCR hint: `{m["ocr_hint"]}`')
                for fw in m.get('fidelity_warnings', []):
                    lines.append(f'  - **FIDELITY GATE**: {fw}')
                for ve in m.get('validation_errors', []):
                    lines.append(f'  - **VALIDATION ERROR**: {ve}')
            lines.append('')

    if queue['frozen_updates']:
        lines.append('## Frozen Page Updates (require `--update-frozen`)')
        lines.append('')
        for fu in queue['frozen_updates']:
            lines.append(
                f'- Page {fu["page"]} ([rev {fu["head_revid"]}]({fu["diff_url"]}) by {", ".join(fu["users"])}): '
                f'`{fu["classification"]["kind"]}` ({", ".join(fu["classification"]["categories"])}) — {fu["comment"] or "(no summary)"}'
            )
            for f in fu['classification'].get('fidelity_findings', []):
                lines.append(f'  - **FIDELITY ALERT**: `{f["feature"]}:{f["kind"]}` ({f["before"]} → {f["after"]})')
        lines.append('')

    if queue['unplaced']:
        lines.append('## Unplaced / Cross-Markup Changes (Human / Scan Review Required)')
        lines.append('')
        for u in queue['unplaced']:
            lines.append(
                f'- **Page {u["page"]}** (`{u["kind"]}`, [rev {u["revid"]}]({u["diff_url"]}) by **{u["user"]}**): '
                f'`{u["before"]}` → `{u["after"]}`'
            )
            lines.append(f'  - Reason: {u["reason"]}')
            if u.get('comment'):
                lines.append(f'  - Edit summary: {u["comment"]}')
            if u.get('diff'):
                lines.extend(['', '```diff', u['diff'], '```'])
        lines.append('')

    if queue['ws_only_pages']:
        lines.append('## Wikisource-Only & ProofreadPage Quality Edits')
        lines.append('')
        for ws in queue['ws_only_pages']:
            pq_s = ''
            if ws.get('pq_before') != ws.get('pq_after'):
                pq_s = f' (PQ {ws["pq_before"]["level"]}→{ws["pq_after"]["level"]} {ws["pq_after"]["user"]})'
            lines.append(
                f'- Page {ws["page"]} ([rev {ws["head_revid"]}]({ws["diff_url"]}) by {", ".join(ws["users"])}): '
                f'`{ws["kind"]}` ({", ".join(ws["categories"])}){pq_s}'
            )
        lines.append('')

    if queue['notes']:
        lines.append('## Diagnostic Notes')
        lines.append('')
        for nt in queue['notes']:
            lines.append(f'- {nt}')
        lines.append('')

    (out / 'review.md').write_text('\n'.join(lines) + '\n')
    return out


# ---- Safe Review & Atomic Ingestion ----

def _parse_int_set(spec):
    if not spec:
        return set()
    out = set()
    for part in spec.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            a, b = map(int, part.split('-', 1))
            out.update(range(a, b + 1))
        else:
            out.add(int(part))
    return out


def ingest_queue(
    queue_dir,
    books=None,
    only_ids=None,
    accept_pages=None,
    skip_pages=None,
    write=False,
    regen=False,
    update_frozen=False,
    repo=None,
    xml_path=None,
    fixes_dir=None,
    state_path=None,
    overrides=None,
):
    """Dry-run or atomically ingest approved proposals from queue_dir into ledger, data, XML, and pages.

    Enforces:
      - Ledger schema validation (`fixes.validate`)
      - Zero conflicts and fidelity gate (`fixes.apply`, `E-loss`/`E-shift`)
      - XML well-formedness (`ET.fromstring`)
      - ProofreadPage quality preservation & fidelity gate on frozen pages
      - Atomic writes under `data_lock()` via `jsonfmt.write_like()`
    """
    qdir = Path(queue_dir)
    queue = json.loads((qdir / 'queue.json').read_text())
    repo_p = Path(repo) if repo else paths.REPO
    froot = Path(fixes_dir) if fixes_dir else (
        repo_p / 'wikisource/1582-rhemes-nt/fixes' if repo_p != paths.REPO else paths.FIXES
    )
    pages_dir = repo_p / 'wikisource/1582-rhemes-nt/pages' if repo_p != paths.REPO else paths.PAGES
    manifest_p = repo_p / 'wikisource/1582-rhemes-nt/manifest.json' if repo_p != paths.REPO else paths.MANIFEST
    manifest = json.loads(manifest_p.read_text()) if manifest_p.exists() else {}
    xml_p = Path(xml_path) if xml_path else sources.xml_path()
    ov = overrides or fidelity.Overrides([], [], '')

    entry_meta = queue.get('entry_meta', {})
    want_books = set(books) if books else None
    want_ids = set(only_ids) if only_ids else None
    want_pages = set(accept_pages) if accept_pages else None
    drop_pages = set(skip_pages) if skip_pages else set()

    # Load entries from queue/fixes/<book>.jsonl (so reviewer hand-edits to proposal files are respected!)
    selected_by_book = {}
    for bk, raw_list in queue.get('entries_by_book', {}).items():
        if want_books and bk not in want_books:
            continue
        f_jsonl = qdir / 'fixes' / f'{bk}.jsonl'
        if f_jsonl.exists():
            es = fixes.load_ledger(bk, qdir / 'fixes')
        else:
            es = [fixes.Entry.from_dict(d) for d in raw_list]
        kept = []
        for e in es:
            m = entry_meta.get(e.id, {})
            pg = m.get('page')
            if want_ids and e.id not in want_ids:
                continue
            if want_pages and pg is not None and pg not in want_pages:
                continue
            if pg is not None and pg in drop_pages:
                continue
            kept.append(e)
        if kept:
            selected_by_book[bk] = kept

    # Select frozen page updates
    selected_frozen = []
    if update_frozen:
        for fu in queue.get('frozen_updates', []):
            pg = fu['page']
            if want_pages and pg not in want_pages:
                continue
            if pg in drop_pages:
                continue
            if manifest and manifest.get(str(pg), {}).get('source') != 'frozen':
                continue
            selected_frozen.append(fu)

    result = {
        'written': False,
        'books': {},
        'frozen': [],
        'regenerated': {},
        'partial_pages': {},
        'xml_modified': False,
        'errors': [],
    }

    # Track every queued entry ID and unplaced item per page so partial ingestion never hides unreviewed work
    all_queued_ids_by_page = {}
    for eid, m in entry_meta.items():
        pg = m.get('page')
        if pg is not None:
            all_queued_ids_by_page.setdefault(pg, set()).add(eid)
    unplaced_pages = {u['page'] for u in queue.get('unplaced', []) if 'page' in u}
    frozen_queued_pages = {fu['page'] for fu in queue.get('frozen_updates', []) if 'page' in fu}

    # Preflight 1: validate & cumulatively dry-run ALL books against one shared Ctx (so cross-book XML edits interact!)
    existing_by_book = {}
    combined_by_book = {}
    new_only_by_book = {}
    preflight_ctx = fixes.Ctx(repo_p, xml_p)
    for bk, new_es in sorted(selected_by_book.items()):
        existing = fixes.load_ledger(bk, froot) if (froot / f'{bk}.jsonl').exists() else []
        existing_ids = {e.id for e in existing}
        to_add = [e for e in new_es if e.id not in existing_ids]
        combined = existing + to_add
        # Full ledger validation across existing + to_add
        all_ids = {e.id for e in combined}
        seen = set()
        val_errs = []
        for e in combined:
            val_errs += [f'{bk} {e.id}: {x}' for x in fixes.validate(e, seen, bk, all_ids)]
            seen.add(e.id)
        if val_errs:
            result['errors'].extend(val_errs)
            continue

        rows = fixes._run(combined, preflight_ctx)
        rep = fixes.Report(rows)
        existing_by_book[bk] = existing
        combined_by_book[bk] = combined
        new_only_by_book[bk] = to_add

        conflicts = [
            f'{bk} {r.entry.id}: {"; ".join(r.problems)}'
            for r in rep.rows if r.state == 'conflict'
        ]
        result['books'][bk] = {
            'new_entries': [e.id for e in to_add],
            'counts': rep.counts(),
            'conflicts': conflicts,
        }
        if conflicts:
            result['errors'].extend(conflicts)

    # Preflight 2: validate frozen page updates (fidelity + lint + pagequality preservation)
    frozen_prepared = []
    for fu in selected_frozen:
        pg = fu['page']
        dst = pages_dir / f'{pg}.wiki'
        src_text = text.nfc(Path(fu['after_file']).read_text())
        if dst.exists():
            cur_text = dst.read_text()
            # Never demote human proofreading level/user
            target_text = wikipost.preserve_pagequality(src_text, cur_text)
            refused = fidelity.refusals(pg, cur_text, target_text, ov, with_where=True)
            if refused:
                result['errors'].append(f'frozen page {pg}: REFUSED fidelity: {"; ".join(refused)}')
                continue
        else:
            target_text = src_text
        frozen_prepared.append((pg, dst, target_text, fu))
        result['frozen'].append({'page': pg, 'head_revid': fu['head_revid']})

    if result['errors'] or not write:
        return result

    # Atomic Write Phase: hold ONE data_lock around in-memory replay of all books, conflict check,
    # and all-or-nothing writes of JSON stores, XML, ledgers, frozen pages, and state.
    lp = (repo_p / '.odr-data.lock') if repo_p != paths.REPO else lock_path()
    applied_pages = {}  # {page: [entry_ids]}
    applied_frozen_pages = set()
    books_to_regen = []

    with data_lock(lp):
        shared_ctx = fixes.Ctx(repo_p, xml_p, lock=lp)
        all_rows = []
        ledgers_to_write = []
        for bk, combined in sorted(combined_by_book.items()):
            to_add = new_only_by_book[bk]
            if not to_add:
                continue
            rows = fixes._run(combined, shared_ctx)
            rep = fixes.Report(rows)
            if rep.counts()['conflict'] > 0:
                result['errors'].extend(
                    f'{bk} {r.entry.id}: {"; ".join(r.problems)}' for r in rep.rows if r.state == 'conflict'
                )
            all_rows.extend(rows)
            ledgers_to_write.append((bk, combined, to_add))

        if result['errors']:
            return result

        # All books verified conflict-free under lock -> commit JSON stores, XML, ledgers, and frozen pages
        if any(r.changed for r in all_rows):
            fixes._save(shared_ctx)
        if shared_ctx.xml_dirty:
            result['xml_modified'] = True

        for bk, combined, to_add in ledgers_to_write:
            froot.mkdir(parents=True, exist_ok=True)
            fixes.write_ledger(froot / f'{bk}.jsonl', combined)
            books_to_regen.append(bk)
            for e in to_add:
                pg = entry_meta.get(e.id, {}).get('page')
                if pg is not None:
                    applied_pages.setdefault(pg, []).append(e.id)

        for pg, dst, target_text, fu in frozen_prepared:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(target_text)
            applied_pages.setdefault(pg, [])
            applied_frozen_pages.add(pg)

        # Optional page regeneration for modified generated books (with fidelity guard + manifest status update)
        if regen and repo_p == paths.REPO and books_to_regen:
            all_books = config.books()
            regen_written = False
            for bk in sorted(books_to_regen):
                if bk not in all_books:
                    continue
                with tempfile.TemporaryDirectory() as tmp:
                    gen = reconcile.generate_book(bk, Path(tmp) / bk)
                    cfg = all_books[bk]
                    for n in range(cfg.first, cfg.last + 1):
                        src_p, dst_p = gen / f'{n}.wiki', pages_dir / f'{n}.wiki'
                        if not src_p.exists() or manifest.get(str(n), {}).get('source') == 'frozen':
                            continue
                        if dst_p.exists():
                            refused = fidelity.refusals(n, dst_p.read_text(), src_p.read_text(), ov, with_where=True)
                            if refused:
                                result['errors'].append(f'regen {bk} p.{n}: REFUSED fidelity: {"; ".join(refused)}')
                    if not result['errors']:
                        written = reconcile.write_pages(bk, gen, pages_dir, manifest)
                        result['regenerated'][bk] = written
                        if written:
                            regen_written = True
            if regen_written and manifest_p.exists():
                cur_manifest = json.loads(manifest_p.read_text())
                reconcile.mark_status(pages_dir, cur_manifest)
                write_like(manifest_p, cur_manifest)

        # Update incremental state ONLY for pages where all queued work was applied (never hide remaining/unplaced items)
        if state_path and applied_pages:
            st = load_state(state_path, index=queue.get('index', wikifetch.INDEX), strict_index=True)
            scanned = queue.get('scanned_pages', {})
            state_changed = False
            for pg, eids in sorted(applied_pages.items()):
                reasons = []
                remaining_ids = all_queued_ids_by_page.get(pg, set()) - set(eids)
                if remaining_ids:
                    reasons.append(f'{len(remaining_ids)} queued entry(ies) not selected')
                if pg in unplaced_pages:
                    reasons.append('page still has unplaced change(s)')
                if pg in frozen_queued_pages and pg not in applied_frozen_pages:
                    reasons.append('frozen page update not applied (missing --update-frozen)')
                if reasons:
                    result['partial_pages'][pg] = '; '.join(reasons)
                    continue
                sp = scanned.get(str(pg), {})
                revid = sp.get('head_revid', 0)
                users = ', '.join(sp.get('users', []))
                record_decision(st, pg, revid, 'accepted', user=users, entries=eids)
                state_changed = True
            if state_changed:
                save_state(state_path, st)

    result['written'] = True
    return result


# ---- CLI ----

def _opt(argv, name, default=None):
    if name not in argv:
        return argv, default
    i = argv.index(name)
    if i + 1 >= len(argv):
        raise ValueError(f'{name} requires a value')
    return argv[:i] + argv[i + 2:], argv[i + 1]


def _opt_multi(argv, name):
    out, vals = [], []
    i = 0
    while i < len(argv):
        if argv[i] == name:
            if i + 1 >= len(argv):
                raise ValueError(f'{name} requires a value')
            vals.extend(x.strip() for x in argv[i + 1].split(',') if x.strip())
            i += 2
        else:
            out.append(argv[i])
            i += 1
    return out, vals


def _flag(argv, name):
    if name not in argv:
        return argv, False
    return [a for a in argv if a != name], True


def _reject_unknown_flags(argv):
    bad = [a for a in argv if a.startswith('--')]
    if bad:
        raise ValueError(f'unknown option(s): {", ".join(bad)}')


def cmd_scan(argv):
    try:
        argv, index = _opt(argv, '--index', wikifetch.INDEX)
        argv, out_dir = _opt(argv, '--out')
        argv, state_opt = _opt(argv, '--state')
        argv, since = _opt(argv, '--since')
        argv, delay = _opt(argv, '--delay', '0.2')
        argv, repo = _opt(argv, '--repo')
        argv, ignore_list = _opt_multi(argv, '--ignore-user')
        argv, full_history = _flag(argv, '--full-history')
        argv, update_state = _flag(argv, '--update-state')
        _reject_unknown_flags(argv)
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2

    repo_p = Path(repo) if repo else paths.REPO
    if out_dir and fixes.forbidden_out(out_dir, repo_p):
        print(f'--out {out_dir}: bundles never go under fixes/ or static/data')
        return 2
    if index != wikifetch.INDEX and update_state and not state_opt:
        print(f'error: --update-state with alternate --index {index!r} requires --state FILE', file=sys.stderr)
        return 2

    state_p = Path(state_opt) if state_opt else paths.LIVE_STATE
    try:
        state = load_state(state_p, index=index, strict_index=bool(state_opt or update_state))
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2
    manifest = sources.manifest() if (index == wikifetch.INDEX and repo_p == paths.REPO) else {}
    ignore_users = ignore_list if ignore_list else list(DEFAULT_IGNORE_USERS)

    try:
        nums = parse_targets(argv, manifest=manifest, repo=repo_p if repo_p != paths.REPO else None)
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2

    scan_data, texts = scan_pages(
        nums,
        index=index,
        ignore_users=ignore_users,
        state=state,
        manifest=manifest,
        since=since,
        full_history=full_history,
        delay=float(delay),
        repo=repo_p if repo_p != paths.REPO else None,
    )

    meta = scan_data['meta']
    print(
        f'Scanned {meta["pages_scanned"]} pages of {index} '
        f'(unchanged: {meta["skipped_unchanged"]}, inspected: {meta["inspected_history"]}, '
        f'missing: {meta["missing_pages"]})'
    )
    by_kind = {}
    for item in scan_data['pages']:
        by_kind.setdefault(item['classification']['kind'], []).append(item)

    if not scan_data['pages']:
        print('No unreviewed edits by other users found.')
    else:
        for kind in ('substantive', 'wikisource-only', 'pagequality-only', 'identical'):
            items = by_kind.get(kind, [])
            if not items:
                continue
            print(f'\n{kind.upper()} ({len(items)} page(s)):')
            for it in items:
                cls = it['classification']
                last_r = it['revisions'][-1]
                cats = ','.join(cls['categories']) or '-'
                fid = f' [FIDELITY: {", ".join(f["feature"] + ":" + f["kind"] for f in cls["fidelity_findings"])}]' if cls['fidelity_findings'] else ''
                frz = ' [frozen]' if it['frozen'] else ''
                sup = f' [superseded by {it["latest_live_user"]}]' if it['superseded_by_ignored'] else ''
                print(
                    f'  p.{it["page"]:>3} ({it["book"] or "front/back"}{frz}) [{cats}] '
                    f'by {", ".join(it["users"])} rev {it["head_revid"]}{fid}{sup}  {last_r["diff_url"]}'
                )

    if out_dir:
        write_scan_bundle(out_dir, scan_data, texts)
        print(f'\nBundle written to {out_dir} (report: {Path(out_dir) / "report.md"})')

    if update_state:
        state['last_scan'] = meta['scanned_at']
        state['index'] = index
        for n, revid in meta['ignored_only_advances'].items():
            ent = dict(state.setdefault('pages', {}).get(str(n), {}))
            ent['checked_revid'] = max(int(ent.get('checked_revid') or 0), int(revid))
            state['pages'][str(n)] = ent
        save_state(state_p, state)
        print(f'State updated: {state_p}')

    return 0


def cmd_propose(argv):
    try:
        argv, out_dir = _opt(argv, '--out')
        argv, repo = _opt(argv, '--repo')
        argv, xml_opt = _opt(argv, '--xml')
        argv, no_odr = _flag(argv, '--no-odr')
        argv, no_xml = _flag(argv, '--no-xml')
        argv, verify_ocr = _flag(argv, '--verify-ocr')
        argv, include_all = _flag(argv, '--include-all')
        _reject_unknown_flags(argv)
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2

    if not argv:
        print('usage: rh.py live-sync propose BUNDLE_DIR [PAGES…] [--out DIR] [--repo R] [--xml X] [--no-odr] [--no-xml] [--verify-ocr]')
        return 2

    bundle = Path(argv[0])
    out_p = Path(out_dir) if out_dir else (bundle / 'proposals')
    repo_p = Path(repo) if repo else paths.REPO
    if fixes.forbidden_out(out_p, repo_p):
        print(f'--out {out_p}: proposals never go under fixes/ or static/data; review them, then apply')
        return 2

    pages = parse_targets(argv[1:], repo=repo_p if repo_p != paths.REPO else None) if argv[1:] else None
    queue, entries_by_book = build_proposals(
        bundle,
        pages=pages,
        repo=repo_p,
        xml_path=xml_opt,
        use_odr=not no_odr,
        use_xml=not no_xml,
        verify_ocr=verify_ocr,
        include_all=include_all,
    )
    write_proposal_queue(out_p, queue, entries_by_book)
    total = sum(len(es) for es in entries_by_book.values())
    print(
        f'Proposals written to {out_p}: {total} ledger entries across {len(entries_by_book)} book(s), '
        f'{len(queue["unplaced"])} unplaced, {len(queue["frozen_updates"])} frozen, '
        f'{len(queue["ws_only_pages"])} wikisource-only'
    )
    print(f'Review checklist: {out_p / "review.md"}')
    return 0


def cmd_apply(argv):
    try:
        ov = fidelity.parse_overrides(argv)
        argv = fidelity.strip_override_args(argv)
        argv, only_opt = _opt(argv, '--only')
        argv, accept_opt = _opt(argv, '--accept-pages')
        argv, skip_opt = _opt(argv, '--skip-pages')
        argv, repo = _opt(argv, '--repo')
        argv, xml_opt = _opt(argv, '--xml')
        argv, fixes_opt = _opt(argv, '--fixes')
        argv, state_opt = _opt(argv, '--state')
        argv, write = _flag(argv, '--write')
        argv, regen = _flag(argv, '--regen')
        argv, update_frozen = _flag(argv, '--update-frozen')
        _reject_unknown_flags(argv)
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2

    if not argv:
        print('usage: rh.py live-sync apply QUEUE_DIR [BOOKS…] [--write] [--only ID,…] [--accept-pages N,…] [--skip-pages N,…] [--regen] [--update-frozen]')
        return 2

    queue_dir = Path(argv[0])
    books = argv[1:] or None
    only_ids = [x.strip() for x in only_opt.split(',') if x.strip()] if only_opt else None
    accept_pages = _parse_int_set(accept_opt) if accept_opt else None
    skip_pages = _parse_int_set(skip_opt) if skip_opt else None
    state_p = Path(state_opt) if state_opt else (paths.LIVE_STATE if not repo else None)

    res = ingest_queue(
        queue_dir,
        books=books,
        only_ids=only_ids,
        accept_pages=accept_pages,
        skip_pages=skip_pages,
        write=write,
        regen=regen,
        update_frozen=update_frozen,
        repo=repo,
        xml_path=xml_opt,
        fixes_dir=fixes_opt,
        state_path=state_p,
        overrides=ov,
    )

    for bk, info in sorted(res['books'].items()):
        c = info['counts']
        print(f'{bk}: +{len(info["new_entries"])} new entries (pending {c["pending"]}, applied {c["applied"]}, conflict {c["conflict"]})')
    if res['frozen']:
        print(f'frozen pages: {[x["page"] for x in res["frozen"]]}')
    if res['regenerated']:
        for bk, pgs in sorted(res['regenerated'].items()):
            print(f'regenerated {bk}: {len(pgs)} page(s) updated {pgs}')
    for pg, why in sorted(res.get('partial_pages', {}).items()):
        print(f'NOTE: p.{pg} kept pending in state ({why})')
    for err in res['errors']:
        print(f'ERROR: {err}')
    if res['errors']:
        return 1
    if res['written']:
        print('Applied cleanly.')
        if res['xml_modified']:
            print('NOTE (RULES §6.4): A16049.xml was modified — update <revisionDesc> and README counts in original-douay-rheims-nt and run test_ledger_replay.py.')
    else:
        print('(dry run; pass --write to apply)')
    return 0


def cmd_mark(argv):
    try:
        argv, status = _opt(argv, '--status')
        argv, revid = _opt(argv, '--revid')
        argv, reason = _opt(argv, '--reason', '')
        argv, state_opt = _opt(argv, '--state')
        argv, index = _opt(argv, '--index', wikifetch.INDEX)
        argv, from_bundle = _opt(argv, '--from-bundle')
        argv, only_ws_only = _flag(argv, '--only-ws-only')
        _reject_unknown_flags(argv)
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2

    if index != wikifetch.INDEX and not state_opt:
        print(f'error: mark with alternate --index {index!r} requires --state FILE', file=sys.stderr)
        return 2
    state_p = Path(state_opt) if state_opt else paths.LIVE_STATE
    try:
        state = load_state(state_p, index=index, strict_index=True)
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2

    if from_bundle:
        scan = json.loads((Path(from_bundle) / 'scan.json').read_text())
        bundle_idx = scan['meta'].get('index', index)
        if state_p.exists() and state.get('index') and state['index'] != bundle_idx:
            print(f'error: state file {state_p} tracks {state["index"]!r}, not bundle index {bundle_idx!r}', file=sys.stderr)
            return 2
        state['index'] = bundle_idx
        count = 0
        for item in scan['pages']:
            kind = item['classification']['kind']
            if only_ws_only and kind not in ('pagequality-only', 'wikisource-only', 'identical'):
                continue
            st_val = status or ('wikisource-only' if kind in ('pagequality-only', 'wikisource-only', 'identical') else 'deferred')
            record_decision(
                state,
                item['page'],
                item['head_revid'],
                st_val,
                user=', '.join(item['users']),
                note=reason or f'{kind} ({", ".join(item["classification"]["categories"])})',
            )
            count += 1
        save_state(state_p, state)
        print(f'Marked {count} page(s) in {state_p}')
        return 0

    if not argv or not status or not revid:
        print('usage: rh.py live-sync mark PAGES --status accepted|rejected|wikisource-only|deferred --revid N [--reason TEXT] [--state FILE]')
        return 2

    nums = parse_targets(argv)
    for n in nums:
        record_decision(state, n, int(revid), status, note=reason)
    save_state(state_p, state)
    print(f'Marked {len(nums)} page(s) as {status} (rev {revid}) in {state_p}')
    return 0


def cmd_status(argv):
    try:
        argv, state_opt = _opt(argv, '--state')
        argv, bundle_opt = _opt(argv, '--bundle')
        _reject_unknown_flags(argv)
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2
    state_p = Path(state_opt) if state_opt else paths.LIVE_STATE
    state = load_state(state_p)
    counts = {}
    for ent in state.get('pages', {}).values():
        st = ent.get('status', 'checked-only')
        counts[st] = counts.get(st, 0) + 1
    print(f'State file: {state_p} (index: {state.get("index")}, last_scan: {state.get("last_scan") or "never"})')
    print('Tracked pages:', sum(counts.values()), counts)
    if bundle_opt:
        scan = json.loads((Path(bundle_opt) / 'scan.json').read_text())
        pending = []
        for it in scan['pages']:
            ent = state.get('pages', {}).get(str(it['page']), {})
            if int(ent.get('reviewed_revid') or 0) < it['head_revid']:
                pending.append(it)
        print(f'Bundle {bundle_opt}: {len(pending)}/{len(scan["pages"])} page(s) still unreviewed')
        for it in pending:
            print(f'  p.{it["page"]} ({it["classification"]["kind"]}) rev {it["head_revid"]} by {", ".join(it["users"])}')
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in ('scan', 'propose', 'apply', 'mark', 'status'):
        print(__doc__)
        return 2
    sub, rest = argv[0], argv[1:]
    return {
        'scan': cmd_scan,
        'propose': cmd_propose,
        'apply': cmd_apply,
        'mark': cmd_mark,
        'status': cmd_status,
    }[sub](rest)
