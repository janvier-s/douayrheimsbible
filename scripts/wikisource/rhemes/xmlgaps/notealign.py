"""Stage a: fill gaps by aligning each XML note, as a whole, with its own note in the odr-original JSON.

align(G, raw, spans) -> (rows, whole, refused, handled gap ids)
1. The gap rows are grouped by the XML <note> (or paragraph window) that holds them.
2. The JSON text whose legible words best match that note is chosen (choose()). The best match must score at
   least `mn`; a tie is settled by the nearest uniquely matched notes before and after (anchors, ordered by
   chapter:verse), then by note length, then by the tied texts being identical; otherwise it is refused.
   Article and intro texts of Genesis and Exodus are skipped: their JSON is in modern spelling.
3. The two token lists are diffed. Where the XML tokens between two matched neighbours all hold gaps, the
   JSON tokens between the same neighbours are the reading; it must fit the gap pattern letter for letter
   (● = one letter, ⁂ = one or more words). These are `rows`.
4. Where the alignment is strong (strong()) but the XML letters around the gap are misread, the JSON words
   replace the XML words whole. These are `whole`, kept apart for review.
5. A lone ● or ●● opening a note, with no JSON word against it, is the note's :: mark: a {::} row.
by_anchor(G, raw) is the second method, for short citation notes: see its docstring.
Rows are wordfix rows (book, pb, old, new, comment).
"""
import difflib
import re
import unicodedata

from .. import loc as L
from . import books as B
from .notes import note_text, notes_of
from .paths import BOOKS_JSON, DATA

PUNCT = '.,;:()[]▪&?!"\'·'
STRONG = 0.85      # a note alignment at least this good may replace misread words around a gap
MARKS = ('●', '●●')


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


def modern(book, loc):
    """Genesis and Exodus article and intro JSON is in modern spelling: never evidence for the print."""
    return book in ('genesis', 'exodus') and (':art' in loc or loc.startswith('arg') or loc.startswith('intro'))


def json_texts(book):
    st = L.load_store(DATA, book)
    out = []
    for loc, c, k in L.iter_locs(st):
        v = c.get(k) if isinstance(c, dict) else None
        if not isinstance(v, str) or not v.strip() or modern(book, loc):
            continue
        p = plain(v)
        out.append((loc, p, [norm(t) for t in p.split()]))
    return out


def next_book(book, order=None):
    order = order or B.order(BOOKS_JSON)
    return order[order.index(book) + 1] if book in order and order.index(book) + 1 < len(order) else None


def book_texts(book, order=None):
    """The book's own texts plus the Argument and intro texts (arg:…) of the next book, prefixed with its slug:
    the XML puts a section printed before a book (the 1609 "Continuance" essays) at the end of the previous
    book's div, while the JSON has it as that next book's intro."""
    out = json_texts(book)
    nb = next_book(book, order)
    if nb:
        out += [(f'{nb} {loc}', p, t) for loc, p, t in json_texts(nb) if loc.startswith('arg')]
    return out


def index(texts):
    idx = {}
    for i, (_, _, jt) in enumerate(texts):
        for w in jt:
            idx.setdefault(w, set()).add(i)
    return idx


def all_notes(raw, a, b):
    """[(raw_start, tokens)] for every <note> between a and b in XML order."""
    out = []
    for m in re.finditer(r'<note\b.*?</note>', raw[a:b], re.S):
        t = note_text(raw, a + m.start(), a + m.end())
        out.append((a + m.start(), t.replace('-|', '').replace('|', '').split()))
    return out


def scores(xtoks, texts, idx):
    """(legible XML words, [(share of them matched, matched count, text index)] best first)."""
    want = [norm(t) for t in xtoks if not is_gap(t) and norm(t)]
    if not want:
        return want, []
    cand = set()
    for w in set(want):
        if len(w) > 1 or w.isdigit():
            cand |= idx.get(w, set())
    out = []
    for i in cand:
        sm = difflib.SequenceMatcher(None, want, texts[i][2], autojunk=False)
        m = sum(b.size for b in sm.get_matching_blocks())
        out.append((m / len(want), m, i))
    out.sort(key=lambda x: (-x[0], -x[1], x[2]))
    return want, out


