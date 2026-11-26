"""fix propose-live: another editor's change on a live Wikisource page, as proposed ledger entries.

    rh.py fix propose-live FETCH_DIR [PAGE…] [--out FILE] [--repo R] [--xml X] [--no-odr] [--no-xml]

Offline: reads a fetched page directory (FETCH_DIR/<n>.wiki and revs.json, or a live-sync
scan bundle) and compares each page with its baseline (committed wikisource/1582-rhemes-nt/pages/<n>.wiki
or the bundle's before-revision text). Maps substantive body and margin-note changes to:
  - odr-original (1582 orthography, NFC, literal ſ, vv, macrons, ligatures)
  - odr (modernised spelling via odr_old/odr_new when the change is content, not 1582 spelling)
  - xml (A16049.xml via xmlspan, handling <g ref="char:cmbAbbrStroke">̄</g>, <g ref="char:EOLhyphen"/>,
    <note>, <hi>, <foreign>, &amp;)

Never reverts the change, never writes data: proposals go to --out (not under fixes/ or
static/data) or stdout, for a person to check on the scan before appending (RULES §6.5, §7.2).
"""
from dataclasses import dataclass, field
from difflib import SequenceMatcher
import html
import json
from pathlib import Path
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

from . import config, fixderive, fixes, loc as locmod, paths, sources, syncodr, xmlspan
from .sources import committed_page
from .syncodr import TOKEN
from .text import fold_word, nfc, wiki_to_ls, wiki_to_plain

NOTE = 'check against the scan; add odr/xml targets if they apply'
TRIES = ((1, 1), (1, 0), (0, 1), (0, 0), (2, 2), (2, 0), (0, 2), (3, 3))  # context words (left, right)

_MARGIN_TPLS = frozenset({'outside l', 'outside r', 'outside rl', 'marginnote'})
_NOINC_RE = re.compile(r'<noinclude>.*?</noinclude>', re.S)
_VERSE_RE = re.compile(r'\{\{verse\|([^}]*)\}\}', re.I)
_CHAP_PARAM = re.compile(r'\bchapter\s*=\s*(\d+)')
_VERSE_PARAM = re.compile(r'\bverse\s*=\s*(\d+)')
_PRINT_MARKS = set('*∷‖†⊣')

# XML scanning regexes
_XML_MACRON = '<g ref="char:cmbAbbrStroke">\u0304</g>'
_XML_STROKE_RE = re.compile(r'<g\s+ref="char:cmbAbbrStroke"[^>]*>[^<]*</g>')
_XML_EOL_RE = re.compile(r'<g\s+ref="char:EOL(?:un)?hyphen"\s*/>\s*')
_XML_CHAP_RE = re.compile(r'<div\b[^>]*\bn="(\d+)"[^>]*\btype="chapter"|<div\b[^>]*\btype="chapter"[^>]*\bn="(\d+)"')
_XML_LABEL_RE = re.compile(r'<label\b[^>]*type="milestone"[^>]*>.*?</label>', re.S)
_XML_VERSE_NUM = re.compile(r'verse\s*</seg>\s*(\d+)')
_XML_TAG_RE = re.compile(r'<[^>]+>')


@dataclass
class UnplacedChange:
    page: int
    book: str | None
    kind: str  # 'body' | 'margin-note' | 'typography' | 'cross-markup' | 'frozen-only'
    before: str
    after: str
    reason: str
    revid: int = 0
    user: str = ''
    comment: str = ''
    diff_url: str = ''

    def format_line(self):
        return f'page {self.page}: "{self.before}" → "{self.after}" ({self.reason})'

    def to_dict(self):
        return {
            'page': self.page,
            'book': self.book,
            'kind': self.kind,
            'before': self.before,
            'after': self.after,
            'reason': self.reason,
            'revid': self.revid,
            'user': self.user,
            'comment': self.comment,
            'diff_url': self.diff_url,
        }


@dataclass
class ProposalResult:
    entries: list = field(default_factory=list)
    unplaced: list = field(default_factory=list)  # list[UnplacedChange]
    notes: list = field(default_factory=list)     # diagnostic hints (e.g. xml already matches / divergent)


@dataclass
class OdrMatch:
    status: str  # 'spelling-only' | 'already-matches' | 'proposed' | 'unplaced'
    old: str = ''
    new: str = ''
    reason: str = ''


@dataclass
class XmlMatch:
    status: str  # 'already-matches' | 'proposed' | 'divergent' | 'cross-markup' | 'unplaced'
    old: str = ''
    new: str = ''
    book: str = ''
    loc: str = ''
    snippet: str = ''
    reason: str = ''


def book_of(n, repo=None):
    for name, b in config.books(repo).items():
        if b.first <= n <= b.last:
            return name
    return None


def xml_books_for_page(n, repo=None):
    """Candidate xmlspan book key(s) for page n (handles front matter, inter-book tables, back matter)."""
    b = book_of(n, repo)
    if b is not None:
        return [b]
    bks = config.books(repo)
    if not bks:
        return ['front', 'back']
    first_page = min(x.first for x in bks.values())
    if n < first_page:
        return ['front']
    prev = [name for name, x in sorted(bks.items(), key=lambda kv: kv[1].first) if x.last < n]
    if prev:
        last_book = prev[-1]
        if last_book == 'apocalypse':
            return ['apocalypse', 'back']
        return [last_book]
    return ['front']


def _wiki_words(text):
    return [w for w in (x.replace("'''", '').replace("''", '') for x in wiki_to_plain(nfc(text)).split()) if w]


def _tokens(text):
    """[(start, end, word)] of a data text: its words without tags and marker spans."""
    return [(m.start(), m.end(), m.group()) for m in TOKEN.finditer(text) if not m.group().startswith('<')]


def _find(seq, toks, casefold=False):
    """Start indexes of seq in the token words."""
    words = [t[2] for t in toks]
    if not casefold:
        return [i for i in range(len(words) - len(seq) + 1) if words[i:i + len(seq)] == seq]
    seq_l = [w.lower() for w in seq]
    words_l = [w.lower() for w in words]
    return [i for i in range(len(words_l) - len(seq_l) + 1) if words_l[i:i + len(seq_l)] == seq_l]


def _place(a, i1, i2, data, ctx, verse_hint=None, note_only=False, casefold=False):
    """(rest, k, m1, m2, n) if a[i1-l:i2+r] stands once in one data text (narrowed by verse/note if needed)."""
    lo, hi = max(0, i1 - ctx[0]), min(len(a), i2 + ctx[1])
    if lo == hi:
        return None  # an insertion needs a word beside it
    seq = a[lo:hi]
    hits = [(rest, k) for rest, (_, toks) in data.items() for k in _find(seq, toks, casefold=casefold)]
    if len(hits) > 1 and note_only:
        nhits = [h for h in hits if any(m in h[0] for m in ('/note', '/cr', '/mn', '/n'))]
        if nhits:
            hits = nhits
    if len(hits) > 1 and verse_hint is not None:
        ch, vs = verse_hint
        vhits = [h for h in hits if h[0] == f'{ch}:{vs}' or h[0].startswith(f'{ch}:{vs}/') or h[0].startswith(f'{ch}:{vs}a')]
        if len(vhits) == 1:
            hits = vhits
        elif not vhits:
            chits = [h for h in hits if h[0].startswith(f'{ch}:')]
            if len(chits) == 1:
                hits = chits
    if len(hits) != 1:
        return None
    rest, k = hits[0]
    return rest, k, i1 - lo, i2 - lo, hi - lo


