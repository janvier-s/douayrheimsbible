"""Word-targeted crop collages for gap rows.

usage: crops.py fill.json outdir [--qa N] [--only verdict,...]
Writes outdir/sheet-NN.jpg (numbered tiles) and outdir/key.tsv (tile -> id, context, candidates),
outdir/unlocated.json for rows whose place on the scan could not be found from the OCR.
"""
import sys, os, re, json, random, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fill as F
from PIL import Image, ImageDraw, ImageFont

LINE_H = 64      # target pixel height of a text line in the tile
MAXW = 1500      # collage width
MAXH = 1600      # collage height


def tnorm(tok):
    out = ''
    for ch in tok:
        out += ch if ch in F.MK else F.onorm(ch)
    return out


def tok_pat(tok):
    t = tnorm(tok)
    t = re.sub('⁂+', '⁂', t)
    p = ''.join('.{0,2}' if c == '●' else '.*' if c == '⁂' else re.escape(c) for c in t)
    return re.compile(p), t


def near(a, b):
    if not a or not b:
        return False
    return a == b or (len(a) > 2 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.7)


_MS = {}


def margin_split(p):
    """(margin stream, body stream) of an OCR page, by the body column edges."""
    if p in _MS:
        return _MS[p]
    S = F.stream_of(p)
    lines = {}
    for e in S:
        lines.setdefault(tuple(e[1][2:5]), []).append(e[1])
    long = [l for l in lines.values() if len(l) >= 6]
    if not long:
        _MS[p] = ([], S); return _MS[p]
    lefts = sorted(int(l[0][6]) for l in long)
    rights = sorted(int(l[-1][6]) + int(l[-1][8]) for l in long)
    bl = lefts[len(lefts) // 5]
    br = rights[len(rights) * 4 // 5]
    m, b = [], []
    for e in S:
        x, w = int(e[1][6]), int(e[1][8])
        (m if (x + w <= bl + 4 or x >= br - 4) else b).append(e)
    _MS[p] = (m, b)
    return _MS[p]


def locate(g):
    r = locate_in(g, 'margin' if g['where'] == 'note' else 'body')
    return r or locate_in(g, 'all')


def locate_in(g, part):
    pat, t = tok_pat(g['tok'])
    known = t.replace('●', '').replace('⁂', '')
    L = [F.onorm(x) for x in g['L'][-2:]]
    R = [F.onorm(x) for x in g['R'][:2]]
    cands = [F.onorm(c[0].split()[0]) for c in g['cand'][:4]] if g['cand'] else []
    best = (0, None)
    for eng in ('tk', 'vision'):
        for p in F.files(g['book'], g['pb'], eng)[:3]:
            S = F.stream_of(p) if part == 'all' else margin_split(p)[0 if part == 'margin' else 1]
            ws = [F.onorm(r[11]) if r2 is None else F.onorm(r[11][:-1] + r2[11]) for _, r, r2 in S]
            for i, w in enumerate(ws):
                sc = 0.0
                if pat.fullmatch(w) and known:
                    sc += 1
                elif known and len(known) > 2 and difflib.SequenceMatcher(None, known, w).ratio() >= 0.6:
                    sc += 0.5
                if any(near(c, w) for c in cands):
                    sc += 1
                if len(L) > 0 and i >= 1 and near(L[-1], ws[i - 1]): sc += 1
                if len(L) > 1 and i >= 2 and near(L[-2], ws[i - 2]): sc += 0.7
                if len(R) > 0 and i + 1 < len(ws) and near(R[0], ws[i + 1]): sc += 1
                if len(R) > 1 and i + 2 < len(ws) and near(R[1], ws[i + 2]): sc += 0.7
                if sc > best[0]:
                    best = (sc, (p, S, i))
    if best[0] < 2:
        return None
    p, S, i = best[1]
    rows = [S[i][1]] + ([S[i][2]] if S[i][2] else [])
    line = tuple(S[i][1][2:5])
    for j in (i - 1, i + 1):
        if 0 <= j < len(S) and tuple(S[j][1][2:5]) == line:
            rows.append(S[j][1])
    return p, rows, i


def img_of(p):
    return re.sub(r'(\.vision|\.tess)?\.tsv$', '.jpg', p)


def tile(p, rows, k):
    im = Image.open(img_of(p))
    bx = [[int(x) for x in r[6:10]] for r in rows]
    x0 = min(b[0] for b in bx); y0 = min(b[1] for b in bx)
    x1 = max(b[0] + b[2] for b in bx); y1 = max(b[1] + b[3] for b in bx)
    h = max(10, sorted(b[3] for b in bx)[len(bx) // 2])
    pad = int(h * 0.45)
    c = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad))).convert('RGB')
    sc = max(0.8, min(2.5, LINE_H / h))
    c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
    if c.height > 150:
        c = c.resize((int(c.width * 150 / c.height), 150), Image.LANCZOS)
    if c.width > MAXW // 2:
        c = c.resize((MAXW // 2, int(c.height * (MAXW // 2) / c.width)), Image.LANCZOS)
    out = Image.new('RGB', (c.width, c.height + 22), 'white')
    out.paste(c, (0, 22))
    d = ImageDraw.Draw(out)
    try:
        f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 18)
    except Exception:
        f = None
    d.text((3, 1), f'#{k}', fill=(210, 0, 0), font=f)
    return out


def pack(tiles, outdir):
    sheets, cur, x, y, rowh = [], [], 0, 0, 0
    for t in tiles:
        if x + t.width > MAXW:
            x, y, rowh = 0, y + rowh + 6, 0
        if y + t.height > MAXH and cur:
            sheets.append(cur); cur, x, y, rowh = [], 0, 0, 0
        cur.append((x, y, t)); x += t.width + 8; rowh = max(rowh, t.height)
    if cur:
        sheets.append(cur)
    for n, s in enumerate(sheets):
        W = max(x + t.width for x, y, t in s); H = max(y + t.height for x, y, t in s)
        sh = Image.new('RGB', (W, H), (235, 235, 235))
        for x, y, t in s:
            sh.paste(t, (x, y))
        sh.save(f'{outdir}/sheet-{n:02d}.jpg', quality=82)
    return len(sheets)


def main():
    G = json.load(open(sys.argv[1]))
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    qa = int(sys.argv[sys.argv.index('--qa') + 1]) if '--qa' in sys.argv else 0
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
    rows = [g for g in G if g['verdict'] != 'fill' and (not only or g['verdict'] in only)]
    random.seed(11)
    fills = [g for g in G if g['verdict'] == 'fill']
    rows += random.sample(fills, min(qa, len(fills)))
    rows.sort(key=lambda g: (g['book'], g['pb'], g['id']))
    tiles, key, unl = [], [], []
    for g in rows:
        loc = None
        if g.get('boxes'):
            b = g['boxes'].get(str(g.get('pick', 0))) or next(iter(g['boxes'].values()))
            if b:
                p = b[0]
                S = F.stream_of(p)
                want = [tuple(x) for x in b[1]]
                rr = [r for _, r, r2 in S for r in ([r] + ([r2] if r2 else [])) if tuple(int(v) for v in r[6:10]) in want]
                if rr:
                    loc = (p, rr, None)
        if not loc:
            loc = locate(g)
        if not loc:
            unl.append(g); continue
        k = len(tiles) + 1
        tiles.append(tile(loc[0], loc[1], k))
        cands = ' / '.join(c[0] for c in g['cand'][:4])
        key.append(f"{k}\t{g['id']}\t{g['verdict']}\t{g['book']} {g['pb']} {g['where']}\t{' '.join(g['L'][-3:])} [{g['tok']}] {' '.join(g['R'][:3])}\t{cands}")
    n = pack(tiles, outdir)
    open(f'{outdir}/key.tsv', 'w').write('\n'.join(key) + '\n')
    json.dump(unl, open(f'{outdir}/unlocated.json', 'w'), ensure_ascii=False)
    print(len(tiles), 'tiles in', n, 'sheets;', len(unl), 'unlocated')


if __name__ == '__main__':
    main()
