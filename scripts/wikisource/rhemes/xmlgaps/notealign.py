"""Fill gaps by aligning each XML note, as a whole, with its own note in the odr-original JSON.

usage: notealign.py gaps.json out.tsv [--min 0.6] | notealign.py gaps.json out.tsv --by-anchor
1. Each gap row is grouped by the XML <note> (or paragraph window) that holds it.
2. The JSON text whose legible words best match that note is chosen. The best match must score at least --min,
   and the runner-up must score clearly lower (no ties). Article and intro notes of Genesis and Exodus are
   skipped, because their JSON is in modern spelling.
3. The two token lists are diffed. Where the XML tokens between two matched neighbours all hold gaps, the JSON
   tokens between the same neighbours are the proposed reading. The proposal must fit the gap pattern
   letter for letter (● = one letter, ⁂ = one or more words).
Writes out.tsv in wordfix.py format (book, pb, old, new, comment) and prints the rows it refused.
"""
import os, sys, re, json, difflib, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))
from paths import XML, DATA
import notecrops as NC
from rhemes import loc as L

PUNCT = '.,;:()[]▪&?!"\'·'


def norm(t):
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if not unicodedata.combining(c)).lower().replace('ſ', 's').replace('v', 'u').replace('j', 'i')
    return t.strip(PUNCT)


def is_gap(t):
    return '●' in t or '⁂' in t


def plain(s):
    s = re.sub(r'<mn>.*?</mn>|<na>.*?</na>', ' ', s)
    s = re.sub(r'<[^>]+>', '', s)
    return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', s)).strip()


def fits(old, new):
    pat = ''.join('[^ ]' if c == '●' else '.+?' if c == '⁂' else r' +' if c == ' ' else re.escape(c) for c in old)
    return re.fullmatch(pat, new) is not None


def json_texts(book):
    st = L.load_store(DATA, book)
    out = []
    for loc, c, k in L.iter_locs(st):
        v = c.get(k) if isinstance(c, dict) else None
        if not isinstance(v, str) or not v.strip():
            continue
        if book in ('genesis', 'exodus') and (':art' in loc or loc.startswith('arg')):
            continue
        p = plain(v)
        out.append((loc, p, [norm(t) for t in p.split()]))
    return out


def best_text(xtoks, texts):
    want = [norm(t) for t in xtoks if not is_gap(t) and norm(t)]
    if not want:
        return None
    scored = []
    for loc, s in texts:
        jt = [norm(t) for t in s.split()]
        sm = difflib.SequenceMatcher(None, want, jt, autojunk=False)
        m = sum(b.size for b in sm.get_matching_blocks())
        if m == 0:
            continue
        scored.append((m / len(want), m, loc, s))
    scored.sort(key=lambda x: (-x[0], -x[1]))
    if not scored:
        return None
    if len(scored) > 1 and scored[1][0] >= scored[0][0] - 0.1 and scored[1][1] >= scored[0][1]:
        same = [x for x in scored if x[0] == scored[0][0] and x[3] == scored[0][3]]
        if len(same) < 2:
            return ('tie', scored[:2])
    return scored[0]


def all_notes(raw, book):
    """[(raw_start, tokens)] for every <note> of the book in XML order."""
    names = dict((sl, nm) for nm, sl in NC.GP.BOOKS) if hasattr(NC, 'GP') else None
    import gaps as GP
    names = dict((sl, nm) for nm, sl in GP.BOOKS)
    order = [sl for _, sl in GP.BOOKS]
    a = raw.index(f'<div n="{names[book]}" type="book">')
    b = raw.index(f'<div n="{names[order[order.index(book) + 1]]}" type="book">')
    out = []
    for m in re.finditer(r'<note\b.*?</note>', raw[a:b], re.S):
        t = NC.note_text(raw, a + m.start(), a + m.end())
        out.append((a + m.start(), t.replace('-|', '').replace('|', '').split()))
    return out