def _match_data_case(old_tok, new_word, preserve_caps):
    """When matching a {{sc|Iesvs}} wiki word against ALL-CAPS data (IESVS), keep ALL-CAPS in the data edit."""
    if not preserve_caps:
        return new_word
    letters = [c for c in old_tok if c.isalpha()]
    if len(letters) >= 2 and all(c.isupper() for c in letters):
        return new_word.upper()
    return new_word


def _edit(data, got, live_words, preserve_caps=False):
    """(rest, old, new) in the data's own text: the matched span, with the changed words replaced
    token by token (so tags between them stay), or as one run when nothing but spaces lies between.
    Widens context automatically if old is a substring of new or not unique."""
    rest, k, m1, m2, n = got
    text, toks = data[rest]
    k_lo, k_hi = k, k + n
    for _ in range(8):
        span = toks[k_lo:k_hi]
        if not span:
            return None
        s, e = span[0][0], span[-1][1]
        off = k - k_lo
        mid = span[off + m1:off + m2]
        if len(mid) == len(live_words):
            out, pos = [], s
            for (ts, te, old_tok), w in zip(mid, live_words):
                out += [text[pos:ts], _match_data_case(old_tok, w, preserve_caps)]
                pos = te
            new = ''.join(out) + text[pos:e]
        elif mid and '<' in text[mid[0][0]:mid[-1][1]]:
            return None  # a run of a different length across markup: left to a person
        elif mid:
            repl = [_match_data_case(mid[0][2], w, preserve_caps) for w in live_words]
            new = text[s:mid[0][0]] + ' '.join(repl) + text[mid[-1][1]:e]
            if not live_words:  # a deletion: also drop one space
                new = re.sub(r'  +', ' ', new).strip() if new.strip() else new
        elif off + m1 > 0:  # an insertion after span[off+m1-1]
            cut = span[off + m1 - 1][1]
            new = text[s:cut] + ' ' + ' '.join(live_words) + text[cut:e]
        else:  # an insertion before span[0]
            new = ' '.join(live_words) + ' ' + text[s:e]
        old = text[s:e]
        old, new = nfc(old), nfc(new)
        if old == new:
            return None
        if text.count(old) == 1 and old not in new:
            return rest, old, new
        # Widen context to resolve non-uniqueness or old-in-new
        can_l = k_lo > 0
        can_r = k_hi < len(toks)
        if not (can_l or can_r):
            return None
        if can_r:
            k_hi += 1
        if can_l and (old in new or text.count(old) != 1):
            k_lo -= 1
    return None


def propose_live(page, live, committed, rev, store, taken=None):
    """Backward-compatible single-target (odr-original) proposer: (entries, unplaced_strings)."""
    taken = set() if taken is None else taken
    a, b = _wiki_words(committed), _wiki_words(live)
    data = {rest: (c[k], _tokens(c[k])) for rest, c, k in locmod.iter_locs(store) if isinstance(c.get(k), str)}
    entries, unplaced = [], []
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        got = next((p for ctx in TRIES if (p := _place(a, i1, i2, data, ctx))), None)
        edit = _edit(data, got, b[j1:j2]) if got else None
        if not edit:
            unplaced.append(f'page {page}: "{" ".join(a[i1:i2])}" → "{" ".join(b[j1:j2])}"')
            continue
        rest, old, new = edit
        entries.append(fixes.Entry.from_dict({
            'id': fixderive._next_id(store.book, rest, taken), 'target': ['odr-original'],
            'loc': f'{store.book} {rest}', 'old': old, 'new': new,
            'evidence': f'wikisource rev {rev["revid"]} by {rev["user"]}',
            'date': (rev.get('timestamp') or '')[:10] or '1970-01-01', 'note': NOTE}))
    return entries, unplaced


# ---- Balanced template extraction & structured wiki splitting ----

def _find_templates(text):
    """Yield (start, end, name_lower, raw_args_str) for top-level {{...}} templates in text."""
    i, n = 0, len(text)
    while i < n:
        idx = text.find('{{', i)
        if idx < 0:
            break
        depth, j = 0, idx
        while j < n:
            if text[j:j + 2] == '{{':
                depth += 1
                j += 2
            elif text[j:j + 2] == '}}':
                depth -= 1
                j += 2
                if depth == 0:
                    inner = text[idx + 2:j - 2]
                    name, _, rest = inner.partition('|')
                    yield idx, j, name.strip().lower(), rest
                    i = j
                    break
            else:
                j += 1
        else:
            break


def _split_top_pipes(s):
    """Split template arguments on top-level | (ignoring nested {{...}} and [[...]])."""
    parts, cur, d_brace, d_brack = [], [], 0, 0
    i, n = 0, len(s)
    while i < n:
        two = s[i:i + 2]
        if two == '{{':
            d_brace += 1
            cur.append(two)
            i += 2
        elif two == '}}' and d_brace > 0:
            d_brace -= 1
            cur.append(two)
            i += 2
        elif two == '[[':
            d_brack += 1
            cur.append(two)
            i += 2
        elif two == ']]' and d_brack > 0:
            d_brack -= 1
            cur.append(two)
            i += 2
        elif s[i] == '|' and d_brace == 0 and d_brack == 0:
            parts.append(''.join(cur))
            cur = []
            i += 1
        else:
            cur.append(s[i])
            i += 1
    parts.append(''.join(cur))
    return parts


def _margin_note_inner(name, args_str):
    """Extract the note text from {{outside L|...}}, {{outside R|...}}, {{MarginNote|...}}."""
    parts = _split_top_pipes(args_str)
    if name == 'marginnote':
        # {{MarginNote|margin=left|...text...}} or positional
        pos = [p for p in parts if not re.match(r'^\s*(?:margin|style|class|align)\s*=', p, re.I)]
        txt = pos[-1] if pos else ''
    else:
        # outside L / R / RL: either 1=text or first positional arg
        txt = ''
        for p in parts:
            m = re.match(r'^\s*1\s*=(.*)$', p, re.S)
            if m:
                txt = m.group(1)
                break
        else:
            pos = [p for p in parts if not re.match(r'^\s*[a-zA-Z][\w-]*\s*=', p)]
            txt = pos[0] if pos else ''
    return re.sub(r'<nowiki\s*/>', '', txt)


def _strip_noinclude(wiki):
    """Return body outside leading/trailing <noinclude>...</noinclude> blocks."""
    return _NOINC_RE.sub('', nfc(wiki))


