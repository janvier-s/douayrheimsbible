"""Build pagemaps/pagemap-<book>.json from the page numbers the OCR read in the running heads.

fill.fileno() falls back to `wiki - first + 1` (books.json), which assumes the book's OCR split starts on its
first page. Splits made from the Sancta chapter pages leave out pages that no chapter touches (the Psalms
preface, an argument page), so every page after them is cropped and voted from the wrong file (Psalms:
12 pages off; Proverbs: 2). The printed page number in each file's running head gives the real offset;
misprinted or misread numbers are outvoted by the mode.
"""
import collections
import glob
import json
import os
import re

from . import fill as F
from . import paths as P

HEAD_BAND = 0.12   # a running-head number sits in the top 12% of the page


def head_number(path):
    """The first 1-4 digit token in the top band of an OCR TSV page, or None."""
    rows = F.ocr_rows(path)
    if not rows:
        return None
    bottom = max(int(r[7]) + int(r[9]) for r in rows)
    for r in sorted(rows, key=lambda r: (int(r[7]), int(r[6]))):
        if int(r[7]) > bottom * HEAD_BAND:
            break
        if re.fullmatch(r'\d{1,4}', r[11].strip()):
            return int(r[11])
    return None


def offset(heads, min_votes=3, min_share=0.4):
    """The mode of printed - fileno over {fileno: printed}, or None when it is not well supported."""
    c = collections.Counter(p - n for n, p in heads.items() if p is not None)
    if not c:
        return None
    d, k = c.most_common(1)[0]
    return d if k >= min_votes and k >= min_share * sum(c.values()) else None


def build(heads, nfiles, page_offset=0, wiki_of=None):
    """{wiki page: fileno} for files 1..nfiles, or None when the offset is not settled.
    wiki_of(printed) -> wiki page (or None) for a volume whose offset changes part-way (1610 tome 2: +4 from p. 1006)."""
    d = offset(heads)
    if d is None:
        return None
    wk = {n: (wiki_of(n + d) if wiki_of else None) for n in range(1, nfiles + 1)}
    known = [(n, w) for n, w in wk.items() if w]
    if not known:
        return {n + d + page_offset: n for n in range(1, nfiles + 1)}
    # wiki pages are consecutive scans: a printed number the volume prints twice (None) takes its neighbour's step
    n0, w0 = known[len(known) // 2]
    return {w0 + n - n0: n for n in range(1, nfiles + 1)}


def for_book(book, eng='vision'):
    """(pagemap or None, heads read, files) for a book's OCR split."""
    fs = sorted(glob.glob(f'{P.OCR}/{book}/{book}-[0-9][0-9][0-9].{eng}.tsv'))
    heads = {int(re.search(r'-(\d{3})\.', f).group(1)): head_number(f) for f in fs}
    return build(heads, len(fs), P.PAGE_OFFSET, P.VOLUME.wiki_for), heads, len(fs)


def write(book, pm):
    path = f'{P.PAGEMAPS}/pagemap-{book}.json'
    with open(path, 'w', encoding='utf-8') as f:
        json.dump({str(k): v for k, v in sorted(pm.items())}, f, separators=(', ', ': '))
        f.write('\n')
    return path


def cmd(sp, argv):
    """xml-gaps pagemap: print each book's head offset against the books.json one; --write saves the books that
    differ and have no pagemap yet (an existing pagemap is never replaced)."""
    for book in sp:
        pm, heads, n = for_book(book)
        first = F.BOOKS.get(book, {}).get('first')
        have = os.path.exists(f'{P.PAGEMAPS}/pagemap-{book}.json')
        if pm is None:
            print(f'{book}: {n} files, offset not settled by the heads')
            continue
        start = min(pm)
        same = first is not None and start == first
        print(f'{book}: {n} files, file 1 = page {start}, books.json first = {first}'
              f'{" (same)" if same else ""}{" (pagemap exists)" if have else ""}')
        if '--write' in argv and not same and not have:
            print('  ->', write(book, pm))
