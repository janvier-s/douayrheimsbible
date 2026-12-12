"""Loaders for every source the tools read: A16049.xml, the data, the pages, the manifest, books.json and the OCR.

The OCR part (formerly ocrpages.py) reads the sancta-scan OCR for one book into a global page list.

Each chapter folder holds its scan pages 1..n. A chapter that starts mid-page
shares that page with the chapter before, so identical pages are merged.
For each page we keep the body lines: lines wide enough to be the text column
(the margins hold short lines), in reading order, with an indent flag.
"""
from pathlib import Path
import functools, hashlib, json, os, re

from . import paths, volume

SCAN = Path.home() / 'facsimiles/ocr-2026-11-12/sancta-scan'
IMG = Path.home() / 'facsimiles/sancta'
# Per-page Transkribus OCR written by transkribus.py (same TSV layout, page frame).
TK = Path.home() / 'facsimiles/transkribus/pages'


def xml_path():
    """TEI XML (literal ſ): RHEMES_XML if set, else volume.json xml_path, else the 1582 NT repo copy."""
    env = os.environ.get('RHEMES_XML')
    if env:
        return Path(env)
    vp = volume.load().xml_path
    return vp if vp else Path.home() / 'Documents/Bible-n-stuff/original-douay-rheims-nt/A16049.xml'


@functools.lru_cache(maxsize=2)
def _read(path):
    return Path(path).read_text()


def xml_text():
    return _read(xml_path())


def load_books(repo=None):
    """Per-book run table from books.json: first/last wiki page, ornaments flag, golden flag."""
    bj = paths.BOOKS_JSON
    if repo and bj.is_relative_to(paths.REPO):  # a volume outside the repo (RHEMES_VOLUME=/abs/path) is read as is
        bj = Path(repo) / bj.relative_to(paths.REPO)
    return json.loads(bj.read_text())


def manifest():
    return json.loads(paths.MANIFEST.read_text())


def committed_page(n):
    return (paths.PAGES / f'{n}.wiki').read_text()


def data_files(book, repo=None):
    """The book's odr-original JSON and its annotation files."""
    base = Path(repo) / 'static/data/odr-original' if repo else paths.DATA
    return [base / f'{book}.json', *sorted((base / book / 'annotations').glob('*.json'))]


def read_page_width(tsv):
    """The page width the TSV coordinates are in (its level-1 row)."""
    for line in tsv.read_text(errors='replace').splitlines()[1:3]:
        f = line.split('\t')
        if f[0] == '1':
            return int(f[8])
    return 0


def read_tsv(path):
    words = []
    for line in path.read_text(errors='replace').splitlines()[1:]:
        f = line.split('\t')
        if len(f) < 12 or f[0] != '5' or not f[11].strip():
            continue
        words.append(dict(block=int(f[2]), par=int(f[3]), line=int(f[4]), left=int(f[6]),
                          top=int(f[7]), width=int(f[8]), height=int(f[9]),
                          conf=float(f[10]), text=f[11]))
    return words


def _mode(values, bucket=10):
    from collections import Counter
    c = Counter(round(v / bucket) for v in values)
    return c.most_common(1)[0][0] * bucket if c else 0


