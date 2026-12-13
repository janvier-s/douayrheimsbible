"""The Index's "Chapters:" lines: each chapter links the Page that holds its {{Chapter|N|…}} heading.

    rh.py index-chapters [--index FILE] [--write]

ProofreadPage refuses an Index that lists a page twice (proofreadpage_indexdupetext), so a chapter whose heading
shares a page with an earlier chapter links its main-namespace subpage, Bible (Douay-Rheims Original)/<Book>/Chapter N.
The book under each '''Header''' is found in the volume's books.json; the mainspace name in mainspace.json.
Without --write it prints what would change.
"""
import json
import re
from pathlib import Path

from . import mainspace, paths, volume

PAGE = 'Page:{title}/{n}'
SUB = 'Bible (Douay-Rheims Original)/{name}/Chapter {c}'
ALIAS = {'iob': 'job', 'iosue': 'josue'}


def chapter_heads(pages, first, last):
    """{chapter: first page with its {{Chapter|N|…}} heading} for a book's pages."""
    heads = {}
    for n in range(first, last + 1):
        for m in re.finditer(r'\{\{Chapter\|(\d+)\|', (pages / f'{n}.wiki').read_text()):
            heads.setdefault(int(m[1]), n)
    return heads


def rebuild(text, pdf, books, pages, names):
    """(new Index text, [(book, chapter, old target, new target)])."""
    lines, changes, cur = text.split('\n'), [], None
    used = set()  # pages the Index already lists outside the Chapters: lines (the front matter)
    for line in lines:
        if 'Chapters:' not in line:
            used |= {int(n) for n in re.findall(r'\[\[Page:' + re.escape(pdf) + r'/(\d+)\|', line)}
    for i, line in enumerate(lines):
        m = re.match(r"'''(.+?)'''", line)
        if m:
            k = m[1].lower().replace(' ', '-')
            cur = ALIAS.get(k, k)
            continue
        if 'Chapters:' not in line or cur not in books:
            continue
        b = books[cur]
        heads = chapter_heads(pages, b['first'], b['last'])
        old = {int(c): t for t, c in re.findall(r'\[\[([^|\]]+)\|(\d+)\]\]', line)}
        links = []
        for c in sorted(heads):
            p = heads[c]
            target = SUB.format(name=names[cur], c=c) if p in used else PAGE.format(title=pdf, n=p)
            used.add(p)
            if old.get(c) != target:
                changes.append((cur, c, old.get(c), target))
            links.append(f'[[{target}|{c}]]')
        lines[i] = re.sub(r'Chapters: .*?(\}\}\s*)$', lambda m: 'Chapters: ' + ' · '.join(links) + m[1], line)
    return '\n'.join(lines), changes


def main(argv):
    write = '--write' in argv
    vol = paths.WS
    index = Path(argv[argv.index('--index') + 1]) if '--index' in argv else vol / 'index.wiki'
    cfg = json.loads(mainspace.CONFIG.read_text())
    names = {k: v[0] for k, v in cfg['names'].items()}
    books = {k: v for k, v in json.loads((vol / 'books.json').read_text()).items()
             if isinstance(v, dict) and 'first' in v}
    pdf = volume.load().index_pdf.replace('_', ' ')
    text = index.read_text()
    new, changes = rebuild(text, pdf, books, vol / 'pages', names)
    for ch in changes:
        print(*ch, sep='\t')
    print(len(changes), 'chapter links change')
    if write and new != text:
        index.write_text(new)
    return 0
