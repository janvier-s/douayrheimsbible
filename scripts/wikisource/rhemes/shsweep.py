"""The ſh sweep: is each s before h in the data the print's long ſ or its round s?

The print mixes ſh and sh by page and compositor, not by word, so every word is read on its own
crop. A pixel test settles the clear cases; agy reads the rest twice on red-box sheets, and a
ledger entry is proposed only where both runs agree. Ported from the 1609 OT Vol. 1 and 1582 NT
sweeps (Dec 2026; wikisource/1610-douai-ot-vol2/PLAYBOOK.md §4).

    rh.py sh-sweep boxes BOOK… [--kraken] [--margins] [--dir D]
                                                   word boxes of every sh/ſh data word (wb/BOOK.json);
                                                   --kraken boxes from the Kraken ALTO (volume kraken_alto);
                                                   --margins the margin notes instead of the body
    rh.py sh-sweep measure [--dir D]               r per s-before-h (all.tsv)
    rh.py sh-sweep sheets [--round-min R] [--long-band B] [--dir D]
                                                   30-crop sheets for agy (ask/s-sheet-N.jpg, ask/index.tsv)
    rh.py sh-sweep read RUN [--model M] [--jobs N] [--dir D]
                                                   agy over every sheet that has no reading for RUN yet
    rh.py sh-sweep status [--dir D]                readings per run and how they agree
    rh.py sh-sweep propose [--write] [--dir D]     ledger entries where runs 1 and 2 agree against the data

r = (top of the s ink - top of the h ink) / h height. A long ſ rises to the h's ascender (r near 0);
a round s starts at x-height (r near 0.3-0.5). Thresholds differ by print: the 1609 OT used
--round-min 0.22 (data s with r >= 0.22 is settled round, 18/18 against agy), and the 1582 NT
--long-band 0.12 (data ſ with |r| < 0.12 is settled long). Without them every word goes to agy.
Calibrate on a keyed sheet before using a threshold on a new print.

The work dir defaults to ~/facsimiles/sh-sweep/<volume dir name>. Boxes are in the PAGE_W (1897)
frame of ocrdiff.word_boxes and are scaled by each image's own width.
"""
from __future__ import annotations

import collections
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from . import loc as L
from . import paths, volume
from . import sources as O
from .transkribus import PAGE_W

AGY = Path.home() / '.local/bin/agy'
DEFAULT_MODEL = 'gemini-4-hydrogen-low'
PER_SHEET = 30
TILE_H = 124
SH = re.compile(r'[sſ]h')


# ---------------------------------------------------------------- pure helpers

def bare(raw: str) -> str:
    """The word's letters (ſ kept), as the positions count them."""
    return re.sub(r'[^\wſ]', '', raw)


def needs_reading(glyph: str, r: float | None, round_min: float | None, long_band: float | None) -> bool:
    """Whether a word goes to agy. A data s is settled (round, no change) when r >= round_min; a data ſ
    is settled (long, no change) when |r| < long_band. No threshold, no measurement: read it."""
    if r is None:
        return True
    if glyph == 's':
        return round_min is None or r < round_min
    return long_band is None or abs(r) >= long_band


def agreed(a: dict, b: dict) -> dict:
    """{n: 'L'|'S'} where both runs give the same L or S."""
    return {n: v for n, v in a.items() if v in ('L', 'S') and b.get(n) == v}


_TOKEN = re.compile(r'[^\s<>]+(?:<[^>]+>[^\s<>]*)*|<[^>]+>')


