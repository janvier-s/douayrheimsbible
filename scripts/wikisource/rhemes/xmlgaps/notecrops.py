"""Crops of whole margin notes for gaps the word locator cannot place.

usage: notecrops.py gaps.json outdir [--ids ids.json]
Groups the gap rows by the XML <note> that holds them. For each note, the note's legible words are found in the
margin column of the Vision (then Transkribus) OCR page. The densest cluster gives the crop. If nothing
matches, the whole margin column of the page is cropped and the tile is flagged `[column]`.
Writes outdir/sheet-NN.jpg, outdir/key.tsv (tile -> note text with gaps, gap ids) and outdir/notes.json.
"""
import os, sys, re, json, difflib, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fill as F, crops as C
from paths import XML
from PIL import Image, ImageDraw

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


def note_text(raw, s, e):
    t = re.sub(r'<gap [^>]*extent="(\d+) letters?"[^>]*>.*?</gap>', lambda m: '●' * int(m.group(1)), raw[s:e], flags=re.S)
    t = re.sub(r'<gap .*?</gap>', '⁂', t, flags=re.S)
    t = t.replace('<g ref="char:cmbAbbrStroke">̄</g>', '̄')
    t = re.sub(r'<g ref="char:EOLhyphen"/>', '-|', t)
    t = re.sub(r'<g ref="char:EOLunhyphen"/>', '|', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    return html.unescape(re.sub(r'\s+', ' ', t).strip())


def notes_of(G, raw):
    by = {}
    for g in G:
        s = raw.rfind('<note', 0, g['span'][0])
        e = raw.find('</note>', g['span'][1])
        if g['where'] != 'note' or s < 0 or raw.find('</note>', s) != e:
            s, e = g['Ls'][0][0] if g['Ls'] else g['span'][0], g['Rs'][-1][1] if g['Rs'] else g['span'][1]
        by.setdefault((s, e), []).append(g)
    out = []
    for (s, e), gs in sorted(by.items()):
        out.append({'book': gs[0]['book'], 'pb': gs[0]['pb'], 'ids': [g['id'] for g in gs], 'at': s,
                    'before': words_before(raw, s),
                    'toks': [g['tok'] for g in gs], 'text': note_text(raw, s, e)})
    return out


def words_before(raw, s, n=5):
    t = re.sub(r'<note.*?</note>', ' ', raw[max(0, s - 1500):s], flags=re.S)
    t = re.sub(r'<[^>]+>', '', re.sub(r'<g ref="char:EOL\w*"/>\s*', '', t))
    return [F.onorm(w) for w in t.split() if F.onorm(w)][-n:]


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


def main():
    G = json.load(open(sys.argv[1]))
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    if '--ids' in sys.argv:
        keep = set(json.load(open(sys.argv[sys.argv.index('--ids') + 1])))
        G = [g for g in G if g['id'] in keep]
    raw = open(XML, encoding='utf-8').read()
    N = notes_of(G, raw)
    tiles, key = [], []
    for k, n in enumerate(N, 1):
        loc = find_note(n)
        flag = ''
        if not loc:
            loc = anchored(n); flag = ' [anchor]'
        if not loc and '--columns' in sys.argv:
            loc = column(n); flag = ' [column]'
        if not loc:
            n['crop'] = None; continue
        p, boxes, lh = loc
        im = Image.open(C.img_of(p)).convert('RGB')
        sc = LINE_PX / max(lh, 8)
        parts = []
        for (x0, y0, x1, y1) in boxes:
            c = im.crop((max(0, x0), max(0, y0), min(im.width, x1), min(im.height, y1)))
            parts.append(c.resize((max(1, int(c.width * sc)), max(1, int(c.height * sc)))))
        w = min(TILE_W, sum(c.width for c in parts) + 6 * (len(parts) - 1))
        h = min(SHEET_H - 30, max(c.height for c in parts))
        t = Image.new('RGB', (TILE_W, h + 24), 'white')
        x = 0
        for c in parts:
            t.paste(c.crop((0, 0, min(c.width, TILE_W - x), h)), (x, 24)); x += c.width + 6
            if x >= TILE_W: break
        ImageDraw.Draw(t).text((4, 5), f'#{k} {n["book"]} {n["pb"]}{flag}', fill=(200, 0, 0))
        tiles.append(t)
        x0, y0, x1, y1 = boxes[0]
        n['tile'] = k; n['crop'] = [os.path.basename(p), boxes]
        key.append(f'{k}\t{n["book"]} {n["pb"]}{flag}\t{n["text"]}\t{" | ".join(n["toks"])}')
    # pack tiles into columns, columns into sheets of 3
    sheets, cols, col, h = [], [], [], 0
    for t in tiles:
        if h + t.height > SHEET_H and col:
            cols.append(col); col, h = [], 0
        col.append(t); h += t.height + 8
    if col:
        cols.append(col)
    for si in range(0, len(cols), 3):
        group = cols[si:si + 3]
        sh = Image.new('RGB', (len(group) * (TILE_W + 10), SHEET_H), (225, 225, 225))
        for ci, cl in enumerate(group):
            y = 0
            for t in cl:
                sh.paste(t, (ci * (TILE_W + 10), y)); y += t.height + 8
        sh.save(f'{outdir}/sheet-{si // 3:02d}.jpg', quality=80)
    open(f'{outdir}/key.tsv', 'w').write('\n'.join(key) + '\n')
    json.dump(N, open(f'{outdir}/notes.json', 'w'), ensure_ascii=False, indent=0)
    print(len(N), 'notes,', len(tiles), 'tiles,', sum(1 for l in key if '[column]' in l), 'column fallbacks,',
          (len(cols) + 2) // 3, 'sheets')


if __name__ == '__main__':
    main()