def _normalize_hws_hwe_and_layout(s):
    """Replace {{hws|prefix|...}} -> prefix, {{hwe|suffix|...}} -> suffix, {{dropinitial|X|...}} -> X,
    {{sc|...}} / {{sup|...}} -> inner text (keeping adjacent punctuation attached), {{br}}/{{nop}} -> space,
    while preserving {{ls}} as ſ."""
    s = wiki_to_ls(nfc(s))
    out, pos = [], 0
    for start, end, name, args_str in _find_templates(s):
        out.append(s[pos:start])
        if name in ('hws', 'hwe'):
            parts = _split_top_pipes(args_str)
            frag = parts[0] if parts else ''
            out.append(_normalize_hws_hwe_and_layout(frag))
        elif name in ('dropinitial', 'di'):
            parts = _split_top_pipes(args_str)
            out.append(parts[0] if parts else '')
        elif name in ('sc', 'sup'):
            parts = _split_top_pipes(args_str)
            out.append(_normalize_hws_hwe_and_layout(parts[0] if parts else ''))
        elif name in ('nop', 'sidenotes begin', 'sidenotes end', 'br', 'dhr', 'rule'):
            out.append(' ')
        elif name == 'lang':
            parts = _split_top_pipes(args_str)
            inner = parts[1] if len(parts) > 1 else (parts[0] if parts else '')
            out.append(_normalize_hws_hwe_and_layout(inner))
        elif name == 'verse':
            out.append(s[start:end])  # keep briefly for verse tracking
        else:
            out.append(s[start:end])
        pos = end
    out.append(s[pos:])
    return ''.join(out)


def _extract_body_and_notes(wiki):
    """Return (body_words_with_verse, notes_list).

    body_words_with_verse: [(word, verse_hint)] where verse_hint is (chapter, verse) or None.
    notes_list: [(verse_hint, [words])] for each margin note in reading order.
    """
    body = _strip_noinclude(wiki)
    body = _normalize_hws_hwe_and_layout(body)
    cur_verse = None
    body_chunks = []
    notes = []
    pos = 0
    for start, end, name, args_str in _find_templates(body):
        chunk = body[pos:start]
        if chunk:
            body_chunks.append((chunk, cur_verse))
        if name == 'verse':
            mc = _CHAP_PARAM.search(args_str)
            mv = _VERSE_PARAM.search(args_str)
            if mc and mv:
                cur_verse = (int(mc.group(1)), int(mv.group(1)))
        elif name in _MARGIN_TPLS:
            inner = _margin_note_inner(name, args_str)
            nwords = _wiki_words(_normalize_hws_hwe_and_layout(inner))
            notes.append((cur_verse, nwords))
            body_chunks.append((' ', cur_verse))
        else:
            body_chunks.append((body[start:end], cur_verse))
        pos = end
    if pos < len(body):
        body_chunks.append((body[pos:], cur_verse))

    # Merge contiguous chunks with the same verse_hint so word boundaries (e.g. dropinitial + {{sc|He}}) stay joined
    merged = []
    for txt, vh in body_chunks:
        if merged and merged[-1][1] == vh:
            merged[-1] = (merged[-1][0] + txt, vh)
        else:
            merged.append((txt, vh))

    words_with_verse = []
    for txt, vh in merged:
        for w in _wiki_words(txt):
            words_with_verse.append((w, vh))
    return words_with_verse, notes


# ---- Content vs 1582 spelling classification & ODR modernisation ----

def _content_key(w):
    """Semantic key that folds 1582 spelling (ſ/s, vv/w, u/v, i/j, macrons, final -e)
    while preserving digits, print marks (*, ∷, ‖, †, ⊣), and non-Latin script (e.g. Greek)."""
    sk = syncodr.spell_key(w)
    digits = ''.join(re.findall(r'\d+', w))
    marks = ''.join(c for c in w if c in _PRINT_MARKS)
    non_latin = ''.join(ch for ch in nfc(w).lower() if ch.isalpha() and ord(ch) > 0x024F)
    return (sk, digits, marks, non_latin)


def is_spelling_only(old_words, new_words):
    """True when old_words -> new_words differs only in 1582 orthography (not content/digits/marks)."""
    if not old_words or not new_words:
        return False
    ko = [_content_key(w) for w in old_words if any(_content_key(w))]
    kn = [_content_key(w) for w in new_words if any(_content_key(w))]
    return bool(ko) and ko == kn


def modernize_word(w):
    """Best-effort 1582 -> modern English spelling for proposed odr_new (reviewer always confirms)."""
    w = nfc(w).replace('ſ', 's')
    w = w.replace('VV', 'W').replace('Vv', 'W').replace('vv', 'w')
    w = w.replace('æ', 'ae').replace('œ', 'oe').replace('Æ', 'Ae').replace('Œ', 'Oe')
    # Expand nasal macrons (U+0304): m before b/m/p, else n
    d = unicodedata.normalize('NFD', w)
    out = []
    for idx, ch in enumerate(d):
        if ch in ('\u0304', '\u0303'):
            nxt = next((c for c in d[idx + 1:] if not unicodedata.combining(c)), '')
            out.append('m' if nxt and nxt.lower() in 'bmp' else 'n')
        else:
            out.append(ch)
    return nfc(''.join(out))


