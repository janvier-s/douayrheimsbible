"""Crops of margin notes for `rh.py xml-gaps crops`: band() and band_tile() give a full-width band around the
body words just before the note mark; note_tile() a whole-note margin tile found from the note's legible words
(Vision, then Transkribus OCR), else from its body anchor, else (columns=True) the whole margin column."""
import difflib
import json
import os
import re

from PIL import Image, ImageDraw

from . import crops as C
from . import fill as F
from .notes import note_text, notes_of, words_before  # noqa: F401  (re-exported for older callers)

TILE_W = 520      # tile width: a margin column at a readable size
SHEET_H = 1800

LINE_PX = 30      # every tile is scaled so a text line is about this tall


def page_cols(p):
    """x extents (x0, x1) of the left and right margin columns of an OCR page, or None per side."""
    S = F.stream_of(p)
    lines = {}
    for e in S:
        lines.setdefault(tuple(e[1][2:5]), []).append(e[1])
    long = [l for l in lines.values() if len(l) >= 6]
    if not long:
        return None, None
    lefts = sorted(int(l[0][6]) for l in long)
    rights = sorted(int(l[-1][6]) + int(l[-1][8]) for l in long)
    bl, br = lefts[len(lefts) // 5], rights[len(rights) * 4 // 5]
    out = []
    for keep in (lambda x, w: x + w <= bl + 4, lambda x, w: x >= br - 4):
        rs = [(int(e[1][6]), int(e[1][8])) for e in S if keep(int(e[1][6]), int(e[1][8]))]
        if len(rs) < 3:
            out.append(None); continue
        x0 = sorted(x for x, _ in rs)[len(rs) // 10]
        x1 = sorted(x + w for x, w in rs)[len(rs) * 9 // 10]
        out.append((x0, x1))
    return out[0], out[1], bl, br


def body_anchor(n):
    """(page, y, line height, margin rows) where the body words just before the note are read."""
    B = [x for x in n['before'] if len(x) >= 2]
    if len(B) < 2:
        return None
    for eng in ('vision', 'tk'):
        for p in F.files(n['book'], n['pb'], eng)[:3]:
            m, b = C.margin_split(p)
            ws = [F.onorm(r[11]) for _, r, _ in b]
            best = (0, None)
            for i in range(len(ws)):
                sc = sum(1 for k in range(1, len(B) + 1) if i - k + 1 >= 0 and C.near(B[-k], ws[i - k + 1]))
                if sc > best[0]:
                    best = (sc, i)
            if best[0] >= min(3, len(B)) and m:
                r = b[best[1]][1]
                return p, int(r[7]), int(r[9]), m
    return None


def words(text):
    return [F.onorm(w) for w in re.findall(r"[^\s|]+", text.replace('-|', '')) if '●' not in w and '⁂' not in w and len(F.onorm(w)) >= 3]


def find_note(n):
    want = words(n['text'])
    best = None
    for eng in ('vision', 'tk'):
        for p in F.files(n['book'], n['pb'], eng)[:3]:
            m, _ = C.margin_split(p)
            hits = []
            for _, r, r2 in m:
                w = F.onorm(r[11])
                if len(w) >= 3 and any(w == x or (len(w) > 3 and difflib.SequenceMatcher(None, w, x).ratio() >= 0.75) for x in want):
                    hits.append(r)
            if not hits:
                continue
            ys = sorted(int(r[7]) for r in hits)
            lh = sorted(int(r[9]) for r in hits)[len(hits) // 2]
            # densest window of about one line per wanted word
            span = lh * 1.6 * max(3, len(want) // 3 + 2)
            j0, k0, bestn = 0, 0, 0
            k = 0
            for j in range(len(ys)):
                while k < len(ys) and ys[k] - ys[j] <= span:
                    k += 1
                if k - j > bestn:
                    bestn, j0, k0 = k - j, j, k
            if best is None or bestn > best[0]:
                sel = [r for r in hits if ys[j0] <= int(r[7]) <= ys[k0 - 1]]
                best = (bestn, p, sel, m, lh)
    if not best or best[0] < min(2, len(want)) or not want:
        return None
    _, p, sel, m, lh = best
    y0 = min(int(r[7]) for r in sel) - int(2.5 * lh)
    y1 = max(int(r[7]) + int(r[9]) for r in sel) + int(2.5 * lh)
    L, R, bl, br = page_cols(p)
    xm = sorted(int(r[6]) for r in sel)[len(sel) // 2]
    col = L if xm < bl else R
    if not col:
        return None
    return p, [(col[0] - lh, y0, col[1] + lh, y1)], lh


def anchored(n):
    a = body_anchor(n)
    if not a:
        return None
    p, y, lh, m = a
    lines = max(2, len(n['text']) // 16 + 1)
    y0, y1 = y - 4 * lh, y + (lines + 4) * lh
    cols = page_cols(p)
    boxes = [(c[0] - lh, y0, c[1] + lh, y1) for c in cols[:2] if c]
    return (p, boxes, lh) if boxes else None


def column(n):
    for eng in ('vision', 'tk'):
        for p in F.files(n['book'], n['pb'], eng)[:1]:
            m, _ = C.margin_split(p)
            if m:
                xs = [int(r[6]) for _, r, _ in m]
                mid = sorted(xs)[len(xs) // 2]
                side = [r for _, r, _ in m if abs(int(r[6]) - mid) < 600]
                lh = sorted(int(r[9]) for r in side)[len(side) // 2]
                return p, [(min(int(r[6]) for r in side) - 20, 0, max(int(r[6]) + int(r[8]) for r in side) + 20, 10 ** 6)], lh
    return None


def band(n):
    """(page, box, line height): the full width of the page around the body words just before the note mark."""
    a = body_anchor(n)
    if not a:
        return None
    p, y, lh, _ = a
    S = F.stream_of(p)
    x0 = min(int(e[1][6]) for e in S)
    x1 = max(int(e[1][6]) + int(e[1][8]) for e in S)
    lines = max(2, len(n['text']) // 16 + 1)
    return p, (x0 - lh, y - 4 * lh, x1 + lh, y + (lines + 4) * lh), lh


def band_tile(p, box, lh, label, maxw=1500):
    im = Image.open(C.img_of(p)).convert('RGB')
    x0, y0, x1, y1 = box
    c = im.crop((max(0, x0), max(0, y0), min(im.width, x1), min(im.height, y1)))
    sc = min(LINE_PX * 1.4 / max(lh, 8), maxw / max(1, c.width))
    c = c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc))))
    t = Image.new('RGB', (c.width, c.height + 24), 'white')
    t.paste(c, (0, 24))
    ImageDraw.Draw(t).text((4, 5), label, fill=(200, 0, 0))
    return t


def note_tile(n, k, columns=False):
    """A whole-note tile (margin column) found from the note's legible words, else from its body anchor."""
    loc, flag = find_note(n), ''
    if not loc:
        loc, flag = anchored(n), ' [anchor]'
    if not loc and columns:
        loc, flag = column(n), ' [column]'
    if not loc:
        return None, flag
    p, boxes, lh = loc
    im = Image.open(C.img_of(p)).convert('RGB')
    sc = LINE_PX / max(lh, 8)
    parts = []
    for (x0, y0, x1, y1) in boxes:
        c = im.crop((max(0, x0), max(0, y0), min(im.width, x1), min(im.height, y1)))
        parts.append(c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc)))))
    h = min(SHEET_H - 30, max(c.height for c in parts))
    t = Image.new('RGB', (TILE_W, h + 24), 'white')
    x = 0
    for c in parts:
        t.paste(c.crop((0, 0, min(c.width, TILE_W - x), h)), (x, 24)); x += c.width + 6
        if x >= TILE_W:
            break
    ImageDraw.Draw(t).text((4, 5), f'#{k} {n["book"]} {n["pb"]}{flag}', fill=(200, 0, 0))
    n['crop'] = [os.path.basename(p), boxes]
    return t, flag
