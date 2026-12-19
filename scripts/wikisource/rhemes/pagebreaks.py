"""Page breaks from the print: where each page ends, read off the page image.

    rh.py page-breaks [BOOK…] [--pages DIR] [--sheet DIR] [--strict]   (no BOOK: every book of the volume)

The Vision OCR of each cut page image (<stem>.vision.tsv beside the .jpg) gives three things at
a page break: the page's last full text line (the foot), the catchword printed alone under it at
the right, and the next page's first text line. The catchword is the next page's first word (or
the rest of a word the foot breaks with a hyphen), so together they fix the break to the word.

place() finds that word in a word stream. generate.py uses it (volume.json "vision_breaks") to
correct the alignment's page starts and to split a hyphenated word over the break (SPLIT_WORDS
without an override); PAGE_STARTS, SPLIT_WORDS and CATCHWORDS in overrides.py still win.

The command checks committed pages the same way: for every break it prints the pages whose split
differs from the print's, and with --sheet writes numbered crops of the page foot and catchword
(cheap to read) for the breaks it flags, numbered as in the printed list. --strict applies the
generator's test (only answers it would act on): on a checked book it should report nothing.
"""
import difflib
import json
import re
import sys
from pathlib import Path

from . import sources, text

norm = text.wiki_word_key
HEAD_CATCH = (('chap', '@chap'), ('cahp', '@chap'), ('anno', '@annhead'))


