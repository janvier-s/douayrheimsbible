"""Wider context crop for given gap ids: ctx.py fill.json out.jpg id..."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fill as F, crops as C
from PIL import Image, ImageDraw
G = {g['id']: g for g in json.load(open(sys.argv[1]))}
tiles = []
for n, gid in enumerate(sys.argv[3:], 1):
    g = G[gid]
    b = (g.get('boxes') or {}).get(str(g.get('pick', 0)))
    if b:
        p, bx = b
    else:
        loc = C.locate(g)
        if not loc: print('unlocated', gid); continue
        p, rows, _ = loc; bx = [[int(x) for x in r[6:10]] for r in rows]
    im = Image.open(C.img_of(p)).convert('RGB')
    x0 = min(q[0] for q in bx); y0 = min(q[1] for q in bx); x1 = max(q[0]+q[2] for q in bx); y1 = max(q[1]+q[3] for q in bx)
    h = max(q[3] for q in bx)
    c = im.crop((max(0, x0-6*h), max(0, y0-int(1.6*h)), min(im.width, x1+6*h), min(im.height, y1+int(1.6*h))))
    d = ImageDraw.Draw(c); d.rectangle((x0-max(0, x0-6*h)-2, y0-max(0, y0-int(1.6*h))-2, x1-max(0, x0-6*h)+2, y1-max(0, y0-int(1.6*h))+2), outline=(255,0,0))
    sc = min(2.0, 60/h); c = c.resize((int(c.width*sc), int(c.height*sc)))
    t = Image.new('RGB', (c.width, c.height+20), 'white'); t.paste(c, (0, 20)); ImageDraw.Draw(t).text((3, 3), f'#{n} {gid}', fill=(200,0,0))
    tiles.append(t)
W = max(t.width for t in tiles); H = sum(t.height+6 for t in tiles)
sh = Image.new('RGB', (W, H), (230,230,230)); y = 0
for t in tiles: sh.paste(t, (0, y)); y += t.height+6
sh.save(sys.argv[2], quality=82); print(sh.size)
