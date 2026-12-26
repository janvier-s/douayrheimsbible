"""Page layout for the generator from the Vol. 2 Kraken read (books.json "ocr": "kraken"), for books whose
Tesseract split loses much of the page (the Psalms).

    python3 -I scripts/wikisource/rhemes/kraken_tsv.py psalms 15 252

writes <book>-NNN.tess.tsv for NNN = 1..count (wiki page = first + NNN - 1) into ~/facsimiles/kraken-spike/ot2/tsv/<book>,
with the Apple Vision read copied and the page image linked from the Transkribus split.
"""
import html
import re
import shutil
import struct
import sys
from pathlib import Path

from . import paths

ALTO = paths.FACSIMILES / 'kraken-spike/ot2/alto'
SPLIT = paths.FACSIMILES / 'transkribus-ot/pages'
OUT = paths.FACSIMILES / 'kraken-spike/ot2/tsv'
HEAD = 'level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n'


def jpeg_width(path):
    data, i = path.read_bytes(), 2
    while i < len(data):
        marker, size = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xC3:
            return struct.unpack('>H', data[i + 7:i + 9])[0]
        i += 2 + size
    raise ValueError(f'{path}: no JPEG frame header')


def tsv(alto, width):
    """Tesseract-style TSV of an ALTO page, its coordinates scaled to an image `width` pixels wide."""
    pw, ph = (int(v) for v in re.search(r'<Page WIDTH="(\d+)" HEIGHT="(\d+)"', alto).groups())
    k = width / pw
    rows = [HEAD, f'1\t1\t0\t0\t0\t0\t0\t0\t{width}\t{int(ph * k)}\t-1\t\n']
    for line, tl in enumerate(re.finditer(r'<TextLine\b(.*?)</TextLine>', alto, re.S), 1):
        for n, m in enumerate(re.finditer(r'<String\b[^>]*?>', tl.group(1)), 1):
            a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(0)))
            word = html.unescape(a.get('CONTENT', '')).strip()
            if not word:
                continue
            box = '\t'.join(str(int(float(a[key]) * k)) for key in ('HPOS', 'VPOS', 'WIDTH', 'HEIGHT'))
            rows.append(f'5\t1\t{line}\t1\t1\t{n}\t{box}\t{float(a.get("WC", 0.9)) * 100:.0f}\t{word}\n')
    return ''.join(rows)


def main(argv):
    book, first, count = argv[0], int(argv[1]), int(argv[2])
    out = OUT / book
    out.mkdir(parents=True, exist_ok=True)
    for i in range(1, count + 1):
        stem = f'{book}-{i:03}'
        jpg = SPLIT / book / f'{stem}.jpg'
        alto = (ALTO / f'ot2-{first + i - 1}.xml').read_text()
        (out / f'{stem}.tess.tsv').write_text(tsv(alto, jpeg_width(jpg)))
        shutil.copy(SPLIT / book / f'{stem}.vision.tsv', out)
        if not (out / jpg.name).exists():
            (out / jpg.name).symlink_to(jpg)
    print(f'{count} pages in {out}')


if __name__ == '__main__':
    main(sys.argv[1:])
