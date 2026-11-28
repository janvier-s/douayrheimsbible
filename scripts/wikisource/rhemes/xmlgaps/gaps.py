"""Extract every <gap> in A11777.xml (Genesis..3 Kings) as a token pattern with context.

Output: gaps.json, list of dicts:
  id, book, pb, where (body|note|ann|arg|tract|head), tok (with ● per lost letter, ⁂ for word/span),
  L (up to 4 tokens before), R (up to 4 after), gaps [[start,end,extent]...] raw offsets.
"""
import os, re, json, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import XML
BOOKS = [('Genesis', 'genesis'), ('Exodus', 'exodus'), ('Leviticus', 'leviticus'), ('Numbers', 'numbers'),
         ('Deuteronomy', 'deuteronomy'), ('Joshua', 'josue'), ('Judges', 'judges'), ('Ruth', 'ruth'),
         ('1 Kings (1 Samuel)', '1-kings'), ('2 Kings (2 Samuel)', '2-kings'), ('3 Kings (1 Kings)', '3-kings'),
         ('4 Kings (2 Kings)', '4-kings')]
BLOCK = {'p', 'div', 'head', 'item', 'list', 'cell', 'row', 'table', 'argument', 'closer', 'trailer', 'signed',
         'milestone', 'pb', 'note', 'label', 'q', 'seg', 'dateline', 'date'}
TAG = re.compile(r'<(/?)([a-zA-Z]+)([^>]*?)(/?)>')
LET = {'1 letter': 1, '2 letters': 2, '3 letters': 3, '4 letters': 4, '5 letters': 5}


def streams(raw, a, b):
    """yield (stream_kind, chars, meta) where chars = list of (ch, gapidx|None, pb, raw_start, raw_end)."""
    out = []
    stack = []  # open streams: dict(kind, chars)
    divs = []
    cur = {'kind': 'body', 'chars': [], 'book': None}
    pbs = re.findall(r'<pb n="(\d+)"', raw[:a])
    pb = int(pbs[-1]) if pbs else None
    gaps = []
    i = a
    g_mode = None
    while i < b:
        if raw[i] == '<':
            m = TAG.match(raw, i)
            close, name, attrs, selfc = m.group(1), m.group(2), m.group(3), m.group(4)
            j = m.end()
            if name == 'gap' and not close:
                k = raw.index('</gap>', j) + 6 if not selfc else j
                ext = (re.search(r"extent=\"([^\"]*)\"", attrs) or re.search("(x)?", "")).group(1) or "?"
                gi = len(gaps)
                gaps.append((i, k, ext))
                n = LET.get(ext)
                for _ in range(n or 1):
                    cur['chars'].append(('●' if n else '⁂', gi, pb, i, k))
                i = k
                continue
            if name == 'pb' and not close:
                pb = int(re.search(r'n="(\d+)"', attrs).group(1)) if re.search(r'n="(\d+)"', attrs) else pb
            if name == 'div':
                if close:
                    divs and divs.pop()
                elif not selfc:
                    t = re.search(r'type="([^"]*)"', attrs)
                    divs.append(t.group(1) if t else '')
            if name == 'note' and not selfc:
                if not close:
                    stack.append(cur)
                    kind = 'note'
                    cur = {'kind': kind, 'chars': [], 'div': list(divs)}
                else:
                    out.append(cur)
                    cur = stack.pop()
                    cur['chars'].append((' ', None, pb))
                i = j
                continue
            if name == 'g' and not close and not selfc:
                ref = re.search(r'ref="([^"]*)"', attrs).group(1)
                k = raw.index('</g>', j)
                txt = raw[j:k]
                if ref.endswith('cmbAbbrStroke'):
                    txt = '̄'
                for ch in txt:
                    cur['chars'].append((ch, None, pb, i, k + 4))
                i = k + 4
                continue
            if name == 'g':
                i = j
                continue  # EOLhyphen / EOLunhyphen self-closing: join
            if name in BLOCK:
                if 'div' not in cur:
                    cur['div'] = list(divs)
                cur['chars'].append((' ', None, pb))
                if name in ('p', 'div', 'head') and not close and cur['kind'] == 'body':
                    # new paragraph: start a fresh body stream so context stays local
                    out.append(cur)
                    cur = {'kind': 'body', 'chars': [], 'div': list(divs)}
            i = j
            continue
        if raw[i] == '&':
            k = raw.index(';', i)
            ent = raw[i:k + 1]
            ch = {'&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&apos;': "'"}.get(ent, ent)
            cur['chars'].append((ch, None, pb, i, k + 1))
            i = k + 1
            continue
        ch = raw[i]
        cur['chars'].append((' ' if ch.isspace() else ch, None, pb, i, i + 1))
        i += 1
    out.append(cur)
    return out, gaps


def tokens(chars):
    toks, curt = [], []
    for c in chars:
        if c[0] == ' ':
            if curt:
                toks.append(curt); curt = []
        else:
            curt.append(c)
    if curt:
        toks.append(curt)
    return toks


def main():
    raw = open(XML, encoding='utf-8').read()
    starts = []
    for name, slug in BOOKS:
        starts.append((raw.index(f'<div n="{name}" type="book">'), slug))
    res = []
    for bi, (a, slug) in enumerate(starts[:-1]):
        b = starts[bi + 1][0]
        sts, gaps = streams(raw, a, b)
        seen = set()
        for st in sts:
            toks = tokens(st['chars'])
            div = st.get('div') or []
            where = st['kind']
            if where == 'body':
                for d in reversed(div):
                    if d in ('annotations', 'argument', 'tract', 'general_argument'):
                        where = {'annotations': 'ann', 'argument': 'arg', 'general_argument': 'arg'}.get(d, d); break
            for ti, t in enumerate(toks):
                gis = sorted({c[1] for c in t if c[1] is not None})
                if not gis:
                    continue
                s = ''.join(c[0] for c in t)
                L = [''.join(c[0] for c in x) for x in toks[max(0, ti - 4):ti]]
                R = [''.join(c[0] for c in x) for x in toks[ti + 1:ti + 5]]
                pb = next((c[2] for c in t if c[1] is not None), None)
                res.append({'id': f'{slug}-{gaps[gis[0]][0]}', 'book': slug, 'pb': pb, 'where': where,
                            'tok': unicodedata.normalize('NFC', s), 'L': L, 'R': R,
                            'gaps': [list(gaps[g]) for g in gis],
                            'gm': [gis.index(c[1]) for c in t if c[1] is not None],
                            'span': [t[0][3], t[-1][4]],
                            'Ls': [[x[0][3], x[-1][4]] for x in toks[max(0, ti - 4):ti]],
                            'Rs': [[x[0][3], x[-1][4]] for x in toks[ti + 1:ti + 5]]})
                seen.update(gis)
        miss = set(range(len(gaps))) - seen
        if miss:
            print(slug, 'unplaced gaps', len(miss), file=sys.stderr)
    json.dump(res, open(sys.argv[1], 'w'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(res), 'gap tokens;', sum(len(r['gaps']) for r in res), 'gap elements')
    print(Counter(r['book'] for r in res))
    print(Counter(r['where'] for r in res))


if __name__ == '__main__':
    main()
