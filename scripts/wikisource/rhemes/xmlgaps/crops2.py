"""Line-window crops for rows the word locator missed. usage: crops2.py fill.json ids.json outdir"""
import sys, os, re, json, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fill as F, crops as C
from PIL import Image, ImageDraw, ImageFont


def lines_of(p, part):
    S = F.stream_of(p)
    if part != 'all':
        m, b = C.margin_split(p)
        S = m if part == 'margin' else b
    L = {}
    for e in S:
        for r in [e[1]] + ([e[2]] if e[2] else []):
            L.setdefault(tuple(r[2:5]), []).append(r)
    out = sorted(L.values(), key=lambda rs: (int(rs[0][7]), int(rs[0][6])))
    return out


def words(rs):
    return [F.onorm(r[11]) for r in rs]


def locate2(g, part):
    ctx = [F.onorm(x) for x in g['L'][-3:] + g['R'][:3]]
    ctx = [c for c in ctx if c and '●' not in c and '⁂' not in c]
    known = C.tnorm(g['tok']).replace('●', '').replace('⁂', '')
    cands = [F.onorm(w) for c in g['cand'][:3] for w in c[0].split()[:2]]
    best = (0, None)
    for eng in ('tk', 'vision'):
        for p in F.files(g['book'], g['pb'], eng)[:3]:
            Ls = lines_of(p, part)
            for i in range(len(Ls)):
                win = Ls[i:i + 2]
                ws = [w for rs in win for w in words(rs)]
                sc = 0.0
                for c in ctx:
                    if any(c == w or (len(c) > 3 and difflib.SequenceMatcher(None, c, w).ratio() >= 0.75) for w in ws):
                        sc += 1 if len(c) > 2 else 0.5
                if len(known) > 2 and any(difflib.SequenceMatcher(None, known, w).ratio() >= 0.6 for w in ws):
                    sc += 1
                if any(c and c in ws for c in cands):
                    sc += 0.5
                if sc > best[0]:
                    best = (sc, (p, [r for rs in win for r in rs]))
    return best if best[0] >= 2 else (best[0], None)


def main():
    G = {g['id']: g for g in json.load(open(sys.argv[1]))}
    ids = json.load(open(sys.argv[2]))
    outdir = sys.argv[3]; os.makedirs(outdir, exist_ok=True)
    tiles, key, unl = [], [], []
    for gid in ids:
        g = G[gid]
        sc, loc = locate2(g, 'margin' if g['where'] == 'note' else 'body')
        if not loc:
            sc, loc = locate2(g, 'all')
        if not loc:
            unl.append(gid); continue
        k = len(tiles) + 1
        tiles.append(C.tile(loc[0], loc[1], k))
        cands = ' / '.join(c[0] for c in g['cand'][:3])
        key.append(f"{k}\t{gid}\t{g['verdict']}\t{g['book']} {g['pb']} {g['where']}\t{' '.join(g['L'][-3:])} [{g['tok']}] {' '.join(g['R'][:3])}\t{cands}")
    n = C.pack(tiles, outdir)
    open(f'{outdir}/key.tsv', 'w').write('\n'.join(key) + '\n')
    json.dump(unl, open(f'{outdir}/unlocated.json', 'w'))
    print(len(tiles), 'tiles in', n, 'sheets;', len(unl), 'unlocated')


if __name__ == '__main__':
    main()