def map_odr_target(rest, orig_text, orig_toks, k, m1, m2, new_words, odr_store, odr_texts=None):
    """Map an odr-original change at `rest` to modernized `odr` (odr_old, odr_new)."""
    old_words = [t[2] for t in orig_toks[k + m1:k + m2]]
    if is_spelling_only(old_words, new_words):
        return OdrMatch('spelling-only', reason='1582 spelling/orthography only')
    if odr_store is None:
        return OdrMatch('unplaced', reason='no odr store loaded')
    if odr_texts is not None and rest in odr_texts:
        odr_text = odr_texts[rest]
    else:
        try:
            cont, key = locmod.resolve(odr_store, rest)
        except ValueError as ex:
            return OdrMatch('unplaced', reason=f'odr loc missing ({ex})')
        odr_text = cont.get(key)
    if not isinstance(odr_text, str):
        return OdrMatch('unplaced', reason='odr loc has no text')

    odr_toks = _tokens(odr_text)
    if not odr_toks:
        return OdrMatch('unplaced', reason='odr text empty')

    # Align orig_toks and odr_toks by content_key
    ko = [_content_key(t[2]) for t in orig_toks]
    km = [_content_key(t[2]) for t in odr_toks]
    sm = SequenceMatcher(None, ko, km, autojunk=False)
    o_start, o_end = k + m1, k + m2

    # Build mapping from orig token index -> odr token index via matching blocks
    o_to_m = {}
    for a0, b0, size in sm.get_matching_blocks():
        for d in range(size):
            o_to_m[a0 + d] = b0 + d

    # Locate the odr index range [q1, q2) corresponding to [o_start, o_end)
    if o_start < o_end and all(idx in o_to_m for idx in range(o_start, o_end)):
        q1 = o_to_m[o_start]
        q2 = o_to_m[o_end - 1] + 1
    else:
        # Anchor using nearest matched left and right tokens
        left_o = next((i for i in range(o_start - 1, -1, -1) if i in o_to_m), None)
        right_o = next((i for i in range(o_end, len(orig_toks)) if i in o_to_m), None)
        q1 = (o_to_m[left_o] + (o_start - left_o)) if left_o is not None else 0
        q2 = (o_to_m[right_o] - (right_o - o_end)) if right_o is not None else len(odr_toks)
        q1 = max(0, min(q1, len(odr_toks)))
        q2 = max(q1, min(q2, len(odr_toks)))
        # Ensure we don't overshoot if anchor distance differs
        if right_o is not None and left_o is not None:
            q1 = o_to_m[left_o] + 1
            q2 = o_to_m[right_o]
            if o_start - left_o > 1 or right_o - o_end > 1:
                return OdrMatch('unplaced', reason='odr alignment drifted around changed span')

    mod_new = [modernize_word(w) for w in new_words]
    cur_odr_mid = [t[2] for t in odr_toks[q1:q2]]
    if [_content_key(w) for w in cur_odr_mid] == [_content_key(w) for w in mod_new]:
        return OdrMatch('already-matches', reason='odr already has this reading')

    # Construct (odr_old, odr_new) with minimal unique context
    for ctx_w in (1, 2, 3, 4, 6):
        lo = max(0, q1 - ctx_w)
        hi = min(len(odr_toks), q2 + ctx_w)
        if lo == hi:
            continue
        span = odr_toks[lo:hi]
        s, e = span[0][0], span[-1][1]
        mid = odr_toks[q1:q2]
        if len(mid) == len(mod_new):
            out, pos = [], s
            for (ts, te, _), w in zip(mid, mod_new):
                out += [odr_text[pos:ts], w]
                pos = te
            odr_new = ''.join(out) + odr_text[pos:e]
        elif mid and '<' in odr_text[mid[0][0]:mid[-1][1]]:
            return OdrMatch('unplaced', reason='odr span crosses inline markup')
        elif mid:
            odr_new = odr_text[s:mid[0][0]] + ' '.join(mod_new) + odr_text[mid[-1][1]:e]
            if not mod_new:
                odr_new = re.sub(r'  +', ' ', odr_new).strip() if odr_new.strip() else odr_new
        elif q1 > lo:
            cut = odr_toks[q1 - 1][1]
            odr_new = odr_text[s:cut] + ' ' + ' '.join(mod_new) + odr_text[cut:e]
        else:
            odr_new = ' '.join(mod_new) + ' ' + odr_text[s:e]
        odr_old = nfc(odr_text[s:e])
        odr_new = nfc(odr_new)
        if odr_old != odr_new and odr_text.count(odr_old) == 1 and odr_old not in odr_new:
            return OdrMatch('proposed', old=odr_old, new=odr_new)

    return OdrMatch('unplaced', reason='could not build unique odr span')


# ---- XML tokenization & mapping (A16049.xml via xmlspan) ----

def to_xml_word(w):
    """Convert a data/wiki word to A16049.xml encoding (macrons -> <g ref="char:cmbAbbrStroke">̄</g>, & -> &amp;)."""
    w = nfc(w)
    w = w.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    d = unicodedata.normalize('NFD', w)
    out = []
    for ch in d:
        if ch == '\u0304':
            out.append(_XML_MACRON)
        else:
            out.append(ch)
    # Recompose everything except our <g ...>̄</g> tags
    parts = re.split(r'(<g ref="char:cmbAbbrStroke">\u0304</g>)', ''.join(out))
    return ''.join(p if p == _XML_MACRON else nfc(p) for p in parts)


def _xml_tokens(scope):
    """Tokenize an XML book span into [(start, end, word, in_note, chapter, verse, note_id)].

    Handles <g ref="char:cmbAbbrStroke">̄</g> (merged into word as NFC macron),
    <g ref="char:EOLhyphen"/> (joins split word across line breaks), &amp; -> &,
    skips <label type="milestone">...</label> verse markers while tracking chapter/verse,
    and tracks <note ...>...</note> nesting with a unique note_id per note element.
    """
    toks = []
    i, n = 0, len(scope)
    in_note = 0
    note_seq = 0
    cur_note_id = 0
    chapter = None
    verse = None
    cur_start = None
    cur_end = None
    cur_chars = []

    def flush():
        nonlocal cur_start, cur_end, cur_chars
        if cur_chars:
            raw_word = html.unescape(''.join(cur_chars))
            word = nfc(raw_word)
            if word:
                toks.append((cur_start, cur_end, word, in_note > 0, chapter, verse, cur_note_id if in_note > 0 else 0))
        cur_start = None
        cur_end = None
        cur_chars = []

    while i < n:
        ch = scope[i]
        if ch.isspace():
            flush()
            i += 1
            continue
        if ch == '<':
            # Check for <g ref="char:cmbAbbrStroke">...</g>
            m_st = _XML_STROKE_RE.match(scope, i)
            if m_st:
                if cur_start is None:
                    cur_start = i
                cur_chars.append('\u0304')
                cur_end = m_st.end()
                i = m_st.end()
                continue
            # Check for <g ref="char:EOLhyphen"/>\s*
            m_eol = _XML_EOL_RE.match(scope, i)
            if m_eol:
                if cur_start is not None:
                    cur_end = m_eol.end()
                i = m_eol.end()
                continue
            # Check for <label type="milestone">...</label>
            if scope.startswith('<label', i):
                m_lbl = _XML_LABEL_RE.match(scope, i)
                if m_lbl:
                    flush()
                    mv = _XML_VERSE_NUM.search(m_lbl.group(0))
                    if mv:
                        verse = int(mv.group(1))
                    i = m_lbl.end()
                    continue
            # Regular XML tag: ends any current word
            flush()
            m_tag = _XML_TAG_RE.match(scope, i)
            if not m_tag:
                i += 1
                continue
            tag = m_tag.group(0)
            if tag.startswith('<note') and not tag.endswith('/>'):
                if in_note == 0:
                    note_seq += 1
                    cur_note_id = note_seq
                in_note += 1
            elif tag.startswith('</note'):
                in_note = max(0, in_note - 1)
                if in_note == 0:
                    cur_note_id = 0
            elif tag.startswith('<div'):
                mc = _XML_CHAP_RE.match(tag)
                if mc:
                    chapter = int(mc.group(1) or mc.group(2))
                    verse = 0
            i = m_tag.end()
            continue

        # Text character
        if cur_start is None:
            cur_start = i
        j = i
        while j < n and not scope[j].isspace() and scope[j] != '<':
            j += 1
        cur_chars.append(scope[i:j])
        cur_end = j
        i = j

    flush()
    return toks


def _xml_has_unsafe_tags(fragment):
    """True if fragment contains tags other than <g ref="char:cmbAbbrStroke|EOLhyphen|EOLunhyphen">."""
    cleaned = _XML_STROKE_RE.sub('', fragment)
    cleaned = _XML_EOL_RE.sub('', cleaned)
    return '<' in cleaned or '>' in cleaned


def _xml_tag_sig(s):
    tags = []
    for m in _XML_TAG_RE.finditer(s):
        t = m.group(0)
        if t.endswith('/>') or t.startswith('<!--') or t.startswith('<?'):
            continue
        name = re.match(r'</?([^\s>/]+)', t).group(1)
        if t.startswith('</'):
            if tags and tags[-1] == ('+', name):
                tags.pop()
            else:
                tags.append(('-', name))
        else:
            tags.append(('+', name))
    return tags


