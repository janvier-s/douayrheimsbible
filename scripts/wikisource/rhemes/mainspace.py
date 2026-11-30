"""Main-namespace pages of Bible (Douay-Rheims Original): one page per book, front- and back-matter
item, the root page and the 1582 redirect, transcluded from the Page: namespace (WS:BIBLE).

  rh.py transclude build                         write wikisource/mainspace/pages/*.wiki
  rh.py transclude diff [NAME…]                  live vs local, read-only (default: every page)
  rh.py transclude post NAME… [--post] --summary TEXT [--delay SECONDS]
                                                 dry run without --post; NAME is a file stem
                                                 (Genesis, "2 John", _root, _nt1582)

Posting refuses (before any edit) a page whose newest revision is not ours, or is ours but not the
revision the manifest recorded, unless the owner decided to overwrite it (OVERWRITE_OK). Every edit
passes baserevid, so a change made after the fetch fails the edit.

Everything is derived from wikisource/mainspace/mainspace.json (print order, names, front matter),
each volume's books.json (page ranges) and the generated pages (section labels on shared pages,
{{Chapter|N|…}} anchors). Nothing here is hand-written except the root page's header and footer.
"""
import difflib
import hashlib
import json
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import paths

MS = paths.REPO / 'wikisource' / 'mainspace'
CONFIG = MS / 'mainspace.json'
PAGES = MS / 'pages'
MANIFEST = MS / 'manifest.json'
OWNER = 'Sokonok'  # the owner's account; a dry run checks against it without logging in
# owner's decisions of 2026-11-30 (design) and the owner's own root page
OVERWRITE_OK = {'Bible (Douay-Rheims Original)/Preface', 'The New Testament of Iesus Christ (1582)',
                'Bible (Douay-Rheims Original)'}

_SPLIT = re.compile(r'<section end="([^"]+)" /><section begin="([^"]+)" />')
_ANCHOR = re.compile(r'\{\{Chapter\|(\d+)\|')


@dataclass
class Entry:
    title: str
    volume: str
    first: int
    last: int
    fromsection: str | None = None
    tosection: str | None = None
    year: int = 0
    other_versions: str | None = None
    chapters: list = field(default_factory=list)
    index: str = ''
    book: str | None = None


def _cfg():
    return json.loads(CONFIG.read_text())


def volume_order(cfg=None) -> list:
    """The volumes in print order (mainspace.json "order": 1609 tome 1, 1610 tome 2, 1582 NT)."""
    cfg = cfg or _cfg()
    return cfg.get('order') or list(cfg['volumes'])


def shared_pages(pages_dir: Path) -> dict:
    """{next_book: (page, prev_book)} for every page that ends one book and starts the next."""
    out = {}
    for f in Path(pages_dir).glob('*.wiki'):
        for m in _SPLIT.finditer(f.read_text()):
            out[m.group(2)] = (int(f.stem), m.group(1))
    return out


def _book_text(pages_dir, e, key):
    """The Page: text of a book's part of its pages (only its own section on a shared page)."""
    parts = []
    for n in range(e.first, e.last + 1):
        t = (Path(pages_dir) / f'{n}.wiki').read_text()
        if n == e.first and e.fromsection:
            t = t[t.index(f'<section begin="{key}" />'):]
        if n == e.last and e.tosection:
            t = t[:t.index(f'<section end="{key}" />')]
        parts.append(t)
    return '\n'.join(parts)


def load_config() -> list:
    """Every main-namespace entry in print order: the volumes in `order` (1609, 1610, 1582), each volume's
    entries in the order mainspace.json lists them."""
    cfg = _cfg()
    rank = {v: i for i, v in enumerate(volume_order(cfg))}
    vols = {}
    for v, vc in cfg['volumes'].items():
        d = paths.REPO / vc['dir']
        vols[v] = (vc, d / 'pages', json.loads((d / 'books.json').read_text()), shared_pages(d / 'pages'))
    out = []
    for item in sorted(cfg['entries'], key=lambda it: rank[it['volume']]):  # stable: within a volume, as listed
        vc, pages_dir, books, shared = vols[item['volume']]
        common = dict(volume=item['volume'], year=vc['year'], index=vc['index'])
        if 'book' not in item:
            out.append(Entry(item['title'], first=item['first'], last=item['last'], **common))
            continue
        key = item['book']
        name, other = cfg['names'][key]
        b = books[key]
        e = Entry(name, first=item.get('first', b['first']), last=b['last'], other_versions=other + ' (Bible)', book=key,
                  **common)
        if key in shared:
            e.first, e.fromsection = shared[key][0], key
        ends = [p for p, prev in shared.values() if prev == key]
        if ends:
            e.last, e.tosection = ends[0], key
        anchors = [int(n) for n in _ANCHOR.findall(_book_text(pages_dir, e, key))]
        e.chapters = anchors if len(anchors) > 1 else []
        out.append(e)
    return out