def body_lines(words, page_width, edge=None):
    """edge: the text column's left x when the caller knows it (Transkribus split)."""
    # Group words into lines by their vertical centre. Tesseract sometimes
    # splits one printed line into two blocks (beside a drop cap, or under a
    # full-width section), and its own line ids would then cut the line in half.
    hs = sorted(w['height'] for w in words) or [40]
    mh = hs[len(hs) // 2]
    lines = []
    for w in sorted(words, key=lambda w: w['top'] + w['height'] / 2):
        c = w['top'] + w['height'] / 2
        for ln in lines[-6:]:
            if abs(ln['c'] - c) < 0.45 * mh:
                ln['ws'].append(w)
                ln['c'] = sum(x['top'] + x['height'] / 2 for x in ln['ws']) / len(ln['ws'])
                break
        else:
            lines.append(dict(c=c, ws=[w]))
    lines = [sorted(ln['ws'], key=lambda w: w['left']) for ln in lines]
    # The text column's left edge: the left value most lines have a word at
    # (margin notes and verse numbers vary, the column edge recurs), looking
    # only where a column can start (right-hand margin notes recur too).
    from collections import Counter
    c = Counter()
    for ws in lines:
        for k in {round(w['left'] / 10) for w in ws}:
            c[k] += 1
    merged = {k: c[k - 1] + c[k] + c[k + 1] for k in c if 0.05 * page_width <= k * 10 <= 0.45 * page_width}
    best = max(merged, key=lambda k: (merged[k], c[k])) if merged else 0
    edge = min((k for k in (best - 1, best, best + 1) if c[k]), default=best) * 10 if edge is None else edge
    out = []
    for ws in lines:
        # Split at wide gaps (margin notes sit on the same baseline) and keep
        # the widest run: the text column.
        h = sorted(w['height'] for w in ws)[len(ws) // 2]
        runs, run = [], [ws[0]]
        for x, y in zip(ws, ws[1:]):
            if y['left'] - (x['left'] + x['width']) > 3.2 * h:
                runs.append(run); run = []
            run.append(y)
        runs.append(run)
        body = max(runs, key=lambda r: r[-1]['left'] + r[-1]['width'] - r[0]['left'])
        body = [w for w in body if w['left'] + w['width'] > edge + 8 and w['left'] >= edge - 40]
        if not body:
            continue
        left, right = body[0]['left'], body[-1]['left'] + body[-1]['width']
        m = re.match(r'^(\d+)(.+)', body[0]['text'])
        if m:  # a verse number glued to the first word: measure from the word
            left += body[0]['width'] * len(m.group(1)) // len(body[0]['text'])
        conf = sum(w['conf'] for w in body) / len(body)
        # A badly read text line still has some sure words and several real
        # ones; the ornament and rule lines at a page top have neither.
        sure = sum(1 for w in body if w['conf'] >= 80)
        real = sum(1 for w in body if re.fullmatch(r'[A-Za-zſ,.;:]{3,}', w['text']))
        if sure >= 2 and real >= 5:
            conf = max(conf, 46)
        out.append(dict(left=left, right=right, top=min(w['top'] for w in body), conf=conf, edge=edge,
                        bottom=max(w['top'] + w['height'] for w in body),
                        words=[w['text'] for w in body],
                        boxes=[(w['left'], w['top'], w['width'], w['height']) for w in body]))
    body = [l for l in out if l['right'] - l['left'] > 0.40 * page_width and l['conf'] > 45]
    body.sort(key=lambda l: l['top'])
    if body and re.search(
        r'ACCORD|GOSPEL|CHA|EPISTLE|ACTES|APOCALYPSE|GENESIS|EXODVS|LEVITICVS|NVMBERS|DEVTERONOM|'
        r'IOSVE|IVDGES|RVTH|KINGES|PARALIPOM|ESDRAS|TOBIAS|IVDITH|ESTHER|IOB|PSALM|PROVERB|'
        r'ECCLESIAST|CANTICLE|VVISDOM|ISAIAS|IEREMIAS|LAMENT|BARVCH|EZECHIEL|DANIEL|OSEE|IOEL|'
        r'AMOS|ABDIAS|IONAS|MICHEAS|NAHVM|HABACVC|SOPHONIAS|AGGEVS|ZACHARIAS|MALACHIAS|MACHAB',
        ' '.join(body[0]['words']), re.I
    ) and len(body[0]['words']) <= 8:
        body = body[1:]
    return body


def mark_indents(body, image_path, page_width):
    """Flags paragraph indents from the ink on the scan.

    The OCR misreads or drops the † and verse numbers that open lines, so the
    word boxes say little about where a line really starts. The ink does: an
    indented line starts about an em right of the column edge, while a line
    opening with † starts at the edge (the † is ink too). Verse numbers and
    margin notes sit left of the edge, outside the band we scan.
    """
    from PIL import Image
    im = Image.open(image_path).convert('L')
    px = im.load()
    W, H = im.size
    scale = W / page_width if page_width else 1
    for l in body:
        e = int(l['edge'] * scale)
        top, bot = int(l['top'] * scale), int(l['bottom'] * scale)
        mid_top = top + (bot - top) // 4          # skip ascenders of the line above
        mid_bot = bot - (bot - top) // 4
        # Ink runs across the band; a run starting well left of the edge is a
        # verse number in the gutter, the first run after that opens the line.
        ink, run_start, gap = None, None, 99
        for x in range(max(0, e - 60), min(W, e + 160)):
            dark = sum(1 for y in range(mid_top, mid_bot) if px[x, y] < 100) >= 2
            if dark:
                if gap >= 7:
                    run_start = x
                    if run_start >= e - 10:
                        ink = run_start
                        break
                gap = 0
            else:
                gap += 1
        l['ink'] = (ink / scale) if ink is not None else None
    inks = [l['ink'] for l in body if l['ink'] is not None]
    for i, l in enumerate(body):
        near = sorted(x['ink'] for x in body[max(0, i - 4):i] + body[i + 1:i + 5] if x['ink'] is not None)
        local = near[len(near) // 2] if near else (sorted(inks)[len(inks) // 2] if inks else 0)
        em = (l['bottom'] - l['top']) * 0.3  # the print uses a full and a half indent
        l['indent'] = l['ink'] is not None and em < l['ink'] - local < 0.08 * page_width


def catchword(words, page_width):
    """The word printed alone at the bottom right: the next page's first word."""
    if not words:
        return None
    bottom = max(w['top'] for w in words)
    low = [w for w in words if w['top'] > bottom - 120 and w['left'] > 0.55 * page_width
           and re.search(r'[A-Za-zſ]{2,}', w['text']) and w['conf'] > 30]
    if not low:
        return None
    w = max(low, key=lambda w: (w['top'] // 40, w['left']))
    return w['text']


def _tk_dir(tk_dir=None):
    return Path(tk_dir) if tk_dir is not None else (volume.load().tk_dir or TK)


def _order_ot_tsvs(book, bdir, tsvs):
    """Order OT per-page TSVs by printed page number using the volume's TEI XML <pb n="..."/> spans.

    Guards against mis-sorted local scan splits (e.g., genesis-026/027 holding printed pp. 34-35)."""
    xp = xml_path()
    if not xp.exists():
        return tsvs
    try:
        from . import xmlspan
        s, e = xmlspan.span(_read(xp), book)
    except (ValueError, OSError):
        return tsvs
    chunk = _read(xp)[s:e]
    # Exclude a standalone Argument div (handled by argument_page), but keep a shared first page
    # when body_of_book begins on the same <pb> as the Argument (e.g. 4 Kings p. 760).
    body_m = re.search(r'<div\b[^>]*\btype="body_of_book"[^>]*>', chunk)
    if body_m:
        after_body = chunk[body_m.start():]
        first_pb = re.search(r'<pb\b[^>]*\bn="(\d+)"[^>]*/>', after_body)
        lead_words = re.findall(r'[a-z]{5,}', re.sub(r'<[^>]+>', ' ', after_body[:first_pb.start()] if first_pb else after_body).lower())
        if len(lead_words) >= 10:
            prev_pbs = list(re.finditer(r'<pb\b[^>]*\bn="(\d+)"[^>]*/>', chunk[:body_m.start()]))
            chunk = chunk[prev_pbs[-1].start():] if prev_pbs else chunk
        else:
            chunk = after_body
    parts = re.split(r'<pb\b[^>]*\bn="(\d+)"[^>]*/>', chunk)
    if len(parts) < 3:
        return tsvs
    # Index sequentially so duplicate misprinted page numbers (e.g. Leviticus 261, 261) don't collide
    xml_pages = [
        set(re.findall(r'[a-z]{5,}', re.sub(r'<[^>]+>', ' ', parts[k + 1]).lower()))
        for k in range(1, len(parts), 2)
    ]
    if not xml_pages:
        return tsvs
    by_slot, lost = {}, {}
    for idx, tsv in enumerate(tsvs):
        stem = tsv.name[:-len('.tess.tsv')]
        vis = bdir / f'{stem}.vision.tsv'
        txt = tsv_text(vis) if vis.exists() else tsv_text(tsv)
        ws = set(re.findall(r'[a-z]{5,}', txt.lower()))
        best_slot, best_s = max(((slot, len(ws & xws)) for slot, xws in enumerate(xml_pages)), key=lambda x: x[1])
        # Drop stray scans from other books (or Argument pages) that don't match any body page
        if best_s < 8:
            continue
        prev = by_slot.get(best_slot)
        if prev is None or best_s > prev[0]:
            if prev is not None:
                lost[prev[1]] = prev[2]
            by_slot[best_slot] = (best_s, idx, tsv)
        else:
            lost[idx] = tsv
    if len(by_slot) < len(xml_pages) // 2:
        return tsvs
    kept = {v[1] for v in by_slot.values()}
    # A scan that lost its slot to a neighbour but sits between two kept scans is a real page whose
    # <pb> the XML merged or duplicated (2 Paralipomenon scan 011): keep it, in file order.
    keep_extra = {i for i in lost if i - 1 in kept and i + 1 in kept and 0 < i < len(tsvs) - 1}
    from .overrides import SCAN_KEEP  # a scan the matching drops though it is the page (a page shared with the next book)
    keep_extra |= {i for i in range(len(tsvs)) if i not in kept and (book, tsvs[i].name[:-len('.tess.tsv')]) in SCAN_KEEP}
    dropped = sorted(set(lost) - keep_extra)
    if dropped:  # the page guard in generate.py fails the run if this shifts the pages
        import sys
        sys.stderr.write(f'{book}: scan order dropped {", ".join(lost[i].name for i in dropped)} '
                         '(its text best matches an XML page another scan holds)\n')
    if not keep_extra:
        return [by_slot[slot][2] for slot in sorted(by_slot)]
    return [t for i, t in enumerate(tsvs) if i in kept or i in keep_extra]


def _wide_edge(words, page_width):
    """The left edge of the page's full lines. In the Psalms the commentary under a verse starts left of
    the verse column, so the recurring word start (body_lines) can cut its lines short."""
    lefts = sorted(line['left'] for line in body_lines(words, page_width, edge=0))
    return lefts[len(lefts) // 10] if lefts else None


def transkribus_pages(book, tk_dir=None, wide_edge=False):
    """Pages of one book from the Transkribus split, in strip order.

    Supports both NT manifest.json layout (~/facsimiles/transkribus/pages/<book>) and
    OT per-page numbered TSV layout (<book>-001.tess.tsv + .vision.tsv + .jpg)."""
    import json
    tk = _tk_dir(tk_dir)
    bdir = tk / book
    pages = []
    mf = bdir / 'manifest.json'
    if mf.exists():
        for m in json.loads(mf.read_text()):
            tsv = bdir / f"{m['id']}.tsv"
            words = read_tsv(tsv)
            width = read_page_width(tsv) or max((w['left'] + w['width'] for w in words), default=1)
            body = body_lines([w for w in words if w['block'] < 90], width, edge=m.get('edge'))
            img = bdir / f"{m['id']}.jpg"
            if img.exists():
                mark_indents(body, img, width)
            chs = [int(m['id'].split('/')[0])] if m['src'] == 'sancta' else []
            pages.append(dict(chapters=chs, src=f"{book}/{m['id']}", pdf=m.get('pdf'), body=body,
                              text=(bdir / f"{m['id']}.txt").read_text(errors='replace'),
                              catch=catchword(words, width)))
        return pages
    tsvs = _order_ot_tsvs(book, bdir, sorted(bdir.glob('*.tess.tsv')))
    for tsv in tsvs:
        stem = tsv.name[:-len('.tess.tsv')]
        words = read_tsv(tsv)
        width = read_page_width(tsv) or max((w['left'] + w['width'] for w in words), default=1)
        body = body_lines(words, width, edge=_wide_edge(words, width) if wide_edge else None)
        img = bdir / f'{stem}.jpg'
        if img.exists():
            mark_indents(body, img, width)
        vis = bdir / f'{stem}.vision.tsv'
        txt = tsv_text(vis) if vis.exists() else tsv_text(tsv)
        pages.append(dict(chapters=[], src=f'{book}/{stem}', pdf=None, body=body,
                          text=txt, catch=catchword(words, width)))
    return pages


def book_pages(book, source=None):
    """source: 'tesseract' (sancta-scan, default) or 'transkribus'; env WS_OCR sets it."""
    import os
    if (source or os.environ.get('WS_OCR', 'tesseract')) == 'transkribus':
        return transkribus_pages(book)
    if (source or os.environ.get('WS_OCR')) == 'kraken':  # written by rhemes/kraken_tsv.py
        return transkribus_pages(book, Path.home() / 'facsimiles/kraken-spike/ot2/tsv', wide_edge=True)
    pages = []
    for ch, n, tsv, txt, also in scan_pages(book):
        words = read_tsv(tsv)
        width = max((w['left'] + w['width'] for w in words), default=1)
        body = body_lines(words, width)
        img = IMG / book / str(ch) / 'hires' / f'{n}.jpg'
        if img.exists():
            mark_indents(body, img, max(width, read_page_width(tsv)))
        pages.append(dict(chapters=[ch] + also, src=f'{book}/{ch}/{n}', body=body, text=txt,
                          catch=catchword(words, width)))
    return pages


def scan_pages(book):
    """The sancta-scan pages of one book, in order: (chapter, n, Tesseract tsv, text, later chapters
    that start on it). A chapter that starts mid-page repeats that page; the repeat is merged."""
    out, seen = [], {}
    for ch in sorted(int(p.name) for p in (SCAN / book).iterdir() if p.name.isdigit()):
        n = 1
        while (SCAN / book / str(ch) / f'{n}.tsv').exists():
            txt = (SCAN / book / str(ch) / f'{n}.txt').read_text(errors='replace')
            h = hashlib.sha1(re.sub(r'\s+', '', txt).encode()).hexdigest()
            if h in seen:
                out[seen[h]][4].append(ch)
            else:
                seen[h] = len(out)
                out.append((ch, n, SCAN / book / str(ch) / f'{n}.tsv', txt, []))
            n += 1
    return out


VISION = '.vision.tsv'


def scan_vision(book, ch, n):
    """Apple Vision's reading of one sancta-scan page (rh.py ocr-vision on the hires image)."""
    return IMG / book / str(ch) / 'hires' / f'{n}{VISION}'


def tsv_text(tsv):
    """A TSV's words as text, one OCR line per line."""
    lines = {}
    for w in read_tsv(tsv):
        lines.setdefault((w['block'], w['par'], w['line']), []).append(w['text'])
    return '\n'.join(' '.join(ws) for ws in lines.values())


def vision_pages(book):
    """Vision's text per page, in book_pages order: on the Transkribus cut pages where the book has
    them, else on the sancta scans (Matthew). A page without a .vision.tsv gives ''."""
    if (TK / book / 'manifest.json').exists():
        tsvs = [TK / book / f"{m['id']}{VISION}" for m in json.loads((TK / book / 'manifest.json').read_text())]
    else:
        tsvs = [scan_vision(book, ch, n) for ch, n, *_ in scan_pages(book)]
    return [dict(text=tsv_text(t) if t.exists() else '') for t in tsvs]


def ocr_by_page(book, source):
    """OCR page text keyed by wiki page, numbered as generate.py numbers them (after the Argument).
    source: 'tesseract', 'transkribus' or 'vision'."""
    from . import config
    if source == 'transkribus' and not (TK / book / 'manifest.json').exists():
        return {}  # Matthew was read with Tesseract only (and Vision: source 'vision')
    cfg = load_books()[book]
    first = cfg['first']
    if config.book(book).argument_page == first:  # chapter 1 starts after the Argument's pages
        first += config.argument_pages(book)
    pages = vision_pages(book) if source == 'vision' else book_pages(book, source)
    return {first + n: p['text'] for n, p in enumerate(pages) if first + n <= cfg['last'] and (p['text'] or source != 'vision')}