def edit(text: str, raw: str, nth: int, pos: int, to: str) -> tuple[str, str] | str:
    """(old, new) that turns the letter at `pos` (counting letters of the bare word) of the nth
    token matching `raw` (ſ folded) in `text` into `to` ('ſ' or 's'), widened with neighbouring
    tokens until `old` is unique in `text`. A string instead names why not: noword, noord, done,
    nosh, notunique."""
    frm = 's' if to == 'ſ' else 'ſ'
    toks = [(m.start(), m.end()) for m in _TOKEN.finditer(text)]
    plain = [(s, e) for s, e in toks if not re.fullmatch(r'<[^>]+>', text[s:e])]
    fold = lambda w: re.sub(r'<[^>]+>', '', w).replace('ſ', 's')
    cand = [i for i, (s, e) in enumerate(plain) if fold(text[s:e]) == raw.replace('ſ', 's')]
    if not cand:
        return 'noword'
    if nth is None or nth >= len(cand):
        return 'noord'
    i = cand[nth]
    s, e = plain[i]
    w = text[s:e]
    cnt, j = 0, None
    for q, ch in enumerate(w):
        if ch.isalnum() or ch == 'ſ':
            if cnt == pos:
                j = q
                break
            cnt += 1
    if j is None or w[j + 1:j + 2] != 'h':
        return 'nosh'
    if w[j] == to:
        return 'done'
    if w[j] != frm:
        return 'nosh'
    nw = w[:j] + to + w[j + 1:]
    lo = hi = i
    while text.count(text[plain[lo][0]:plain[hi][1]]) > 1:
        if lo == 0 and hi == len(plain) - 1:
            break
        if lo > 0:
            lo -= 1
        if text.count(text[plain[lo][0]:plain[hi][1]]) > 1 and hi < len(plain) - 1:
            hi += 1
    old = text[plain[lo][0]:plain[hi][1]]
    if text.count(old) != 1:
        return 'notunique'
    return old, old[:s - plain[lo][0]] + nw + old[e - plain[lo][0]:]


def r_value(gray, box, word: str, i: int) -> float | None:
    """r for the s at letter i of `word` in its box (PAGE_W frame) on a grayscale page image."""
    k = gray.size[0] / PAGE_W
    x, y, w, h = [v * k for v in box]
    c = gray.crop((int(x) - 2, int(y + 0.10 * h), int(x + w) + 2, int(y + h)))
    W, H = c.size
    if W < 10 or H < 10:
        return None
    hist = c.histogram()
    tot, acc, t = sum(hist), 0, 0
    for t, n in enumerate(hist):
        acc += n
        if acc > tot * 0.20:
            break
    px = c.load()
    ink = lambda X, Y: px[X, Y] <= t
    xs = [X for X in range(W) if sum(1 for Y in range(H) if ink(X, Y)) >= 2]
    if not xs:
        return None
    x0, x1 = xs[0], xs[-1]
    cw = (x1 - x0) / max(1, len(word))

    def top_bot(a, z):
        a, z = max(0, int(a)), min(W, int(z))
        if z - a < 1:
            return None, None
        rows = [Y for Y in range(H) if sum(1 for X in range(a, z) if ink(X, Y)) >= 2]
        return (rows[0], rows[-1]) if rows else (None, None)

    s_t, _ = top_bot(x0 + (i + 0.15) * cw, x0 + (i + 0.75) * cw)
    h_t, h_b = top_bot(x0 + (i + 1.2) * cw, x0 + (i + 1.6) * cw)
    if None in (s_t, h_t) or h_b - h_t < 5:
        return None
    return round((s_t - h_t) / (h_b - h_t), 3)


# ---------------------------------------------------------------- volume plumbing

def work_dir(opt: str | None) -> Path:
    return Path(opt).expanduser() if opt else Path.home() / 'facsimiles/sh-sweep' / paths.WS.name


def print_year() -> str:
    m = re.search(r'1[56]\d\d', volume.load().index_pdf or paths.WS.name)
    return m.group(0) if m else 'the 1600s'


def page_image(book: str, pid: str) -> Path | None:
    """The scan a word box was measured on: the volume's cut pages (OT), the Transkribus pages (NT,
    with the Argument folder), or the sancta hi-res scan ('chapter/n' ids, Matthew)."""
    if re.fullmatch(r'k\d+', pid):  # Kraken box: the wiki page image Kraken read
        from . import krakenocr
        return krakenocr.image_for(int(pid[1:]))
    tk = volume.load().tk_dir
    cands = []
    if tk:
        cands.append(tk / book / f'{pid}.jpg')
    cands += [O.TK / book / f'{pid}.jpg', O.TK / f'{book}-argument' / f'{pid}.jpg']
    if '/' in pid:
        ch, n = pid.split('/', 1)
        cands.append(Path.home() / 'facsimiles/sancta' / book / ch / 'hires' / f'{n}.jpg')
    return next((f for f in cands if f.exists()), None)


def ledger_ids_and_pairs():
    ids, have = set(), set()
    for f in Path(paths.FIXES).glob('*.jsonl'):
        for line in f.read_text().splitlines():
            if line.strip():
                e = json.loads(line)
                ids.add(e['id'])
                have.add((e['loc'], json.dumps(e['old'], ensure_ascii=False), json.dumps(e['new'], ensure_ascii=False)))
    return ids, have