def _link(x):
    if x is None:
        return ''
    if isinstance(x, str):
        return x
    return f'[[../{x.title}|{x.title}]]'


def _pages_tag(e):
    t = f'<pages index="{e.index}" from={e.first} to={e.last}'
    if e.fromsection:
        t += f' fromsection="{e.fromsection}"'
    if e.tosection:
        t += f' tosection="{e.tosection}"'
    return t + ' />'


def render_entry(e, prev, nxt) -> str:
    cfg = _cfg()
    notes = ''
    if e.chapters:
        label = cfg.get('chapters_label', {}).get(e.book, 'Chapters')  # Psalms: "Psalms"
        notes = '{{c|{{sc|' + label + '}}<br>' + ' · '.join(f'[[#chapter_{n}|{n}]]' for n in e.chapters) + '}}'
    return ((f'{{{{other versions|{e.other_versions}}}}}\n' if e.other_versions else '') +
            '{{header\n'
            f' | title    = [[{cfg["root"]}|{cfg["root_link_text"]}]]\n'
            f' | section  = {e.title}\n'
            f' | previous = {_link(prev)}\n'
            f' | next     = {_link(nxt)}\n'
            f' | year     = {e.year}\n'
            f' | notes    = {notes}\n'
            '}}\n'
            '__NOTOC__\n'
            # centred reading column with 9.5em gutters for {{outside L}}/{{outside R}} notes (Index CSS is scoped inside the transclusion and can't style this wrapper)
            '{{sidenotes begin}}\n<div style="max-width:511px;margin:0 auto;padding:0 9.5em;text-align:justify;hyphens:auto">\n' + _pages_tag(e) +
            '\n</div>\n{{sidenotes end}}\n')


def render_root(entries) -> str:
    cfg = _cfg()
    vols = cfg['volumes']
    lines = [cfg['root_header'], '']
    for v in volume_order(cfg):
        vc = vols[v]
        own = [e for e in entries if e.volume == v]
        if not own:  # a volume with no books yet: a link to its Index only
            lines += [f'== {vc["heading"]} ==', f'* {fallback(v, cfg)}', '']
            continue
        tp = vc['title_pages']
        lines += [f'== {vc["heading"]} ==', f'<pages index="{vc["index"]}" from={tp[0]} to={tp[-1]} />', '']
        lines += [f'* [[/{e.title}|{e.title}]]' for e in own]
        lines.append('')
    lines.append(cfg['root_footer'])
    return '\n'.join(lines) + '\n'


def render_redirect() -> str:
    return f'#REDIRECT [[{_cfg()["root"]}]]\n'


def fallback(volume, cfg=None):
    """The link that stands for a volume with no books yet (its Index page)."""
    vc = (cfg or _cfg())['volumes'][volume]
    return vc.get('fallback') or f'[[Index:{vc["index"]}|{vc["heading"]}]]'


def neighbours(entries):
    """(entry, previous, next) in print order. Across a volume boundary the neighbour is the next volume's
    first entry, unless a volume between them in print order has no books yet: then it is that volume's
    Index link (so Job links to the 1610 tome until its books are built, then to its first entry)."""
    cfg = _cfg()
    order = volume_order(cfg)
    present = {e.volume for e in entries}

    def gap(a, b):  # the first empty volume strictly between volumes a and b in print order
        lo, hi = sorted((order.index(a), order.index(b)))
        between = [v for v in order[lo + 1:hi] if v not in present]
        return (between[0] if order.index(a) < order.index(b) else between[-1]) if between else None

    for i, e in enumerate(entries):
        prev = entries[i - 1] if i else None
        nxt = entries[i + 1] if i + 1 < len(entries) else None
        if prev is not None and prev.volume != e.volume and (g := gap(prev.volume, e.volume)):
            prev = fallback(g, cfg)
        if nxt is not None and nxt.volume != e.volume and (g := gap(e.volume, nxt.volume)):
            nxt = fallback(g, cfg)
        yield e, prev, nxt


