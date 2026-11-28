"""Replace whole XML words around a gap with the print reading.

usage: wordfix.py edits.tsv [--write]
edits.tsv: book <TAB> pb <TAB> old <TAB> new [<TAB> comment]
  old  the XML text as gaps.py shows it (● per lost letter, ⁂ per lost word/span, line-end markers left out).
       It must contain a gap and occur exactly once on that printed page.
  new  the print reading. Write | for a hyphenated line end (<g ref="char:EOLhyphen"/>), ¦ for an
       unhyphenated one (<g ref="char:EOLunhyphen"/>), ▪ for <g ref="char:punc">▪</g>. Macrons may be precomposed.
Refused: an `old` that crosses any tag other than gap/g, or a `new` with fewer line-end markers than the XML span.
Edits are applied from the end of the file back, so their offsets stay valid.
"""
import os, sys, re, html, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import XML
import gaps as GP

EOL = {'|': '<g ref="char:EOLhyphen"/>', '¦': '<g ref="char:EOLunhyphen"/>'}
STROKE = '<g ref="char:cmbAbbrStroke">̄</g>'
PUNC = '<g ref="char:punc">▪</g>'
OK_TAG = re.compile(r'<(/?)(gap|desc|g)\b[^>]*>')


def markup(t):
    out = []
    for ch in t:
        if ch in EOL:
            out.append(EOL[ch])
        elif ch == '▪':
            out.append(PUNC)
        else:
            out.append(html.escape(unicodedata.normalize('NFD', ch), quote=False).replace('̄', STROKE))
    return unicodedata.normalize('NFC', ''.join(out))


def match_at(chars, i, old):
    """Match NFC `old` against stream chars from i; a precomposed char may match its NFD sequence."""
    j = i
    for ch in old:
        if ch == ' ':
            if j >= len(chars) or chars[j][0] != ' ':
                return None
            while j < len(chars) and chars[j][0] == ' ':
                j += 1
            continue
        if j < len(chars) and chars[j][0] == ch:
            j += 1
            continue
        d = unicodedata.normalize('NFD', ch)
        if len(d) > 1 and ''.join(c[0] for c in chars[j:j + len(d)]) == d:
            j += len(d)
            continue
        return None
    return j


def find(streams, pb, old):
    hits = []
    for st in streams:
        ch = st['chars']
        for i in range(len(ch)):
            if ch[i][0] != old[0] and unicodedata.normalize('NFD', old[0])[0] != ch[i][0]:
                continue
            j = match_at(ch, i, old)
            if j is None:
                continue
            if any(c[2] == pb for c in ch[i:j]):
                hits.append(ch[i:j])
    return hits


def gap_only(old, new, span):
    """[((gap_start, gap_end), text)] when `new` is `old` with only its ●/⁂ filled in, else None."""
    pat = ''.join('(.)' if c == '●' else '(.+?)' if c == '⁂' else r'\s+' if c == ' ' else re.escape(c) for c in old)
    m = re.fullmatch(pat, new)
    gaps = [c for c in span if c[1] is not None]
    if not m or len(m.groups()) != len(gaps):
        return None
    out = {}
    for c, t in zip(gaps, m.groups()):
        out.setdefault((c[3], c[4]), []).append(t)
    return [(k, ''.join(v)) for k, v in out.items()]


def main():
    rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[1], encoding='utf-8') if l.strip() and not l.startswith('#')]
    write = '--write' in sys.argv
    raw = open(XML, encoding='utf-8').read()
    names = dict((s, n) for n, s in GP.BOOKS)
    order = [s for _, s in GP.BOOKS]
    cache = {}
    edits, bad = [], []
    for r in rows:
        book, pb, old, new = r[0], int(r[1]), unicodedata.normalize('NFC', r[2]), unicodedata.normalize('NFC', r[3])
        if not ('●' in old or '⁂' in old):
            bad.append((r, 'old has no gap')); continue
        if book not in cache:
            a = raw.index(f'<div n="{names[book]}" type="book">')
            b = raw.index(f'<div n="{names[order[order.index(book) + 1]]}" type="book">')
            cache[book] = GP.streams(raw, a, b)[0]
        hits = find(cache[book], pb, old)
        if len(hits) != 1:
            bad.append((r, f'{len(hits)} matches')); continue
        span = hits[0]
        if any(len(c) < 5 for c in span):
            bad.append((r, 'crosses a block boundary')); continue
        fills = gap_only(old, new, span)
        if fills is not None:
            # new differs from old only at the gaps: replace just the gap elements, keep all markup around them
            edits.extend((gs, ge, markup(t), r) for (gs, ge), t in fills)
            continue
        s, e = span[0][3], span[-1][4]
        seg = raw[s:e]
        other = [t for t in re.findall(r'<[^>]+>', seg) if not OK_TAG.fullmatch(t)]
        if other:
            bad.append((r, f'crosses {other[:2]}')); continue
        n_eol = seg.count('char:EOLhyphen') + seg.count('char:EOLunhyphen')
        if sum(new.count(m) for m in EOL) < n_eol:
            bad.append((r, f'new drops {n_eol} line-end marker(s)')); continue
        if seg.count('char:punc') > new.count('▪'):
            bad.append((r, 'new drops a ▪')); continue
        edits.append((s, e, markup(new), r))
    edits.sort()
    for x, y in zip(edits, edits[1:]):
        if x[1] > y[0]:
            bad.append((y[3], 'overlaps ' + x[3][2]))
    if bad:
        for r, why in bad:
            print('REFUSED', r[0], r[1], r[2], '->', r[3], ':', why)
    print(len(edits), 'edits ok,', len(bad), 'refused')
    out = raw
    for s, e, m, r in sorted(edits, reverse=True):
        out = out[:s] + m + out[e:]
    removed = raw.count('<gap ') - out.count('<gap ')
    print('gap elements removed:', removed)
    if write and not bad:
        open(XML, 'w', encoding='utf-8').write(out)
        print('written', XML)
    elif write:
        print('not written: fix the refused rows first')


if __name__ == '__main__':
    main()