def read_runs(ask: Path, run: int) -> dict[int, str]:
    out = {}
    for f in ask.glob(f'run{run}-s-sheet-*.tsv'):
        for line in f.read_text().splitlines():
            p = line.split()
            if len(p) >= 2 and p[0].isdigit():
                out[int(p[0])] = p[1]
    return out


# ---------------------------------------------------------------- commands

def cmd_boxes(books, d: Path, source='tk', margins=False):
    from . import ocrdiff
    (d / 'wb').mkdir(parents=True, exist_ok=True)
    for b in books:
        wb = ocrdiff.margin_boxes(b, source, SH) if margins else ocrdiff.word_boxes(b, source)
        rows = [[k[0], k[1], k[2], v['page'], list(v['box']), v['tk'], v['ts'], v.get('focc')]
                for k, v in wb.items() if SH.search(k[1])]
        (d / 'wb' / f'{b}.json').write_text(json.dumps(rows, ensure_ascii=False))
        print(f'{b}: {len(wb)} boxed words, {len(rows)} with s/ſ before h', flush=True)


def cmd_measure(d: Path):
    from PIL import Image, ImageOps
    cache: dict = {}
    n = 0
    with open(d / 'all.tsv', 'w') as o:
        for f in sorted((d / 'wb').glob('*.json')):
            b = f.stem
            for loc, raw, occ, pid, box, *_ in json.loads(f.read_text()):
                word = bare(raw)
                img = page_image(b, pid)
                gray = None
                if img:
                    if cache.get('k') != img:
                        cache.clear()
                        cache['k'], cache['g'] = img, ImageOps.grayscale(Image.open(img))
                    gray = cache['g']
                for m in SH.finditer(word):
                    try:
                        r = r_value(gray, box, word, m.start()) if gray else None
                    except ValueError:
                        r = None
                    o.write('\t'.join(map(str, [b, loc, occ, raw, m.start(), word[m.start()], pid, json.dumps(box), r])) + '\n')
                    n += 1
    print(f'{n} words measured: {d / "all.tsv"}')