def cv(loc):
    """(chapter, verse) order key of a JSON loc; None for intros and other unordered texts."""
    m = re.match(r'(\d+):(\d+|sum|art\d+)', loc)
    if not m:
        return None
    v = m.group(2)
    return (int(m.group(1)), int(v) if v.isdigit() else 0)


def anchors(notes, texts, idx):
    """[(raw_start, text index)] for XML notes that match one JSON text clearly (score>=0.85, >=3 words)."""
    res = []
    for st, toks in notes:
        want, sc = scores(toks, texts, idx)
        if len(want) < 3 or not sc or sc[0][0] < 0.85:
            continue
        if len(sc) > 1 and sc[1][0] >= sc[0][0] - 0.05:
            continue
        res.append((st, sc[0][2]))
    return res


def choose(sc, texts, anc, at, ntoks):
    """(best score entry, how) for a note at raw offset `at`, or (None, why) when the tie cannot be settled."""
    if not sc:
        return None, 'no JSON note shares a word'
    top = [x for x in sc if x[0] >= sc[0][0] - 0.05 and x[1] >= sc[0][1]]
    if len(top) == 1:
        return top[0], 'unique'
    ks = [(st, cv(texts[j][0])) for st, j in anc if cv(texts[j][0])]
    before = [k for st, k in ks if st < at]
    after = [k for st, k in ks if st > at]
    cp = before[-1] if before else None
    cn = after[0] if after else None
    if not cp or not cn or abs(cp[0] - cn[0]) > 2:
        return None, f'{len(top)} JSON notes tie; neighbouring anchors {cp} {cn} disagree'
    lo, hi = min(cp, cn), max(cp, cn)
    inside = [x for x in sc if cv(texts[x[2]][0]) and lo <= cv(texts[x[2]][0]) <= hi]
    top = [x for x in inside if x[0] >= inside[0][0] - 0.0001 and x[1] >= inside[0][1]] if inside else []
    how = f'between anchors {lo}..{hi}'
    if len(top) > 1:
        close = [x for x in top if 0.6 <= len(texts[x[2]][2]) / max(1, ntoks) <= 1.7]
        if len(close) == 1:
            top = close; how += ' (the only tied note of similar length)'
    if len(top) > 1 and len({texts[x[2]][1] for x in top}) == 1:
        top = top[:1]; how += ' (tied notes have the same text)'
    if len(top) != 1:
        return None, f'{len(top)} JSON notes tie {how}: ' + ' / '.join(texts[x[2]][1][:40] for x in top[:3])
    return top[0], how


def strong(score, xs, js, i1, i2, n):
    """A whole-word replacement is allowed when the note aligns at STRONG or better, the span has a matched
    neighbour on each side (or is at the note's edge), it holds the same number of words on both sides (at
    most 3), and each XML word still looks like its JSON word; or the XML words, joined, fit the one JSON word
    (a word the XML split with a stray space)."""
    if score < STRONG or not js or (i1 == 0 and i2 == n):
        return False
    if len(js) == 1 and 1 < len(xs) <= 3 and fits(''.join(xs), js[0]):
        return True
    if len(xs) != len(js) or len(xs) > 3:
        return False
    for x, j in zip(xs, js):
        known = norm(x.replace('●', '').replace('⁂', ''))
        if not known or difflib.SequenceMatcher(None, known, norm(j)).ratio() < 0.5:
            return False
    return True