def _xml_snippet_well_formed(scope, old, new):
    """Verify replacing old -> new is self-contained (no unclosed tags) and well-formed XML."""
    if '<' not in old and '<' not in new and '&' not in new:
        return True
    idx = scope.find(old)
    if idx < 0:
        return False
    sig_old = _xml_tag_sig(old)
    sig_new = _xml_tag_sig(new)
    if sig_old or sig_new:
        return False
    try:
        ET.fromstring(f'<r>{new}</r>'.encode('utf-8'))
    except ET.ParseError:
        return False
    return True


def _words_match(a, b, folded=False, casefold=False):
    if len(a) != len(b):
        return False
    if folded:
        return [_content_key(x) for x in a] == [_content_key(x) for x in b]
    if casefold:
        return [x.lower() for x in a] == [x.lower() for x in b]
    return a == b


def map_xml_target(xml_text, xml_books, a_words, i1, i2, new_words, verse_hint=None, is_note=False, loc_hint=''):
    """Locate a change a_words[i1:i2] -> new_words in A16049.xml via xmlspan and return XmlMatch."""
    if not xml_text or not xml_books:
        return XmlMatch('unplaced', reason='no XML loaded')
    old_mid = a_words[i1:i2]
    is_case_only_edit = ([w.lower() for w in old_mid] == [w.lower() for w in new_words])

    for book in xml_books:
        try:
            s, e = xmlspan.span(xml_text, book)
        except ValueError:
            continue
        scope = xml_text[s:e]
        all_toks = _xml_tokens(scope)
        # Isolate body tokens from <note> tokens so inline margin notes never interrupt body context
        toks = [t for t in all_toks if t[3] == is_note]
        if not toks:
            continue
        twords = [t[2] for t in toks]

        # Try exact match first, then case-insensitive (for {{sc|Iesvs}} -> IESVS), then folded context
        hit = _find_xml_hit(toks, twords, a_words, i1, i2, new_words, verse_hint, is_note,
                            allow_casefold=not is_case_only_edit)
        if hit is None:
            continue
        kind, k, m1, m2, n_ctx, used_casefold = hit
        if kind == 'already-matches':
            return XmlMatch('already-matches', book=book, reason='XML already has this reading')
        if kind == 'divergent':
            span = toks[k:k + n_ctx]
            snip = scope[span[0][0]:span[-1][1]]
            return XmlMatch('divergent', book=book, snippet=snip[:120],
                            reason=f'XML has a third reading: {snip[:80]!r}')

        # Build (xml_old, xml_new) widening context until unique and tag-balanced across the book span
        k_lo, k_hi = k, k + n_ctx
        note_id = toks[k][6] if is_note else 0
        for _ in range(10):
            span = toks[k_lo:k_hi]
            if not span:
                break
            off = k - k_lo
            mid = span[off + m1:off + m2]
            rs, re_ = span[0][0], span[-1][1]
            # Expand rs/re_ to include immediately wrapping inline tags (e.g. <hi>word</hi>, <foreign>word</foreign>)
            # if the span currently has an unclosed/unopened tag at its edge
            cur_old = scope[rs:re_]
            if _xml_tag_sig(cur_old):
                # Try snapping rs back past an immediate opening tag and re_ forward past an immediate closing tag
                m_open = re.search(r'<[^/!?][^>]*>\s*$', scope[:rs])
                m_close = re.match(r'\s*</[^>]+>', scope[re_:])
                if m_open and m_close:
                    cand = scope[m_open.start():re_ + m_close.end()]
                    if not _xml_tag_sig(cand):
                        rs, re_ = m_open.start(), re_ + m_close.end()

            if len(mid) == len(new_words):
                out, pos = [], rs
                for (ts, te, old_tok, *_), w in zip(mid, new_words):
                    xw = to_xml_word(_match_data_case(old_tok, w, used_casefold))
                    out += [scope[pos:ts], xw]
                    pos = te
                x_new = ''.join(out) + scope[pos:re_]
            elif mid and _xml_has_unsafe_tags(scope[mid[0][0]:mid[-1][1]]):
                return XmlMatch('cross-markup', book=book,
                                snippet=scope[mid[0][0]:mid[-1][1]][:120],
                                reason='XML span crosses markup with different word count')
            elif mid:
                xml_new_words = [to_xml_word(_match_data_case(mid[0][2], w, used_casefold)) for w in new_words]
                x_new = scope[rs:mid[0][0]] + ' '.join(xml_new_words) + scope[mid[-1][1]:re_]
                if not xml_new_words:
                    x_new = re.sub(r'  +', ' ', x_new).strip() if x_new.strip() else x_new
            elif off + m1 > 0:
                xml_new_words = [to_xml_word(w) for w in new_words]
                cut = span[off + m1 - 1][1]
                x_new = scope[rs:cut] + ' ' + ' '.join(xml_new_words) + scope[cut:re_]
            else:
                xml_new_words = [to_xml_word(w) for w in new_words]
                x_new = ' '.join(xml_new_words) + ' ' + scope[rs:re_]

            x_old = scope[rs:re_]
            if x_old == x_new:
                return XmlMatch('already-matches', book=book, reason='XML unchanged')
            if scope.count(x_old) == 1 and x_old not in x_new and _xml_snippet_well_formed(scope, x_old, x_new):
                xml_loc = loc_hint or fixderive._loc(book, scope, rs)
                return XmlMatch('proposed', old=x_old, new=x_new, book=book, loc=xml_loc)

            can_l = k_lo > 0 and (not is_note or toks[k_lo - 1][6] == note_id)
            can_r = k_hi < len(toks) and (not is_note or toks[k_hi][6] == note_id)
            if not (can_l or can_r):
                break
            # Choose widening side: if old is a prefix of new, widening left can never break old-in-new (must widen right);
            # if old is a suffix of new, must widen left; otherwise prefer a side without an inline <note>.
            l_has_note = can_l and not is_note and '<note' in scope[toks[k_lo - 1][0]:rs]
            r_has_note = can_r and not is_note and '<note' in scope[re_:toks[k_hi][1]]
            must_right = x_old in x_new and x_new.startswith(x_old) and can_r
            must_left = x_old in x_new and x_new.endswith(x_old) and can_l
            if must_right:
                k_hi += 1
            elif must_left:
                k_lo -= 1
            elif can_l and not l_has_note and (r_has_note or not can_r):
                k_lo -= 1
            elif can_r and not r_has_note and (l_has_note or not can_l):
                k_hi += 1
            else:
                if can_r:
                    k_hi += 1
                if can_l and (x_old in x_new or scope.count(x_old) != 1 or _xml_tag_sig(x_old)):
                    k_lo -= 1

    return XmlMatch('unplaced', reason='could not locate uniquely in XML span')