def scores(xtoks, texts, idx):
    want = [norm(t) for t in xtoks if not is_gap(t) and norm(t)]
    if not want:
        return want, []
    cand = set()
    for w in set(want):
        if len(w) > 1 or w.isdigit():
            cand |= idx.get(w, set())
    out = []
    for i in cand:
        jt = texts[i][2]
        sm = difflib.SequenceMatcher(None, want, jt, autojunk=False)
        m = sum(b.size for b in sm.get_matching_blocks())
        out.append((m / len(want), m, i))
    out.sort(key=lambda x: (-x[0], -x[1]))
    return want, out


def cv(loc):
    """(chapter, verse) order key of a JSON loc; None for intros and other unordered texts."""
    m = re.match(r'(\d+):(\d+|sum|art\d+)', loc)
    if not m:
        return None
    v = m.group(2)
    return (int(m.group(1)), int(v) if v.isdigit() else 0)


def anchors(raw, book, texts, idx):
    """raw_start -> JSON text index for XML notes that match one JSON text clearly (score>=0.85, >=3 words)."""
    res = {}
    for st, toks in all_notes(raw, book):
        want, sc = scores(toks, texts, idx)
        if len(want) < 3 or not sc or sc[0][0] < 0.85:
            continue
        if len(sc) > 1 and sc[1][0] >= sc[0][0] - 0.05:
            continue
        res[st] = sc[0][2]
    return res


