"""Main-namespace pages of Bible (Douay-Rheims Original): one page per book, front- and back-matter
item, the root page and the 1582 redirect, transcluded from the Page: namespace (WS:BIBLE).

  rh.py transclude build            write wikisource/mainspace/pages/*.wiki

Everything is derived from wikisource/mainspace/mainspace.json (print order, names, front matter),
each volume's books.json (page ranges) and the generated pages (section labels on shared pages,
{{Chapter|N|…}} anchors). Nothing here is hand-written except the root page's header and footer.
"""
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import paths

MS = paths.REPO / 'wikisource' / 'mainspace'
CONFIG = MS / 'mainspace.json'
PAGES = MS / 'pages'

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


def _cfg():
    return json.loads(CONFIG.read_text())


TOME2 = _cfg()['tome2']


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
    """Every main-namespace entry in print order: Tome 1 (1609), then the New Testament (1582)."""
    cfg = _cfg()
    vols = {}
    for v, vc in cfg['volumes'].items():
        d = paths.REPO / vc['dir']
        vols[v] = (vc, d / 'pages', json.loads((d / 'books.json').read_text()), shared_pages(d / 'pages'))
    out = []
    for item in cfg['entries']:
        vc, pages_dir, books, shared = vols[item['volume']]
        common = dict(volume=item['volume'], year=vc['year'], index=vc['index'])
        if 'book' not in item:
            out.append(Entry(item['title'], first=item['first'], last=item['last'], **common))
            continue
        key = item['book']
        name, other = cfg['names'][key]
        b = books[key]
        e = Entry(name, first=item.get('first', b['first']), last=b['last'], other_versions=other + ' (Bible)', **common)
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
        notes = '{{c|{{sc|Chapters}}<br>' + ' · '.join(f'[[#chapter_{n}|{n}]]' for n in e.chapters) + '}}'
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
            '{{sidenotes begin}}\n' + _pages_tag(e) + '\n{{sidenotes end}}\n')


def render_root(entries) -> str:
    cfg = _cfg()
    vols = cfg['volumes']
    lines = [cfg['root_header'], '']
    for v in ('1609', '1582'):
        vc = vols[v]
        tp = vc['title_pages']
        lines += [f'== {vc["heading"]} ==', f'<pages index="{vc["index"]}" from={tp[0]} to={tp[-1]} />', '']
        lines += [f'* [[/{e.title}|{e.title}]]' for e in entries if e.volume == v]
        lines.append('')
        if v == '1609':
            lines += ['== Tome 2 (1610) ==', f'* {TOME2}', '']
    lines.append(cfg['root_footer'])
    return '\n'.join(lines) + '\n'


def render_redirect() -> str:
    return f'#REDIRECT [[{_cfg()["root"]}]]\n'


def neighbours(entries):
    """(entry, previous, next) in print order; the 1610 tome stands between Job's tome and the NT."""
    for i, e in enumerate(entries):
        prev = entries[i - 1] if i else None
        nxt = entries[i + 1] if i + 1 < len(entries) else None
        if prev is not None and prev.volume != e.volume:
            prev = TOME2
        if nxt is not None and nxt.volume != e.volume:
            nxt = TOME2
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


def main(argv):
    if argv[:1] == ['build']:
        files = build()
        print(f'wrote {len(files)} pages to {PAGES.relative_to(paths.REPO)}')
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