def _lines(tsv):
    """The page's printed lines as (top, left, right, height, text, words), top to bottom. Words are
    grouped by their vertical centre: Vision sometimes reads one printed line as two blocks."""
    words = sources.read_tsv(tsv)
    hs = sorted(w['height'] for w in words) or [40]
    mh = hs[len(hs) // 2]
    lines = []
    for w in sorted(words, key=lambda w: w['top'] + w['height'] / 2):
        c = w['top'] + w['height'] / 2
        for ln in lines[-4:]:
            if abs(ln['c'] - c) < 0.45 * mh:
                ln['ws'].append(w)
                ln['c'] = sum(x['top'] + x['height'] / 2 for x in ln['ws']) / len(ln['ws'])
                break
        else:
            lines.append(dict(c=c, ws=[w]))
    out = []
    for ln in lines:
        ws = sorted(ln['ws'], key=lambda w: w['left'])
        out.append((min(w['top'] for w in ws), ws[0]['left'], max(w['left'] + w['width'] for w in ws),
                    max(w['height'] for w in ws), ' '.join(w['text'] for w in ws), ws))
    return sorted(out, key=lambda o: o[0]), (sources.read_page_width(tsv) or max((o[2] for o in out), default=1))


VERSE_NO = re.compile(r'\s+[\dIlrzt]{1,2}[.,]?$')


SIGNATURE = re.compile(r'([A-Za-z])\1{0,5}|\d{1,2}|[A-Za-z]{1,5}\d')


def _dense(ws, lo, hi):
    """The share of [lo, hi] the words cover."""
    return sum(w['width'] for w in ws) / max(1, hi - lo)


def edges(tsv):
    """{first, foot, catch, hyphen} of one page image, or None without a Vision reading."""
    tsv = Path(tsv)
    if not tsv.exists():
        return None
    L, W = _lines(tsv)
    wide = [x for x in L if x[2] - x[1] > 0.45 * W and _dense(x[5], x[1], x[2]) > 0.55]
    if not wide:
        return None
    srt = lambda v: sorted(v)[len(v) // 2]
    col_l, col_r = srt([x[1] for x in wide]), srt([x[2] for x in wide])
    cw = col_r - col_l

    def in_col(x):
        return [w for w in x[5] if col_l - 40 <= w['left'] + w['width'] / 2 <= col_r + 40]
    body = []
    for x in L:
        ws = in_col(x)
        if ws and ws[-1]['left'] + ws[-1]['width'] - ws[0]['left'] > 0.6 * cw and _dense(ws, col_l, col_r) > 0.55:
            body.append((x[0], x[3], ' '.join(w['text'] for w in ws)))
    if not body:
        return None
    foot = body[-1]
    first = re.sub(r'^\W*[\dIlz]{1,2}\s', '', body[0][2])
    # the catchword: under the foot line, in the right half of the column; a signature (B 2, Ffff 3) is dropped
    catch = ''
    low = [x for x in L if x[0] > foot[0] + 0.5 * foot[1]]
    for x in low:
        ws = [w['text'] for w in x[5] if w['left'] > col_l + 0.6 * cw and w['left'] < col_r + 40
              and not SIGNATURE.fullmatch(w['text'].strip('.,'))]
        if ws:
            catch = ' '.join(ws)
            break
    ft = VERSE_NO.sub('', foot[2].rstrip())
    # the hyphen may be followed by text Vision joined to the line ('cōmand- 8')
    toks = ft.split()
    hy = next((k for k in range(len(toks) - 1, max(-1, len(toks) - 3), -1) if re.search(r'[A-Za-zſ][-¬=]$', toks[k])), None)
    if hy is not None:
        ft = ' '.join(toks[:hy + 1])
    return dict(first=first, foot=ft, catch=catch.strip(), hyphen=hy is not None)


def _ratio(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0.0


def _keys(s):
    return [k for k in (norm(w) for w in s.split()) if k]


def heading_catch(catch):
    """'@chap' / '@annhead' when the catchword announces a heading, else None."""
    k = _keys(catch)
    if not k:
        return None
    for pre, how in HEAD_CATCH:
        if k[0].startswith(pre):
            return how
    # a psalm's heading is printed in capitals and survives one misread letter ('PSAIME', 'PALME')
    head = catch.split()[0].strip('.,:;')
    if head.isupper() and len(head) >= 4 and (k[0].startswith('psal') or _ratio(k[0], 'psalme') >= 0.8):
        return '@chap'
    return None


def place(words, est, prev, nxt, window=60, strict=False):
    """Where the page after `prev` starts in `words` (normalised words), near index est.

    prev / nxt: edges() of the page before and after the break. Returns (pos, split, how):
    split is the number of letters of words[pos] printed before the break (0 for a clean break);
    how is 'catch', 'hyphen', '@chap', '@annhead', or None when the print gives no answer.
    strict (the generator): answer only when the catchword, the foot line and the next page's first
    line all agree and the break moves at most a few words."""
    if not prev or not nxt:
        return est, 0, None
    catch = prev['catch']
    ck = _keys(catch)
    read = prev.get('read') or ''
    if read[:1] != 'P':  # the fallback is for PSALME only, which Vision misreads most
        read = ''
    how = heading_catch(catch) or heading_catch(read)
    if how:
        return est, 0, how
    foot = ''.join(_keys(prev['foot']))[-30:]
    first = ''.join(_keys(nxt['first']))[:30]
    lo, hi = max(1, est - window), min(len(words), est + window + 1)
    if prev['hyphen']:
        fk = _keys(prev['foot'])
        pre = fk[-1] if fk else ''
        suf = ck[0] if ck else (_keys(nxt['first']) or [''])[0]
        whole = pre + suf
        best = None
        for pos in range(lo, hi):
            r = _ratio(words[pos], whole)
            if r < 0.8 or (strict and (len(pre) < 2 or not words[pos].startswith(pre))):
                continue  # strict: the printed half must open the word (a margin 'a-' is not one)
            ctx = _ratio(''.join(words[max(0, pos - 6):pos])[-len(foot) + len(pre):] if foot else '',
                         foot[:len(foot) - len(pre)] if foot else '')
            sc = r + ctx - 0.002 * abs(pos - est)
            if best is None or sc > best[0]:
                best = (sc, pos)
        if best and best[0] >= (1.6 if strict else 1.3) and (not strict or abs(best[1] - est) <= 6):
            pos = best[1]
            return pos, max(1, min(len(words[pos]) - 1, len(pre))), 'hyphen'
        return est, 0, None
    if not ck:
        return est, 0, None  # without a catchword the lines alone place a break too loosely
    best = None
    for pos in range(lo, hi):
        if ck:
            rc = sum(_ratio(c, words[pos + j]) if pos + j < len(words) else 0 for j, c in enumerate(ck)) / len(ck)
            ckj = ''.join(ck)  # Vision often joins a two-word catchword ('ofour')
            rc = max([rc] + [_ratio(ckj, ''.join(words[pos:pos + m])) for m in (2, 3)])
            if rc < 0.7:
                continue
        else:
            rc = 0.0
        rf = _ratio(''.join(words[max(0, pos - 8):pos])[-len(foot):], foot) if foot else 0
        rn = _ratio(''.join(words[pos:pos + 8])[:len(first)], first) if first else 0
        sc = rc + rf + rn - 0.002 * abs(pos - est)
        if best is None or sc > best[0]:
            best = (sc, pos, rf, rn, rc)
    if strict:
        if best and best[4] >= 0.85 and best[2] >= 0.75 and best[3] >= 0.75 and abs(best[1] - est) <= 6:
            return best[1], 0, 'catch'
        return est, 0, None
    if best and (best[2] >= 0.6 or best[3] >= 0.6) and best[0] >= 1.6:
        return best[1], 0, 'catch'
    return est, 0, None


def split_word(word, letters):
    """The printed halves of `word` (wikitext form) when its first `letters` key letters end the page."""
    plain = re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[‖∷*†]', '', word.replace('{{ls}}', 'ſ'))
    plain = re.sub(r"''", '', plain).strip()
    for i in range(1, len(plain)):
        if len(norm(plain[:i])) == letters and re.match(r'[A-Za-zſæœ]', plain[i]):
            return plain[:i], plain[i:], plain
    return None


# ---- generator side -------------------------------------------------------------------------

def vision_tsv(src, tk_dir):
    """The page image's Vision TSV for a book_pages() src ('genesis/genesis-001')."""
    return Path(tk_dir) / f'{src}{sources.VISION}'


def refine(S, starts, pages, tk_dir, log=None, first=0):
    """Move each page start to the print's break; returns (starts, {page index: (pre, rest, whole)}).

    pages: book_pages() of the book, starts: align()'s stream indices (starts[0] stays 0)."""
    idx = [i for i, t in enumerate(S) if t['norm']]
    pos_of = {ti: k for k, ti in enumerate(idx)}
    words = [S[i]['norm'] for i in idx]
    E = [edges(vision_tsv(p['src'], tk_dir)) for p in pages]
    for e, p in zip(E, pages):  # the page reading's own catchword, where Vision misses a heading's
        if e:
            e['read'] = p.get('catch') or ''
    splits = {}
    new = list(starts)
    for n in range(1, min(len(starts), len(pages))):
        if E[n - 1] is None or E[n] is None:
            continue
        k = pos_of.get(starts[n])
        if k is None:
            k = next((j for j, ti in enumerate(idx) if ti >= starts[n]), len(idx) - 1)
        pos, split, how = place(words, k, E[n - 1], E[n], strict=True)
        if how in ('@chap', '@annhead'):
            kind = how[1:]
            heads = [i for i in range(max(0, starts[n] - 60), min(len(S), starts[n] + 60))
                     if S[i]['kind'] == kind and S[i - 1]['kind'] != kind]
            if heads:
                new[n] = min(heads, key=lambda i: abs(i - starts[n]))
        elif how is not None:
            ti = idx[pos]
            # a block (heading, summary) whose first word is the break keeps its block start
            new[n] = ti
            if split:
                sw = split_word(S[ti]['text'], split)
                if sw:
                    splits[n - 1] = sw
        if log is not None and new[n] != starts[n]:
            log.append(f'  page {first + n}: start moved by {new[n] - starts[n]:+d} tokens ({how})')
    for n in range(1, len(new)):  # keep the order
        new[n] = max(new[n], new[n - 1] + 1)
    return new, splits


HEAD_WORD = re.compile(r"(?:ANNO(?:T)?|CHAP)[-.:,]?")


def print_catch(printed, S, k, plain, ours, heading=False):
    """The catchword as printed, where the page image's reading can be trusted; else `ours`.

    A heading's catchword (ANNO-, ANNOT., CHAP.) is taken as read when it reads exactly so. A
    catchword of several words is taken from the stream (our spelling) when each printed word
    matches the next page's words in turn. plain(i): the plain text of S[i]."""
    printed = (printed or '').strip()
    if heading:
        return printed if HEAD_WORD.fullmatch(printed) else ours
    pw = printed.split()
    if len(pw) < 2:
        return ours
    got, i = [], k
    while i < len(S) and len(got) < len(pw):
        t = plain(i)
        if t:
            got.append(t)
        i += 1
    if len(got) == len(pw) and all(_ratio(norm(a), norm(b)) >= 0.75 for a, b in zip(pw, got)):
        return ' '.join(got)
    return ours


# ---- check -----------------------------------------------------------------------------------

def _wiki_words(path):
    s = Path(path).read_text()
    s = re.sub(r'(?s)<noinclude>.*?</noinclude>', '', s)
    s = re.sub(r'<section [^>]*/>', '', s)  # chapter_pages labels stand before a page's opening heading
    s = re.sub(r'^(?:\{\{outside [LR]\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\})+', '', s)
    s = re.sub(r'\{\{(?:outside [LR]|MarginNote)\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\}', '', s)
    hws = re.search(r'\{\{hws\|', s)
    P = r'((?:[^{}|]|\{\{[^{}]*\}\})*)'
    s = re.sub(r'\{\{hws\|' + P + r'\|' + P + r'\|title=[^{}]*\}\}', r'\2', s)  # the whole word ends the page
    s = re.sub(r'\{\{hwe\|' + P + r'\|' + P + r'\|title=[^{}]*\}\}', '', s)
    s = re.sub(r'\{\{dropinitial\|([^{}|]*)(?:\|[^{}]*)?\}\}', r'\1', s)
    head = bool(re.match(r'\s*\{\{c\|\{\{larger\|(?:\{\{sc\|)?(?:\{\{Chapter\|\d+\|)?(?:Chap|Psalme|A N N O|ANNOT)', s))
    return [k for k in (norm(w) for w in text.wiki_to_plain(s).split()) if k], bool(hws), head


def check(book, pages_dir, tk_dir=None, strict=False):
    """[(wiki page n, finding, detail)] for the breaks of one book whose split differs from the print."""
    from . import config
    cfg = sources.load_books()[book]
    first = cfg['first']
    if config.book(book).argument_page == first:
        first += config.argument_pages(book)
    tk = Path(tk_dir) if tk_dir else sources._tk_dir()
    pages = sources.transkribus_pages(book, tk)
    E = [edges(vision_tsv(p['src'], tk)) for p in pages]
    from .overrides import CATCHWORDS
    for i, e in enumerate(E):
        cw_override = CATCHWORDS.get((book, first + i))
        if e is not None and cw_override is not None:
            E[i] = {**e, 'catch': cw_override}
    out = []
    for i in range(len(pages) - 1):
        n = first + i
        if n + 1 > cfg['last'] or not (Path(pages_dir) / f'{n + 1}.wiki').exists():
            break
        a, hws, _ = _wiki_words(Path(pages_dir) / f'{n}.wiki')
        cw = re.search(r'\{\{continues\|((?:[^{}]|\{\{[^{}]*\}\})*)\}\}', (Path(pages_dir) / f'{n}.wiki').read_text())
        ours, printed = ''.join(_keys(text.wiki_to_plain(cw.group(1)) if cw else '')), ''.join(_keys(E[i]['catch'] if E[i] else ''))
        if not strict and ours and len(printed) >= 3 and _ratio(ours, printed) < 0.5:
            out.append((n, 'catchword', f"page has '{cw.group(1)}', the print reads '{E[i]['catch']}'"))
        b, _, headb = _wiki_words(Path(pages_dir) / f'{n + 1}.wiki')
        if hws:  # the joined word ends page n; the print breaks inside it
            pos_now, split_now = len(a) - 1, 1
        else:
            pos_now, split_now = len(a), 0
        pos, split, how = place(a + b, len(a), E[i], E[i + 1], strict=strict)
        if how is None:
            if E[i] and E[i]['hyphen'] and not hws and not strict:
                out.append((n, 'hyphen?', f"foot ends '{E[i]['foot'][-30:]}', catch '{E[i]['catch']}'"))
            continue
        if how in ('@chap', '@annhead'):
            if not headb:
                out.append((n, how, f"catch '{E[i]['catch']}': page {n + 1} should open with the heading"))
            continue
        if (pos, bool(split)) != (pos_now, bool(split_now)):
            ww = a + b
            out.append((n, 'hyphen' if split else 'start',
                        f"print: …{' '.join(ww[max(0, pos - 4):pos])} ‖ {' '.join(ww[pos:pos + 4])}  "
                        f"(wiki: …{' '.join(a[-4:])} ‖ {' '.join(b[:4])}; catch '{E[i]['catch']}')"))
    return out, {first + i: pages[i]['src'] for i in range(len(pages))}


def sheet(rows, srcs, tk_dir, out_png, start=1):
    """Numbered crops of each flagged page's foot line and catchword, two columns."""
    from PIL import Image, ImageDraw
    tiles = []
    for k, (n, *_rest) in enumerate(rows, start):
        src = srcs.get(n)
        if not src:
            continue
        tsv = vision_tsv(src, tk_dir)
        img = Path(str(tsv)[:-len(sources.VISION)] + '.jpg')
        if not img.exists():
            continue
        L, W = _lines(tsv)
        body = [x for x in L if x[2] - x[1] > 0.45 * W]
        y = body[-1][0] if body else 0
        im = Image.open(img).convert('L')
        c = im.crop((int(im.width * 0.4), max(0, y - 40), im.width, min(im.height, y + 260)))
        tiles.append((k, c.resize((c.width * 3 // 10, c.height * 3 // 10))))
    if not tiles:
        return 0
    tw, th = max(c.width for _, c in tiles) + 50, max(c.height for _, c in tiles) + 4
    rows_n = (len(tiles) + 1) // 2
    sh = Image.new('L', (tw * 2, th * rows_n), 255)
    d = ImageDraw.Draw(sh)
    for j, (k, c) in enumerate(tiles):
        x, y = (j % 2) * tw, (j // 2) * th
        sh.paste(c, (x + 50, y))
        d.text((x + 4, y + 8), str(k), fill=0)
    sh.save(out_png)
    return len(tiles)


def main(argv):
    if argv and argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    books, pages_dir, sheet_dir, strict = [], None, None, '--strict' in argv
    it = iter(a for a in argv if a != '--strict')
    for a in it:
        if a == '--pages':
            pages_dir = next(it)
        elif a == '--sheet':
            sheet_dir = Path(next(it))
        else:
            books.append(a)
    from . import paths
    pages_dir = Path(pages_dir) if pages_dir else paths.volume_dir() / 'pages'
    allb = sources.load_books()
    books = books or list(allb)
    tk = sources._tk_dir()
    total = 0
    for b in books:
        if not (tk / b).exists():
            print(f'{b}: no page images under {tk}')
            continue
        rows, srcs = check(b, pages_dir, tk, strict=strict)
        total += len(rows)
        print(f'{b}: {len(rows)} break(s) differ from the print')
        for k, (n, what, detail) in enumerate(rows, 1):
            print(f'  {k:3} {n}|{n + 1} {what:9} {detail}')
        if sheet_dir and rows:
            sheet_dir.mkdir(parents=True, exist_ok=True)
            for s in range(0, len(rows), 44):
                f = sheet_dir / f'{b}-{s // 44 + 1}.png'
                sheet(rows[s:s + 44], srcs, tk, f, start=s + 1)
                print(f'  sheet {f} (tiles {s + 1}-{min(len(rows), s + 44)})')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