def _narrow_xml_hits(hits, toks, verse_hint, is_note):
    if len(hits) <= 1:
        return hits
    nhits = [h for h in hits if toks[h][3] == is_note]
    if nhits:
        hits = nhits
    if len(hits) > 1 and verse_hint is not None:
        ch, vs = verse_hint
        vhits = [h for h in hits if toks[h][4] == ch and toks[h][5] == vs]
        if len(vhits) == 1:
            return vhits
        if not vhits:
            chits = [h for h in hits if toks[h][4] == ch]
            if len(chits) == 1:
                return chits
    return hits


def _span_same_note(toks, k, length, is_note):
    if not is_note or length <= 1:
        return True
    nid = toks[k][6]
    return all(toks[k + i][6] == nid for i in range(1, length))


def _find_xml_hit(toks, twords, a_words, i1, i2, new_words, verse_hint, is_note, allow_casefold=True):
    """Find (kind, k, m1, m2, n_ctx, used_casefold) in XML tokens, trying exact, casefold, then folded context."""
    old_mid = a_words[i1:i2]
    n_toks = len(twords)
    modes = ((False, False), (False, True), (True, False), (True, True)) if allow_casefold else ((False, False), (True, False))

    for folded_ctx, cf_mid in modes:
        for ctx in TRIES:
            lo, hi = max(0, i1 - ctx[0]), min(len(a_words), i2 + ctx[1])
            if lo == hi:
                continue
            left_ctx = a_words[lo:i1]
            right_ctx = a_words[i2:hi]
            m1, m2, n_ctx = i1 - lo, i2 - lo, hi - lo

            # 1) Match old_mid (exact or case-insensitive) with context
            hits = []
            for k in range(n_toks - n_ctx + 1):
                if not _span_same_note(toks, k, n_ctx, is_note):
                    continue
                if not _words_match(twords[k + m1:k + m2], old_mid, casefold=cf_mid):
                    continue
                if not _words_match(twords[k:k + m1], left_ctx, folded=folded_ctx, casefold=cf_mid):
                    continue
                if not _words_match(twords[k + m2:k + n_ctx], right_ctx, folded=folded_ctx, casefold=cf_mid):
                    continue
                hits.append(k)
            hits = _narrow_xml_hits(hits, toks, verse_hint, is_note)
            if len(hits) == 1:
                return ('match', hits[0], m1, m2, n_ctx, cf_mid)

            # 2) Check if XML ALREADY has new_words at this exact context
            if left_ctx or right_ctx:
                new_len = len(left_ctx) + len(new_words) + len(right_ctx)
                ahits = []
                for k in range(n_toks - new_len + 1):
                    if not _span_same_note(toks, k, new_len, is_note):
                        continue
                    if not _words_match(twords[k + len(left_ctx):k + len(left_ctx) + len(new_words)], new_words, casefold=cf_mid):
                        continue
                    if not _words_match(twords[k:k + len(left_ctx)], left_ctx, folded=folded_ctx, casefold=cf_mid):
                        continue
                    if not _words_match(twords[k + len(left_ctx) + len(new_words):k + new_len], right_ctx, folded=folded_ctx, casefold=cf_mid):
                        continue
                    ahits.append(k)
                ahits = _narrow_xml_hits(ahits, toks, verse_hint, is_note)
                if len(ahits) == 1:
                    return ('already-matches', ahits[0], len(left_ctx), len(left_ctx) + len(new_words), new_len, cf_mid)

    # 3) Check if context uniquely locates a divergent third reading in XML
    for ctx in ((1, 1), (2, 2), (2, 1), (1, 2)):
        lo, hi = max(0, i1 - ctx[0]), min(len(a_words), i2 + ctx[1])
        left_ctx, right_ctx = a_words[lo:i1], a_words[i2:hi]
        if not (left_ctx and right_ctx):
            continue
        m1, m2, n_ctx = i1 - lo, i2 - lo, hi - lo
        dhits = []
        for k in range(n_toks - n_ctx + 1):
            if not _span_same_note(toks, k, n_ctx, is_note):
                continue
            if (_words_match(twords[k:k + m1], left_ctx, folded=True)
                    and _words_match(twords[k + m2:k + n_ctx], right_ctx, folded=True)
                    and twords[k + m1:k + m2] != old_mid):
                dhits.append(k)
        dhits = _narrow_xml_hits(dhits, toks, verse_hint, is_note)
        if len(dhits) == 1:
            return ('divergent', dhits[0], m1, m2, n_ctx, False)

    return None


# ---- Multi-target proposal generator ----

def _make_evidence(rev):
    revid = rev.get('revid', 0)
    user = rev.get('user', 'unknown')
    return f'wikisource rev {revid} by {user}'


def _make_date(rev):
    return (rev.get('timestamp') or '')[:10] or '1970-01-01'


def _diff_url(rev):
    revid = rev.get('revid', 0)
    return f'https://en.wikisource.org/w/index.php?diff={revid}' if revid else ''


def _xml_replace_in_book(xml_text, book, old, new):
    """Apply one old->new replacement inside book's XML span (in-memory working copy for sequential proposals)."""
    if not xml_text:
        return xml_text
    try:
        s, e = xmlspan.span(xml_text, book)
    except ValueError:
        return xml_text
    scope = xml_text[s:e]
    idx = scope.find(old)
    if idx < 0:
        return xml_text
    return xml_text[:s + idx] + new + xml_text[s + idx + len(old):]