def title_of(stem: str) -> str:
    cfg = _cfg()
    return {'_root': cfg['root'], '_nt1582': cfg['redirect']}.get(stem, f'{cfg["root"]}/{stem}')


def build(out: Path = PAGES):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    entries = load_config()
    files = {'_root': render_root(entries), '_nt1582': render_redirect()}
    for e, prev, nxt in neighbours(entries):
        files[e.title] = render_entry(e, prev, nxt)
    for stem, text in files.items():
        (out / f'{stem}.wiki').write_text(text)
    return files


def _same(a, b):
    return a.rstrip('\n') == b.rstrip('\n')


def _manifest():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def post(w, stems, summary, really=False, delay=12):
    """Create or update the given pages. Checks every page before editing any."""
    ours = w.login().split('@')[0] if really else OWNER
    manifest = _manifest()
    plan = []
    for stem in stems:
        f = PAGES / f'{stem}.wiki'
        if not f.exists():
            sys.exit(f'no such page file: {f}')
        title, local = title_of(stem), f.read_text()
        lv = w.live_title(title)
        if lv is None:
            plan.append(('create', title, local, None))
        elif _same(lv['text'], local):
            print(f'same   {title}')
        elif title in OVERWRITE_OK or (lv['user'] == ours and manifest.get(title, {}).get('revid') == lv['revid']):
            plan.append(('edit', title, local, lv['revid']))
        else:
            sys.exit(f'REFUSED {title}: newest revision {lv["revid"]} is by {lv["user"]}'
                     f' (manifest revid {manifest.get(title, {}).get("revid")}); nothing was posted')
    for k, (op, title, local, base) in enumerate(plan):
        if not really:
            print(f'would {op} {title}' + (f' (base {base})' if base else ''))
            continue
        if k and delay:
            time.sleep(delay)
        r = w.create_title(title, local, summary) if op == 'create' else w.edit_title(title, local, summary, base)
        e = r.get('edit', {})
        if e.get('result') != 'Success':
            sys.exit(f'{op} failed for {title}: {r}')
        manifest[title] = {'sha1': hashlib.sha1(local.encode()).hexdigest(), 'revid': e.get('newrevid'), 'status': 'posted'}
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
        print(f'{op}d {title} -> {e.get("newrevid")}')


def diff(w, stems):
    n = 0
    for stem in stems:
        title, local = title_of(stem), (PAGES / f'{stem}.wiki').read_text()
        lv = w.live_title(title)
        if lv is None:
            print(f'missing {title}')
            n += 1
        elif not _same(lv['text'], local):
            n += 1
            sys.stdout.writelines(difflib.unified_diff(lv['text'].rstrip('\n').splitlines(True), local.rstrip('\n').splitlines(True),
                                                       f'live {title}', f'local {stem}.wiki'))
            print()
    print(f'{n} of {len(stems)} differ')
    return n


def _opt(argv, name, default=None):
    if name in argv:
        i = argv.index(name)
        v = argv[i + 1]
        del argv[i:i + 2]
        return v
    return default


def main(argv):
    argv = list(argv)
    cmd = argv.pop(0) if argv else ''
    if cmd == 'build':
        files = build()
        print(f'wrote {len(files)} pages to {PAGES.relative_to(paths.REPO)}')
        return 0
    from .wikipost import Wiki
    if cmd == 'diff':
        diff(Wiki(), argv or sorted(p.stem for p in PAGES.glob('*.wiki')))
        return 0
    if cmd == 'post':
        summary = _opt(argv, '--summary')
        delay = float(_opt(argv, '--delay', 12))
        really = '--post' in argv
        stems = [a for a in argv if a != '--post']
        if not stems or (really and not summary):
            sys.exit('usage: rh.py transclude post NAME… [--post] --summary TEXT')
        post(Wiki(), stems, summary, really=really, delay=delay)
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
