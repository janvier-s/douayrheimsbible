"""Crop placement from the wiki-keyed Kraken ALTO: the line holding a gap's neighbouring words.

Only volumes with volume.json `kraken_alto` have these pages; elsewhere locate() finds nothing and the caller keeps
its own placement.
"""
import difflib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

from .. import krakenocr
from . import fill as F

MIN_SCORE = 2.0


def image_of(tsv):
    """The page image named by the ALTO behind a cached .kraken.tsv."""
    wiki = int(Path(tsv).name[:-len(krakenocr.SUFFIX)])
    alto = krakenocr.alto_path(wiki, F.VOLUME)
    el = next(e for e in ET.parse(alto).getroot().iter() if e.tag.rsplit('}', 1)[-1] == 'fileName')
    return el.text.strip()


def _clean(words):
    return [w for w in (F.onorm(x) for x in words if '●' not in x and '⁂' not in x) if w]


def _like(a, b):
    return a == b or (len(a) > 3 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.75)


def _score(ws, i, L, R):
    """How well the context L (words before the gap) and R (after) sits around position i of ws."""
    sc = 0.0
    for side, ctx, step in ((0, L[::-1], -1), (1, R, 1)):
        j = i
        for d, c in enumerate(ctx):
            # an OCR may split or lose a word: look up to two places further
            for k in range(1, 4):
                m = j + step * k
                if 0 <= m < len(ws) and _like(c, ws[m]):
                    sc += (1.0 if len(c) > 2 else 0.4) * (1.0 if d < 2 else 0.6)
                    j = m
                    break
    return sc


def _split(p):
    from .crops import margin_split
    return margin_split(p)


def locate(g):
    """(tsv path, word rows around the gap, score), or None."""
    L = _clean(g['L'][-4:])
    R = _clean(g['R'][:4])
    known = F.onorm(re.sub('[●⁂]', '', g['tok']))
    part = 0 if g['where'] == 'note' else 1
    for idx in (part, None):
        best = (MIN_SCORE - 0.01, None)
        for p in F.files(g['book'], g['pb'], 'kraken')[:3]:
            S = F.stream_of(p) if idx is None else _split(p)[idx]
            ws = [F.onorm(r[11] if r2 is None else r[11][:-1] + r2[11]) for _, r, r2 in S]
            for i in range(len(ws)):
                sc = _score(ws, i, L, R)
                if len(known) > 2 and difflib.SequenceMatcher(None, known, ws[i]).ratio() >= 0.6:
                    sc += 1
                if sc > best[0]:
                    best = (sc, (p, S, i))
        if best[1]:
            p, S, i = best[1]
            rows = []
            for _, r, r2 in S[max(0, i - 2):i + 3]:
                rows += [r] + ([r2] if r2 else [])
            return p, rows, best[0]
    return None


def margin_strip(n, k):
    """For a note Kraken does not read: both margin columns beside the body line that holds the note's mark."""
    from .crops import label
    before = _clean(n['before'])[-4:]
    if len(before) < 2:
        return None
    best = (min(2.0, len(before)) - 0.01, None)
    for p in F.files(n['book'], n['pb'], 'kraken')[:3]:
        b = _split(p)[1]
        ws = [F.onorm(r[11]) for _, r, _ in b]
        for i in range(len(ws)):
            sc = _score(ws, i + 1, before, []) if i + 1 <= len(ws) else 0
            if sc > best[0]:
                best = (sc, (p, b[i][1]))
    if not best[1]:
        return None
    p, row = best[1]
    lines = {}
    for _, r, _ in F.stream_of(p):
        lines.setdefault(tuple(r[2:5]), []).append(r)
    long = [l for l in lines.values() if len(l) >= 6]
    lefts = sorted(int(l[0][6]) for l in long)
    rights = sorted(int(l[-1][6]) + int(l[-1][8]) for l in long)
    bl, br = lefts[len(lefts) // 5], rights[len(rights) * 4 // 5]
    im = Image.open(image_of(p)).convert('RGB')
    y, h = int(row[7]), max(20, int(row[9]))
    y0, y1 = max(0, y - 2 * h), min(im.height, y + 9 * h)
    parts = [im.crop((0, y0, min(im.width, bl + 10), y1)), im.crop((max(0, br - 10), y0, im.width, y1))]
    sc = 1.4 * 30 / h
    parts = [c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS) for c in parts]
    strip = Image.new('RGB', (sum(c.width for c in parts) + 12, parts[0].height), (120, 120, 120))
    strip.paste(parts[0], (0, 0))
    strip.paste(parts[1], (parts[0].width + 12, 0))
    return label(strip, k)