def _propose_stream_changes(
    page, book, xml_books, stream_kind, a_words, a_verses, b_words, rev,
    orig_store, orig_data, odr_store, odr_texts, xml_box, taken, res,
):
    """Map word-level changes in one stream (body or one margin note) across odr-original, odr, and xml.

    Updates in-memory working copies (orig_data, odr_texts, xml_box) after each emitted entry so
    adjacent edits in the same verse or XML span never generate mutually conflicting context spans.
    """
    is_note = stream_kind == 'margin-note'
    ev = _make_evidence(rev)
    dt = _make_date(rev)
    url = _diff_url(rev)

    work_a_orig = list(a_words)
    work_a_xml = list(a_words)
    d_orig = 0
    d_xml = 0

    for tag, i1, i2, j1, j2 in SequenceMatcher(None, a_words, b_words, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        old_slice = a_words[i1:i2]
        new_slice = b_words[j1:j2]
        before_str = ' '.join(old_slice)
        after_str = ' '.join(new_slice)
        is_case_only_edit = ([w.lower() for w in old_slice] == [w.lower() for w in new_slice])
        vh = None
        if a_verses:
            idx = i1 if i1 < len(a_verses) else max(0, i1 - 1)
            vh = a_verses[idx]

        # 1) odr-original placement (exact first, then case-insensitive for {{sc|Iesvs}} -> IESVS)
        orig_placed = None
        oi1, oi2 = i1 + d_orig, i2 + d_orig
        if orig_store is not None and orig_data is not None:
            for cf in ((False,) if is_case_only_edit else (False, True)):
                got = next((p for ctx in TRIES if (p := _place(work_a_orig, oi1, oi2, orig_data, ctx,
                                                               verse_hint=vh, note_only=is_note, casefold=cf))), None)
                edit = _edit(orig_data, got, new_slice, preserve_caps=cf) if got else None
                if edit:
                    orig_placed = (got, edit)
                    break

        # 2) odr mapping (only when odr-original placed and change is content, not pure 1582 spelling)
        odr_match = OdrMatch('unplaced')
        if orig_placed and odr_store is not None:
            (rest_g, k, m1, m2, _), (rest, _, _) = orig_placed
            orig_text, orig_toks = orig_data[rest]
            odr_match = map_odr_target(rest, orig_text, orig_toks, k, m1, m2, new_slice, odr_store, odr_texts=odr_texts)

        # 3) xml mapping (works for both generated books AND frozen front/back matter!)
        loc_hint = f'{book} {orig_placed[1][0]}' if orig_placed and book else ''
        xi1, xi2 = i1 + d_xml, i2 + d_xml
        xml_text = xml_box[0]
        xml_match = map_xml_target(
            xml_text, xml_books, work_a_xml, xi1, xi2, new_slice,
            verse_hint=vh, is_note=is_note, loc_hint=loc_hint,
        ) if xml_text else XmlMatch('unplaced', reason='no XML loaded')

        # Assemble ledger entries & advance in-memory working copies for sequential consistency
        if orig_placed:
            _, (rest, old, new) = orig_placed
            targets = ['odr-original']
            entry_dict = {
                'id': fixderive._next_id(book, rest, taken),
                'target': targets,
                'loc': f'{book} {rest}',
                'old': old,
                'new': new,
                'evidence': ev,
                'date': dt,
            }
            notes = ['check against the scan']
            if odr_match.status == 'proposed':
                targets.append('odr')
                entry_dict['odr_old'] = odr_match.old
                entry_dict['odr_new'] = odr_match.new
                notes.append('verify odr_new spelling')
                if odr_texts is not None:
                    base_odr = odr_texts.get(rest)
                    if base_odr is None:
                        c_odr, k_odr = locmod.resolve(odr_store, rest)
                        base_odr = c_odr[k_odr]
                    odr_texts[rest] = base_odr.replace(odr_match.old, odr_match.new, 1)
            elif odr_match.status == 'already-matches':
                res.notes.append(f'page {page} ({book} {rest}): odr already matches "{after_str}"')
            elif odr_match.status == 'unplaced' and odr_store is not None:
                res.notes.append(f'page {page} ({book} {rest}): odr not auto-mapped ({odr_match.reason})')

            companion_xml = None
            if xml_match.status == 'proposed':
                if xml_match.book == book and xml_match.old == old and xml_match.new == new:
                    targets.append('xml')
                else:
                    companion_xml = xml_match
            elif xml_match.status == 'already-matches':
                res.notes.append(f'page {page} ({book} {rest}): XML already matches "{after_str}"')
            elif xml_match.status in ('divergent', 'cross-markup'):
                res.notes.append(f'page {page} ({book} {rest}): XML {xml_match.status} ({xml_match.reason})')
            elif xml_match.status == 'unplaced' and xml_text:
                res.notes.append(f'page {page} ({book} {rest}): XML not auto-mapped ({xml_match.reason})')

            entry_dict['note'] = '; '.join(notes)
            res.entries.append(fixes.Entry.from_dict(entry_dict))

            # Advance in-memory odr-original working copy
            cur_orig = orig_data[rest][0].replace(old, new, 1)
            orig_data[rest] = (cur_orig, _tokens(cur_orig))
            work_a_orig[oi1:oi2] = new_slice
            d_orig += len(new_slice) - len(old_slice)

            if xml_match.status == 'proposed':
                xml_box[0] = _xml_replace_in_book(xml_box[0], xml_match.book, xml_match.old, xml_match.new)
                work_a_xml[xi1:xi2] = new_slice
                d_xml += len(new_slice) - len(old_slice)

            if companion_xml is not None:
                xbook = companion_xml.book
                xloc = companion_xml.loc
                xrest = xloc.split(' ', 1)[1] if ' ' in xloc else 'xml'
                res.entries.append(fixes.Entry.from_dict({
                    'id': fixderive._next_id(xbook, xrest + '-xml', taken),
                    'target': ['xml'],
                    'loc': xloc,
                    'old': companion_xml.old,
                    'new': companion_xml.new,
                    'evidence': ev,
                    'date': dt,
                    'note': 'check against the scan (XML companion)',
                }))
        elif xml_match.status == 'proposed':
            # Frozen page (front/back matter/tables) or XML-only match
            xbook = xml_match.book
            xloc = xml_match.loc
            xrest = xloc.split(' ', 1)[1] if ' ' in xloc else 'xml'
            res.entries.append(fixes.Entry.from_dict({
                'id': fixderive._next_id(xbook, xrest, taken),
                'target': ['xml'],
                'loc': xloc,
                'old': xml_match.old,
                'new': xml_match.new,
                'evidence': ev,
                'date': dt,
                'note': 'check against the scan (XML target)',
            }))
            xml_box[0] = _xml_replace_in_book(xml_box[0], xbook, xml_match.old, xml_match.new)
            work_a_xml[xi1:xi2] = new_slice
            d_xml += len(new_slice) - len(old_slice)
            if orig_store is not None:
                res.notes.append(f'page {page}: mapped in XML ({xloc}) but not in odr-original JSON')
        else:
            reason = 'could not place uniquely in odr-original or XML'
            if xml_match.status in ('divergent', 'cross-markup'):
                reason = xml_match.reason
            elif orig_store is None:
                reason = f'frozen page (no JSON store); {xml_match.reason}'
            res.unplaced.append(UnplacedChange(
                page=page,
                book=book or (xml_books[0] if xml_books else None),
                kind=stream_kind,
                before=before_str,
                after=after_str,
                reason=reason,
                revid=rev.get('revid', 0),
                user=rev.get('user', ''),
                comment=rev.get('comment', ''),
                diff_url=url,
            ))


def propose_live_multi(
    page, live, committed, rev,
    orig_store=None, odr_store=None, xml_text=None,
    book=None, xml_books=None, taken=None,
):
    """Multi-target proposal generator for a single page (odr-original, odr, xml).

    Separates body text from margin notes, tracks active verse markers for disambiguation,
    and returns a ProposalResult with entries, structured unplaced changes, and diagnostic notes.
    """
    taken = set() if taken is None else taken
    res = ProposalResult()
    book = book or (orig_store.book if orig_store is not None else None)
    if xml_books is None:
        xml_books = [book] if book else xml_books_for_page(page)

    orig_data = (
        {rest: (c[k], _tokens(c[k])) for rest, c, k in locmod.iter_locs(orig_store) if isinstance(c.get(k), str)}
        if orig_store is not None else None
    )
    odr_texts = {} if odr_store is not None else None
    xml_box = [xml_text]

    a_body, a_notes = _extract_body_and_notes(committed)
    b_body, b_notes = _extract_body_and_notes(live)

    a_words = [w for w, _ in a_body]
    a_verses = [v for _, v in a_body]
    b_words = [w for w, _ in b_body]

    if a_words != b_words:
        _propose_stream_changes(
            page, book, xml_books, 'body', a_words, a_verses, b_words, rev,
            orig_store, orig_data, odr_store, odr_texts, xml_box, taken, res,
        )

    # Align and diff margin notes
    a_note_strs = [' '.join(ws) for _, ws in a_notes]
    b_note_strs = [' '.join(ws) for _, ws in b_notes]
    if a_note_strs != b_note_strs:
        for tag, i1, i2, j1, j2 in SequenceMatcher(None, a_note_strs, b_note_strs, autojunk=False).get_opcodes():
            if tag == 'equal':
                continue
            if tag == 'replace' and (i2 - i1) == (j2 - j1):
                for idx_a, idx_b in zip(range(i1, i2), range(j1, j2)):
                    vh, nw_a = a_notes[idx_a]
                    _, nw_b = b_notes[idx_b]
                    _propose_stream_changes(
                        page, book, xml_books, 'margin-note',
                        nw_a, [vh] * len(nw_a), nw_b, rev,
                        orig_store, orig_data, odr_store, odr_texts, xml_box, taken, res,
                    )
            else:
                res.unplaced.append(UnplacedChange(
                    page=page,
                    book=book or (xml_books[0] if xml_books else None),
                    kind='margin-note',
                    before=' | '.join(a_note_strs[i1:i2]),
                    after=' | '.join(b_note_strs[j1:j2]),
                    reason='margin note added, removed, or reordered',
                    revid=rev.get('revid', 0),
                    user=rev.get('user', ''),
                    comment=rev.get('comment', ''),
                    diff_url=_diff_url(rev),
                ))

    # If words and margin-note words are identical, check for pure inline typography diffs ('' / {{sc}} / {{lang|grc}})
    if not res.entries and not res.unplaced and a_words == b_words and a_note_strs == b_note_strs:
        ba, bb = _strip_noinclude(committed), _strip_noinclude(live)
        if _has_inline_typography_diff(ba, bb):
            res.unplaced.append(UnplacedChange(
                page=page,
                book=book or (xml_books[0] if xml_books else None),
                kind='typography',
                before=_first_diff_snippet(ba, bb)[0],
                after=_first_diff_snippet(ba, bb)[1],
                reason='inline typography/markup change (italics, small caps, or Greek) requires manual review',
                revid=rev.get('revid', 0),
                user=rev.get('user', ''),
                comment=rev.get('comment', ''),
                diff_url=_diff_url(rev),
            ))

    return res


def _has_inline_typography_diff(a, b):
    """True if italics (''), small caps ({{sc|...}}), or Greek ({{lang|grc|...}}) counts or spans differ."""
    pats = [
        r"(?<!')''(?!')",
        r'\{\{sc\|',
        r'\{\{lang\|grc\|',
    ]
    for p in pats:
        if re.findall(p, a) != re.findall(p, b):
            return True
    # Also check if italic/sc/greek spans wrap different text
    for p in (r"''([^']+)''", r'\{\{sc\|([^{}]+)\}\}', r'\{\{lang\|grc\|([^{}]+)\}\}'):
        if re.findall(p, a) != re.findall(p, b):
            return True
    return False


def _first_diff_snippet(a, b, width=80):
    sm = SequenceMatcher(None, a, b, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            lo_a, hi_a = max(0, i1 - 20), min(len(a), i2 + 20)
            lo_b, hi_b = max(0, j1 - 20), min(len(b), j2 + 20)
            return a[lo_a:hi_a][:width], b[lo_b:hi_b][:width]
    return a[:width], b[:width]


# ---- CLI ----

def _opt(argv, name):
    if name not in argv:
        return argv, None
    i = argv.index(name)
    if i + 1 >= len(argv):
        raise ValueError(f'{name} requires a value')
    return argv[:i] + argv[i + 2:], argv[i + 1]


def _flag(argv, name):
    if name not in argv:
        return argv, False
    return [a for a in argv if a != name], True


def main(argv):
    try:
        argv, out = _opt(argv, '--out')
        argv, repo = _opt(argv, '--repo')
        argv, xml_opt = _opt(argv, '--xml')
        argv, no_odr = _flag(argv, '--no-odr')
        argv, no_xml = _flag(argv, '--no-xml')
    except ValueError as ex:
        print(f'error: {ex}', file=sys.stderr)
        return 2
    bad_flags = [a for a in argv if a.startswith('--')]
    if bad_flags:
        print(f'error: unknown option(s): {", ".join(bad_flags)}', file=sys.stderr)
        return 2
    repo_p = Path(repo) if repo else paths.REPO
    if not argv:
        print(__doc__)
        return 2
    if out and fixes.forbidden_out(out, repo_p):
        print(f'--out {out}: proposals never go under fixes/ or static/data; review them, then append')
        return 2

    fetch = Path(argv[0])
    revs = json.loads((fetch / 'revs.json').read_text())
    pages = [int(x) for x in argv[1:]] or sorted(int(p.stem) for p in fetch.glob('*.wiki') if p.stem.isdigit())

    xml_text = None
    if not no_xml:
        xp = Path(xml_opt) if xml_opt else (sources.xml_path() if repo_p == paths.REPO else None)
        if xp and xp.exists():
            xml_text = xp.read_text()

    orig_stores, odr_stores, taken, entries = {}, {}, {}, []
    for n in pages:
        live = (fetch / f'{n}.wiki').read_text()
        before_file = fetch / 'pages' / f'{n}.before.wiki'
        committed = before_file.read_text() if before_file.exists() else committed_page(n)
        if nfc(live) == nfc(committed):
            continue
        book = book_of(n, repo_p if repo_p != paths.REPO else None)
        xbooks = xml_books_for_page(n, repo_p if repo_p != paths.REPO else None)

        orig_st, odr_st = None, None
        if book is not None:
            if book not in orig_stores:
                orig_stores[book] = locmod.load_store(repo_p / fixes.ROOTS['odr-original'], book)
                odr_root = repo_p / fixes.ROOTS['odr']
                if not no_odr and (odr_root / f'{book}.json').exists():
                    odr_stores[book] = locmod.load_store(odr_root, book)
                else:
                    odr_stores[book] = None
                ledger = paths.FIXES / f'{book}.jsonl'
                taken[book] = {e.id for e in fixes.load_ledger(book)} if repo_p == paths.REPO and ledger.exists() else set()
            orig_st, odr_st = orig_stores[book], odr_stores[book]
        else:
            for xb in xbooks:
                if xb not in taken:
                    ledger = paths.FIXES / f'{xb}.jsonl'
                    taken[xb] = {e.id for e in fixes.load_ledger(xb)} if repo_p == paths.REPO and ledger.exists() else set()

        tset = taken.setdefault(book or xbooks[0], set())
        res = propose_live_multi(
            n, live, committed, revs[str(n)],
            orig_store=orig_st, odr_store=odr_st, xml_text=xml_text,
            book=book, xml_books=xbooks, taken=tset,
        )
        entries += res.entries
        for note in res.notes:
            print(f'note: {note}')
        for u in res.unplaced:
            print(f'unplaced {u.format_line()}')
        print(f'page {n}: {len(res.entries)} proposed, {len(res.unplaced)} unplaced')

    text = ''.join(fixes.dumps(e) + '\n' for e in entries)
    if out:
        Path(out).write_text(text)
    else:
        sys.stdout.write(text)
    return 0