def cmd_sheets(d: Path, round_min, long_band):
    from PIL import Image, ImageDraw, ImageFont
    ask_dir = d / 'ask'
    ask_dir.mkdir(exist_ok=True)
    if any(ask_dir.glob('run*-s-sheet-*.tsv')):
        sys.exit(f'{ask_dir} already has readings: sheets would renumber them. Use a new --dir.')
    rows = [l.rstrip('\n').split('\t') for l in open(d / 'all.tsv')]
    pick = [p for p in rows if needs_reading(p[5], None if p[8] == 'None' else float(p[8]), round_min, long_band)]
    pick.sort(key=lambda p: (p[0], p[6]))
    noimg = [p for p in pick if page_image(p[0], p[6]) is None]
    pick = [p for p in pick if page_image(p[0], p[6]) is not None]
    (ask_dir / 'noimg.tsv').write_text(''.join('\t'.join(p) + '\n' for p in noimg))
    (d / 'config.json').write_text(json.dumps(dict(round_min=round_min, long_band=long_band, year=print_year())))
    try:
        font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20)
    except OSError:
        font = ImageFont.load_default()
    tiles, k, cur, im = [], 0, None, None

    def flush():
        nonlocal tiles, k
        k += 1
        cw = max(t.size[0] for t in tiles)
        sheet = Image.new('RGB', (cw * 2 + 20, TILE_H * ((len(tiles) + 1) // 2)), 'white')
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % 2) * (cw + 20), (i // 2) * TILE_H))
        sheet.save(ask_dir / f's-sheet-{k}.jpg', quality=85)
        tiles = []

    with open(ask_dir / 'index.tsv', 'w') as idx:
        for n, p in enumerate(pick, 1):
            img = page_image(p[0], p[6])
            if img != cur:
                im, cur = Image.open(img).convert('RGB'), img
            kk = im.size[0] / PAGE_W
            x, y, w, h = [v * kk for v in json.loads(p[7])]
            c = im.crop((int(x - w * 0.4), int(y), int(x + w * 1.4), int(y + h)))
            s = 120 / max(1, c.size[1])
            c = c.resize((max(1, int(c.size[0] * s)), 120))
            ImageDraw.Draw(c).rectangle((int(w * 0.4 * s) - 2, 1, int(w * 1.4 * s) + 2, 118), outline=(230, 0, 0), width=2)
            # a long word is wider than the tile: centre the window on the s before h, not the word start
            sh_x = (w * 0.4 + w * (int(p[4]) + 1) / max(1, len(p[3]))) * s
            x0 = int(min(max(0, sh_x - 280), max(0, c.size[0] - 560)))
            t = Image.new('RGB', (min(c.size[0], 560) + 60, TILE_H), 'white')
            t.paste(c.crop((x0, 0, x0 + min(c.size[0], 560), 120)), (60, 2))
            ImageDraw.Draw(t).text((4, 50), str(n), fill=(0, 0, 255), font=font)
            tiles.append(t)
            idx.write('\t'.join([str(n)] + p) + '\n')
            if len(tiles) == PER_SHEET:
                flush()
        if tiles:
            flush()
    print(f'{len(pick)} words on {k} sheets ({len(noimg)} without an image), {len(rows) - len(pick) - len(noimg)} settled by r')


PROMPT = ("Read the image file {sheet}. It shows numbered strips (numbers {first} and up, in blue; left column "
          "then right column, row by row) cut from a book printed in {year}. In each strip one word is boxed in red. "
          "In the boxed word, look only at the letter s that stands directly before the letter h (as in sh). "
          "Answer L if it is a long s (ſ: a tall letter like f without the full crossbar, as tall as the h beside it) "
          "or S if it is a round short s (no taller than an a or o). If you cannot see an s before an h in the boxed "
          "word, answer ?. Output only TSV lines: number<TAB>L or S or ?. No other text.")


def cmd_read(d: Path, run: int, model: str, jobs: int):
    ask_dir = d / 'ask'
    year = json.loads((d / 'config.json').read_text()).get('year', print_year())
    log_path = ask_dir / 'models.json'
    models = json.loads(log_path.read_text()) if log_path.exists() else {}
    todo = []
    for sheet in sorted(ask_dir.glob('s-sheet-*.jpg'), key=lambda f: int(f.stem.split('-')[-1])):
        out = ask_dir / f'run{run}-{sheet.stem}.tsv'
        if not (out.exists() and re.search(r'^\d+\t[LS?]$', out.read_text(), re.M)):
            todo.append((sheet, out))

    def one(item):
        sheet, out = item
        first = (int(sheet.stem.split('-')[-1]) - 1) * PER_SHEET + 1
        r = subprocess.run([str(AGY), '-p', PROMPT.format(sheet=sheet, first=first, year=year), '--model', model,
                            '--add-dir', str(ask_dir), '--dangerously-skip-permissions'],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=900)
        out.write_text(r.stdout)
        ok = bool(re.search(r'^\d+\t[LS?]$', r.stdout, re.M))
        return out.stem, ok

    done = 0
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        for name, ok in ex.map(one, todo):
            if ok:
                models[name] = model
                done += 1
            print(f'{name}: {"ok" if ok else "no readings (quota?)"}', flush=True)
    log_path.write_text(json.dumps(models, indent=0, sort_keys=True))
    print(f'run {run}: {done} of {len(todo)} sheets read with {model}')


def cmd_status(d: Path):
    ask_dir = d / 'ask'
    n = sum(1 for _ in open(ask_dir / 'index.tsv'))
    a, b = read_runs(ask_dir, 1), read_runs(ask_dir, 2)
    print(f'{n} words; run 1 read {len(a)}, run 2 read {len(b)}')
    print(dict(collections.Counter((a.get(k, '-') + b.get(k, '-')) for k in range(1, n + 1))))


def cmd_propose(d: Path, write: bool):
    ask_dir = d / 'ask'
    a, b = read_runs(ask_dir, 1), read_runs(ask_dir, 2)
    ok = agreed(a, b)
    models = json.loads((ask_dir / 'models.json').read_text()) if (ask_dir / 'models.json').exists() else {}
    wb: dict = {}
    stat0 = collections.Counter()

    def nth(book, loc, raw, page, box):
        """Which occurrence (ſ folded) of raw in loc this box is: the row's focc (counted over every
        data word when the boxes were made); older work dirs without it count the boxed words."""
        if book not in wb:
            wb[book] = collections.defaultdict(list)
            for r in json.loads((d / 'wb' / f'{book}.json').read_text()):
                wb[book][r[0]].append(r)
        k = 0
        for r in wb[book][loc]:
            if r[1].replace('ſ', 's') == raw.replace('ſ', 's'):
                if r[3] == page and r[4] == box:
                    return r[7] if len(r) > 7 and r[7] is not None else k
                k += 1
        return None

    ids, have = ledger_ids_and_pairs()
    # numbers rejected on a visual check of the proposals (one per line; anything after a tab is a comment)
    rej_path = ask_dir / 'reject.tsv'
    rejected = {int(l.split('\t')[0]) for l in open(rej_path) if l.strip()} if rej_path.exists() else set()
    todo = collections.defaultdict(list)
    for line in open(ask_dir / 'index.tsv'):
        p = line.rstrip('\n').split('\t')
        n, book, loc, raw, pos, glyph, page, box = int(p[0]), p[1], p[2], p[4], int(p[5]), p[6], p[7], json.loads(p[8])
        if n in rejected:
            stat0['rejected'] += 1
            continue
        read = ok.get(n)
        if (glyph, read) in (('s', 'L'), ('ſ', 'S')):
            sheet = f's-sheet-{(n - 1) // PER_SHEET + 1}'
            used = sorted({models.get(f'run{r}-{sheet}', '?') for r in (1, 2)})
            todo[(book, loc)].append((nth(book, loc, raw, page, box), raw, pos, 'ſ' if read == 'L' else 's', used))
    stores, out, stat = {}, collections.defaultdict(list), collections.Counter()
    today = date.today().isoformat()
    for (book, loc), items in todo.items():
        stores.setdefault(book, L.load_store(str(paths.REPO / 'static/data/odr-original'), book))
        try:
            c, k = L.resolve(stores[book], loc, check_verse=False)
        except Exception:
            stat['noresolve'] += len(items)
            continue
        text = c[k]
        for widx, raw, pos, to, used in items:
            res = edit(text, raw, widx, pos, to)
            if isinstance(res, str):
                stat[res] += 1
                continue
            old, new = res
            text = text.replace(old, new, 1)  # the next entry in this loc is written against the changed text
            base = re.sub(r'[^a-z0-9]+', '-', f'{book}-{loc}-{bare(raw)}'.lower().replace('ſ', 's')).strip('-')
            base += '-sh' if to == 'ſ' else '-roundsh'
            iid, z = base, 2
            while iid in ids:
                iid, z = f'{base}-{z}', z + 1
            ids.add(iid)
            if (f'{book} {loc}', json.dumps(old, ensure_ascii=False), json.dumps(new, ensure_ascii=False)) in have:
                stat['have'] += 1
                continue
            what = 'long ſ' if to == 'ſ' else 'round s'
            e = dict(id=iid, target=['odr-original'], loc=f'{book} {loc}', old=old, new=new,
                     evidence=f'Word crop on the scan: two independent reads ({", ".join(used)}) agree the s before h is a {what} (rh.py sh-sweep)',
                     date=today)
            if to == 's':
                e['allow'] = ['ls:shift']
                e['note'] = 'the print sets a round s here; a decided change from the data ſ'
            out[book].append(e)
            stat['ok'] += 1
    print(dict(stat + stat0))
    print({b: len(v) for b, v in out.items()})
    if write:
        for book, es in out.items():
            with open(Path(paths.FIXES) / f'{book}.jsonl', 'a') as f:
                for e in es:
                    f.write(json.dumps(e, ensure_ascii=False, separators=(',', ':')) + '\n')
        print('written; now rh.py fix apply BOOK --write for each book, then reconcile write')


def main(argv):
    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv else default
    valued = {'--dir', '--round-min', '--long-band', '--model', '--jobs'}
    pos = [a for i, a in enumerate(argv) if not a.startswith('--') and (i == 0 or argv[i - 1] not in valued)]
    if not pos:
        print(__doc__)
        return 2
    d = work_dir(opt('--dir'))
    cmd = pos[0]
    if cmd == 'boxes':
        cmd_boxes(pos[1:], d, 'ts' if '--kraken' in argv else 'tk', '--margins' in argv)
    elif cmd == 'measure':
        cmd_measure(d)
    elif cmd == 'sheets':
        rm, lb = opt('--round-min'), opt('--long-band')
        cmd_sheets(d, float(rm) if rm else None, float(lb) if lb else None)
    elif cmd == 'read':
        cmd_read(d, int(pos[1]), opt('--model', DEFAULT_MODEL), int(opt('--jobs', '4')))
    elif cmd == 'status':
        cmd_status(d)
    elif cmd == 'propose':
        cmd_propose(d, '--write' in argv)
    else:
        print(__doc__)
        return 2
    return 0
