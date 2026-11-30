"""A16049.xml cut into per-book character spans, so a fix's `old` is looked up in its own book only.

spans(xml) partitions <text>'s content plus its closing tag: `front` runs from the end of <text …> to <body;
inside <body> each top-level <div starts a section: a book div gets its book key, an argument
the next book's key, any other section the previous key (`front` before the first book);
`back` runs from </body> through </text> (both tags included, so an insertion of <back> has
anchors), and exists even with no <back> element.
A <group> of several <text>s (A11777.xml: the 1609 tome, then the 1610 tome) is cut per tome: each
book stops at its own </body>; what lies between one </body> and the next tome's first <div> is
`back-1` (to that tome's </text>) and `front-2` (the next tome's title, approbation, prefaces), and so on;
the last tome's back matter is `back`.
Neighbouring sections with the same key merge. Found on the raw text, never by parsing, so
offsets are offsets into the file's own characters.
"""
import re

from .xmldiff import BOOKN

_REV = {v: k for k, v in BOOKN.items()}
_OT_BOOKN = {
    'Genesis': 'genesis', 'Exodus': 'exodus', 'Leviticus': 'leviticus', 'Numbers': 'numbers', 'Deuteronomy': 'deuteronomy',
    'Joshua': 'josue', 'Judges': 'judges', 'Ruth': 'ruth',
    '1 Kings (1 Samuel)': '1-kings', '2 Kings (2 Samuel)': '2-kings', '3 Kings (1 Kings)': '3-kings', '4 Kings (2 Kings)': '4-kings',
    '1 Chronicles': '1-paralipomenon', '2 Chronicles': '2-paralipomenon',
    'Ezra (1 Esdras)': '1-esdras', 'Nehemiah (2 Esdras)': '2-esdras',
    'Tobit (Tobias)': 'tobias', 'Judith': 'judith', 'Esther': 'esther', 'Job': 'job',
    'Psalms': 'psalms', 'Proverbs': 'proverbs', 'Ecclesiastes': 'ecclesiastes',
    'Song of Solomon (Canticles)': 'canticle-of-canticles', 'Wisdom': 'wisdom', 'Ecclesiasticus (Sirach)': 'ecclesiasticus',
    'Isaiah': 'isaias', 'Jeremiah': 'jeremias', 'Lamentations': 'lamentations', 'Baruch': 'baruch',
    'Ezechiel': 'ezechiel', 'Daniel': 'daniel', 'Hosea': 'osee', 'Joel': 'joel', 'Amos': 'amos',
    'Obadiah': 'abdias', 'Jonah': 'jonas', 'Micah': 'micheas', 'Nahum': 'nahum', 'Habbakuk': 'habacuc',
    'Zephaniah (Sophonias)': 'sophonias', 'Haggai': 'aggeus', 'Zechariah': 'zacharias', 'Malachi': 'malachias',
    '1 Maccabees': '1-machabees', '2 Maccabees': '2-machabees',
    'Prayer of Manassses': 'prayer-of-manasses', '3 Esdras (1 Esdras)': '3-esdras', '4 Esdras (2 Esdras)': '4-esdras',
}
_BOOK_TYPES = ('gospel', 'book', 'epistle', 'prophecy', 'apocalypse')
_DIV = re.compile(r'<div\b[^>]*>|</div\s*>')
_ATTR = re.compile(r'(\w+)="([^"]*)"')
_BODY_RE = re.compile(r'<body\b[^>]*>(.*?)</body>', re.S)


def book_key(div_type, n):
    if (div_type, n) in _REV:
        return _REV[(div_type, n)]
    if n in _OT_BOOKN:
        return _OT_BOOKN[n]
    return re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')


def _top_divs(xml, start, end):
    """(offset, attrs) of each top-level <div between start and end."""
    out, depth = [], 0
    for m in _DIV.finditer(xml, start, end):
        if m.group(0).startswith('</'):
            depth -= 1
        else:
            if depth == 0:
                out.append((m.start(), dict(_ATTR.findall(m.group(0)))))
            if not m.group(0).endswith('/>'):
                depth += 1
    return out


def _book_divs_in(xml, start, end):
    """Collect book-level divs inside a <body>, descending into <div type="part|books|testament"> wrappers."""
    out = []
    for off, at in _top_divs(xml, start, end):
        if at.get('type') in ('books', 'testament', 'part', 'volume', 'tome'):
            # find matching close for this wrapper
            depth, close = 0, end
            for m in _DIV.finditer(xml, off, end):
                if m.group(0).startswith('</'):
                    depth -= 1
                    if depth == 0:
                        close = m.start()
                        break
                elif not m.group(0).endswith('/>'):
                    depth += 1
            inner_start = xml.index('>', off) + 1
            sub = _book_divs_in(xml, inner_start, close)
            if sub:
                out.extend(sub)
                continue
        out.append((off, at))
    return out


def spans(xml):
    t = xml.index('<text')
    a = xml.index('>', t) + 1
    bodies = list(_BODY_RE.finditer(xml, a))
    if not bodies:
        raise ValueError('no <body> in XML')
    b = xml.rindex('</text>')
    if len(bodies) == 1:
        body_in, body_close = bodies[0].start(1), bodies[0].end(1)
        divs = _top_divs(xml, body_in, body_close)
    else:
        body_in, body_close = bodies[0].start(1), bodies[-1].end(1)
        divs, tomes = [], []
        for bm in bodies:
            ds = _book_divs_in(xml, bm.start(1), bm.end(1))
            divs.extend(ds)
            tomes.append((bm.end(1), ds[0][0] if ds else None))
    keys = []
    for i, (off, at) in enumerate(divs):
        if 'n' in at and at.get('type') in _BOOK_TYPES:
            keys.append(book_key(at['type'], at['n']))
        elif at.get('type') == 'argument':
            snippet = xml[off:off + 120]
            if 'PHILEMON' in snippet:
                keys.append('philemon')
            else:
                nxt = next((book_key(x['type'], x['n']) for _, x in divs[i + 1:]
                            if 'n' in x and x.get('type') in _BOOK_TYPES), None)
                keys.append(nxt)
        else:
            keys.append(None)
    raw = [('front', a, divs[0][0] if divs else body_close)]
    # tome k (1-based) ends at closes[k-1]; the next tome's first div is firsts[k]
    closes = [c for c, _ in tomes] if len(bodies) > 1 else [body_close]
    firsts = {f: k for k, (_, f) in enumerate(tomes) if f is not None and k} if len(bodies) > 1 else {}
    for i, (off, _) in enumerate(divs):
        if off in firsts:  # a new tome: the previous tome's back matter, then this tome's front matter
            k = firsts[off]
            close = closes[k - 1]
            text_end = xml.index('</text>', close) + len('</text>')
            raw.append((f'back-{k}', close, text_end))
            raw.append((f'front-{k + 1}', text_end, off))
        key = keys[i] or raw[-1][0]  # a non-book div opening a tome stays in its front-N
        own_close = next(c for c in closes if c >= off)
        stop = min(divs[i + 1][0] if i + 1 < len(divs) else body_close, own_close)
        raw.append((key, off, stop))
    raw.append(('back', body_close, b + len('</text>')))
    out = []
    for k, s, e in raw:
        if out and out[-1][0] == k:
            out[-1] = (k, out[-1][1], e)
        else:
            out.append((k, s, e))
    return out


def span(xml, book):
    hits = [(s, e) for k, s, e in spans(xml) if k == book]
    if len(hits) != 1:
        raise ValueError(f'{book}: {len(hits)} spans in the XML')
    return hits[0]