def main():
    G = json.load(open(sys.argv[1]))
    outp = sys.argv[2]
    mn = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 0.6
    raw = open(XML, encoding='utf-8').read()
    notes = NC.notes_of(G, raw)
    cache, rows, refused = {}, [], []
    for n in notes:
        book = n['book']
        if book not in cache:
            texts = json_texts(book)
            idx = {}
            for i, (_, _, jt) in enumerate(texts):
                for w in jt:
                    idx.setdefault(w, set()).add(i)
            anc = anchors(raw, book, texts, idx)
            cache[book] = (texts, idx, sorted(anc.items()))
        texts, idx, anc = cache[book]
        xt = n['text'].replace('-|', '').replace('|', '').split()
        want, sc = scores(xt, texts, idx)
        if not sc:
            refused.append((n, 'no JSON note shares a word')); continue
        top = [x for x in sc if x[0] >= sc[0][0] - 0.05 and x[1] >= sc[0][1]]
        how = 'unique'
        if len(top) > 1:
            ks = [(st, cv(texts[j][0])) for st, j in anc if cv(texts[j][0])]
            before = [k for st, k in ks if st < n['at']]
            after = [k for st, k in ks if st > n['at']]
            cp = before[-1] if before else None
            cn = after[0] if after else None
            if not cp or not cn or abs(cp[0] - cn[0]) > 2:
                refused.append((n, f'{len(top)} JSON notes tie; neighbouring anchors {cp} {cn} disagree')); continue
            lo, hi = min(cp, cn), max(cp, cn)
            inside = [x for x in sc if cv(texts[x[2]][0]) and lo <= cv(texts[x[2]][0]) <= hi]
            top = [x for x in inside if x[0] >= inside[0][0] - 0.0001 and x[1] >= inside[0][1]] if inside else []
            how = f'between anchors {lo}..{hi}'
            if len(top) > 1:
                close = [x for x in top if 0.6 <= len(texts[x[2]][2]) / max(1, len(xt)) <= 1.7]
                if len(close) == 1:
                    top = close; how += ' (the only tied note of similar length)'
            if len(top) > 1 and len({texts[x[2]][1] for x in top}) == 1:
                top = top[:1]; how += ' (tied notes have the same text)'
            if len(top) != 1:
                refused.append((n, f'{len(top)} JSON notes tie {how}: ' + ' / '.join(texts[x[2]][1][:40] for x in top[:3]))); continue
        score, m, i = top[0]
        loc, s, _ = texts[i]
        if score < mn or m < 2:
            refused.append((n, f'best JSON note {loc} scores {score:.2f} ({m} words)')); continue
        jt = s.split()
        sm = difflib.SequenceMatcher(None, [('\x00' if is_gap(t) else norm(t)) for t in xt], [norm(t) for t in jt], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'equal':
                continue
            xs = xt[i1:i2]
            if not xs or not any(is_gap(t) for t in xs):
                continue
            if not all(is_gap(t) for t in xs):
                refused.append((n, f'mixed span {" ".join(xs)!r} ~ {" ".join(jt[j1:j2])!r}')); continue
            old, new = ' '.join(xs), ' '.join(jt[j1:j2])
            if not new or not fits(old, new):
                refused.append((n, f'{old!r} ~ {new!r} does not fit')); continue
            # widen with the matched neighbours so the old text is unique on the page
            lft = xt[i1 - 1] if i1 > 0 else ''
            rgt = xt[i2] if i2 < len(xt) else ''
            o = ' '.join(x for x in (lft, old, rgt) if x)
            w = ' '.join(x for x in (lft, new, rgt) if x)
            rows.append((n['book'], n['pb'], o, w, f'{loc} {score:.2f} {how}'))
    with open(outp, 'w', encoding='utf-8') as f:
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')
    for n, why in refused:
        print('REFUSED', n['book'], n['pb'], ' '.join(n['toks']), ':', why)
    print(len(rows), 'proposals,', len(refused), 'refused')




def by_anchor(G, raw):
    """Second method for short notes: place the note by the body words before its mark, then take the
    JSON note or cross reference of that verse (or annotation) that fits the gap pattern. Only one may fit."""
    notes = NC.notes_of(G, raw)
    rows, refused, cache = [], [], {}
    for n in notes:
        if n['book'] not in cache:
            st = L.load_store(DATA, n['book'])
            cache[n['book']] = [(loc, plain(c[k])) for loc, c, k in L.iter_locs(st)
                                if isinstance(c, dict) and isinstance(c.get(k), str)]
        texts = cache[n['book']]
        fs = lambda w: norm(w).replace('f', 's').replace('w', 'uu')
        B = [fs(w) for w in n['before'] if fs(w)]
        if len(B) < 3:
            refused.append((n, 'too few body words before the note')); continue
        homes = []
        for loc, s in texts:
            if '/' in loc or ':title' in loc or '#' in loc:
                continue
            jt = [fs(t) for t in s.split()]
            jt = [t for t in jt if t]
            k = len(B)
            for i in range(len(jt) - k + 1):
                if jt[i:i + k] == B:
                    homes.append(loc); break
        if len(set(homes)) != 1:
            refused.append((n, f'body words {" ".join(B)!r} found in {len(set(homes))} places')); continue
        home = homes[0]
        old = n['text'].replace('-|', '').replace('|', '')
        fit = sorted({s for loc, s in texts if loc.startswith(home + '/') and fits(old, s)})
        if len(fit) != 1:
            refused.append((n, f'{home}: {len(fit)} notes fit {old!r}' + (f' {fit[:3]}' if fit else ''))); continue
        rows.append((n['book'], n['pb'], old, fit[0], f'{home} by anchor'))
    return rows, refused


if __name__ == '__main__':
    if '--by-anchor' in sys.argv:
        G = json.load(open(sys.argv[1]))
        rows, refused = by_anchor(G, open(XML, encoding='utf-8').read())
        with open(sys.argv[2], 'w', encoding='utf-8') as f:
            for r in rows:
                f.write('\t'.join(str(x) for x in r) + '\n')
        for n, why in refused:
            print('REFUSED', n['book'], n['pb'], ' '.join(n['toks']), ':', why)
        print(len(rows), 'proposals,', len(refused), 'refused')
    else:
        main()
