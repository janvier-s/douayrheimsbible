"""Which books a run covers, and where each one is in the XML.

The order and the range come from the volume's books.json; each book's span is its own
<div n="…" type="book"> in the XML, found by name (xmlspan's table of OT div names), up to the next
book div or </body>. Nothing here is hard-coded per book.
"""
import json
import re

from ..xmlspan import _OT_BOOKN

DIV = re.compile(r'<div n="([^"]*)" type="book">')


def order(books_json):
    """Book slugs in books.json order."""
    with open(books_json, encoding='utf-8') as f:
        return list(json.load(f))


def parse_range(spec, slugs):
    """'A..B' (inclusive, in books.json order), 'A,B,…' or 'A' -> list of slugs. An unknown slug is an error."""
    def idx(s):
        if s not in slugs:
            raise SystemExit(f'xml-gaps: unknown book {s!r}; books.json has {", ".join(slugs)}')
        return slugs.index(s)
    if '..' in spec:
        a, b = spec.split('..', 1)
        i, j = idx(a), idx(b)
        if j < i:
            raise SystemExit(f'xml-gaps: {spec}: {b} comes before {a} in books.json')
        return slugs[i:j + 1]
    return [slugs[idx(s)] for s in spec.split(',') if s]


def spans(raw):
    """slug -> (start, end, div name) for every book div in the XML whose name xmlspan knows."""
    hits = [(m.start(), m.group(1)) for m in DIV.finditer(raw)]
    out = {}
    for i, (a, name) in enumerate(hits):
        end_body = raw.find('</body>', a)  # its own tome's </body>
        b = min(hits[i + 1][0] if i + 1 < len(hits) else len(raw), end_body if end_body > a else len(raw))
        slug = _OT_BOOKN.get(name)
        if slug:
            out[slug] = (a, b, name)
    return out


def book_spans(raw, slugs):
    """slug -> (start, end, name) for the given slugs; a slug with no div in the XML is an error."""
    sp = spans(raw)
    missing = [s for s in slugs if s not in sp]
    if missing:
        raise SystemExit(f'xml-gaps: no <div type="book"> in the XML for {", ".join(missing)}')
    return {s: sp[s] for s in slugs}


def gap_counts(raw, sp):
    """slug -> number of <gap elements in its span."""
    return {s: raw.count('<gap ', a, b) + raw.count('<gap>', a, b) for s, (a, b, _) in sp.items()}


def outside_count(raw, sp):
    """<gap elements outside the given spans (must not change when a run writes only its own books)."""
    return raw.count('<gap ') + raw.count('<gap>') - sum(gap_counts(raw, sp).values())
