"""Kraken's page reads (ALTO) as OCR voters, in Tesseract's TSV layout.

Kraken (the douai-ot1-v1 model fine-tuned on the 1609 print) reads the 1610 tome 2 better than
Transkribus, Vision or Tesseract, margins included, and it keeps ſ. volume.json's `kraken_alto`
names one ALTO file per wiki page: a path pattern with {wiki}, e.g.
"~/facsimiles/kraken-spike/ot2/alto/ot2-{wiki}.xml" (the files follow the corrected scan order).

tsv_for(wiki) converts a page on demand into a cached .kraken.tsv (~/.cache/rhemes/kraken/<volume>/),
so the TSV readers (sources.read_tsv, xml-gaps' ocr_rows) take it unchanged. Each TextLine is one
line (block 1, paragraph 1, line n in ALTO order); the level-1 row carries the ALTO page size.
The coordinates are those of the image Kraken read, not of the cut page jpgs beside the
Vision/Tesseract TSVs: use Kraken to vote, never to place a crop.
"""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from . import volume

CACHE = Path.home() / '.cache/rhemes/kraken'
HEADER = 'level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext'
SUFFIX = '.kraken.tsv'


def _local(tag):
    return tag.rsplit('}', 1)[-1]


def alto_to_tsv(text: str) -> str:
    """One ALTO page as Tesseract TSV text: a level-1 page row, then a level-5 row per word."""
    root = ET.fromstring(text)
    page = next((e for e in root.iter() if _local(e.tag) == 'Page'), None)
    w = int(float(page.get('WIDTH', 0))) if page is not None else 0
    h = int(float(page.get('HEIGHT', 0))) if page is not None else 0
    rows = [HEADER, f'1\t1\t0\t0\t0\t0\t0\t0\t{w}\t{h}\t-1\t']
    n = 0
    for line in (e for e in root.iter() if _local(e.tag) == 'TextLine'):
        words = [s for s in line if _local(s.tag) == 'String' and (s.get('CONTENT') or '').strip()]
        if not words:
            continue
        n += 1
        for k, s in enumerate(words, 1):
            box = [int(float(s.get(a, 0))) for a in ('HPOS', 'VPOS', 'WIDTH', 'HEIGHT')]
            conf = round(float(s.get('WC', 1)) * 100, 2)
            txt = ' '.join(s.get('CONTENT').split())
            rows.append('\t'.join(['5', '1', '1', '1', str(n), str(k), *map(str, box), str(conf), txt]))
    return '\n'.join(rows) + '\n'


def alto_path(wiki: int, vol=None) -> Path | None:
    vol = vol or volume.load()
    if not vol.kraken_alto:
        return None
    p = Path(vol.kraken_alto.format(wiki=wiki)).expanduser()
    return p if p.exists() else None


def image_for(wiki: int, vol=None) -> Path | None:
    """The page image Kraken read for wiki page `wiki` (the ALTO's sourceImageInformation), or None."""
    src = alto_path(wiki, vol)
    if src is None:
        return None
    m = re.search(r'<fileName>([^<]+)</fileName>', src.read_text(encoding='utf-8')[:4000])
    p = Path(m.group(1)).expanduser() if m else None
    return p if p and p.exists() else None


def tsv_for(wiki: int, vol=None) -> Path | None:
    """The cached .kraken.tsv of wiki page `wiki` (rebuilt when its ALTO is newer), or None."""
    vol = vol or volume.load()
    src = alto_path(wiki, vol)
    if src is None:
        return None
    out = CACHE / (vol.name or 'default') / f'{wiki}{SUFFIX}'
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix('.tmp')
        tmp.write_text(alto_to_tsv(src.read_text(encoding='utf-8')), encoding='utf-8')
        tmp.replace(out)
    return out


def book_tsvs(first: int, last: int, vol=None) -> list[tuple[int, Path]]:
    """[(wiki page, .kraken.tsv)] for wiki pages first..last that Kraken read."""
    vol = vol or volume.load()
    out = []
    for wiki in range(first, last + 1):
        p = tsv_for(wiki, vol)
        if p is not None:
            out.append((wiki, p))
    return out