def diff_rows(n, xt, jt, label, score):
    """(rows, whole, refused) from diffing a note's XML tokens `xt` with its JSON tokens `jt`."""
    rows, whole, refused = [], [], []
    sm = difflib.SequenceMatcher(None, [('\x00' if is_gap(t) else norm(t)) for t in xt], [norm(t) for t in jt],
                                 autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        xs, js = xt[i1:i2], jt[j1:j2]
        if op == 'equal' or not xs or not any(is_gap(t) for t in xs):
            continue
        lft = xt[i1 - 1] if i1 > 0 else ''
        rgt = xt[i2] if i2 < len(xt) else ''
        wrap = lambda mid: ' '.join(x for x in (lft, mid, rgt) if x)
        old, new = ' '.join(xs), ' '.join(js)
        if op == 'delete' and i1 == 0 and xs[0] in MARKS and len(xs) == 1 and n.get('is_note'):
            if rgt and not is_gap(rgt):
                rows.append((n['book'], n['pb'], f'{old} {rgt}', '{::}' + rgt, f'{label}; lone mark opening the note = ::'))
            else:
                refused.append((n, f'lone mark {old!r} before {rgt!r}'))
            continue
        mk = re.fullmatch(r'(●{1,2})([^●⁂]+)', xs[0]) if i1 == 0 and n.get('is_note') else None
        if mk and op == 'replace' and len(xs) == len(js) == 1 and norm(mk.group(2)) == norm(js[0]):
            rows.append((n['book'], n['pb'], wrap(old), '{::}' + wrap(new), f'{label}; mark opening the note = ::'))
            continue
        if all(is_gap(t) for t in xs) and new and fits(old, new):
            rows.append((n['book'], n['pb'], wrap(old), wrap(new), label))
            continue
        if strong(score, xs, js, i1, i2, len(xt)) and not is_gap(lft) and not is_gap(rgt):
            whole.append((n['book'], n['pb'], wrap(old), wrap(new), f'{label}; whole-word'))
            continue
        refused.append((n, f'{old!r} ~ {new!r} does not fit'))
    return rows, whole, refused


def align(G, raw, spans, mn=0.6):
    notes = notes_of(G, raw)
    cache, rows, whole, refused, handled = {}, [], [], [], set()
    for n in notes:
        book = n['book']
        if book not in cache:
            texts = book_texts(book)
            idx = index(texts)
            a, b, _ = spans[book]
            cache[book] = (texts, idx, sorted(anchors(all_notes(raw, a, b), texts, idx)))
        texts, idx, anc = cache[book]
        xt = n['text'].replace('-|', '').replace('|', '').split()
        want, sc = scores(xt, texts, idx)
        best, how = choose(sc, texts, anc, n['at'], len(xt))
        if best is None:
            refused.append((n, how)); continue
        score, m, i = best
        loc, s, _ = texts[i]
        if score < mn or m < 2:
            refused.append((n, f'best JSON note {loc} scores {score:.2f} ({m} words)')); continue
        r, w, f = diff_rows(n, xt, s.split(), f'align: JSON {loc} {score:.2f} {how}', score)
        rows += r; whole += w; refused += f
        if r or w:
            handled.update(n['ids'])
    return rows, whole, refused, handled


def by_anchor(G, raw):
    """Second method for short notes: place the note by the body words before its mark, then take the
    JSON note or cross reference of that verse (or annotation) that fits the gap pattern. Only one may fit."""
    notes = notes_of(G, raw)
    rows, refused, cache = [], [], {}
    fs = lambda w: norm(w).replace('f', 's').replace('w', 'uu')
    for n in notes:
        if n['book'] not in cache:
            st = L.load_store(DATA, n['book'])
            cache[n['book']] = [(loc, plain(c[k])) for loc, c, k in L.iter_locs(st)
                                if isinstance(c, dict) and isinstance(c.get(k), str) and not modern(n['book'], loc)]
            nb = next_book(n['book'])
            if nb:
                cache[n['book']] += [(f'{nb} {loc}', p) for loc, p, _ in json_texts(nb) if loc.startswith('arg')]
        texts = cache[n['book']]
        B = [fs(w) for w in n['before'] if fs(w)]
        if len(B) < 3:
            refused.append((n, 'too few body words before the note')); continue
        homes = []
        for loc, s in texts:
            if '/' in loc or ':title' in loc or '#' in loc:
                continue
            jt = [t for t in (fs(t) for t in s.split()) if t]
            k = len(B)
            if any(jt[i:i + k] == B for i in range(len(jt) - k + 1)):
                homes.append(loc)
        if len(set(homes)) != 1:
            refused.append((n, f'body words {" ".join(B)!r} found in {len(set(homes))} places')); continue
        home = homes[0]
        old = n['text'].replace('-|', '').replace('|', '')
        fit = sorted({s for loc, s in texts if loc.startswith(home + '/') and fits(old, s)})
        if len(fit) != 1:
            refused.append((n, f'{home}: {len(fit)} notes fit {old!r}' + (f' {fit[:3]}' if fit else ''))); continue
        rows.append((n['book'], n['pb'], old, fit[0], f'anchor: JSON {home}/…'))
    return rows, refused
