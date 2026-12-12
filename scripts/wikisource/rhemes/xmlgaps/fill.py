"""Fill each XML gap from the JSON word that fits it; vote the fill against Transkribus, Vision and Kraken OCR.

vote(rows) sets, on each gap row from gaps.extract: cand (list of distinct fills at the top score), score,
letters (per gap element), src, votes {tk, vision, tess, kraken: True/False/'case'/None per candidate}, verdict.
Kraken (volume.json kraken_alto, krakenocr.py) votes like Transkribus and Vision, but its boxes are on another
image than the cut pages, so they never place a crop.
Only verdict 'fill' is safe to apply without a scan. rows_for(rows) turns those into wordfix rows.
Each row gains: cand (list of distinct fills at the top score), score, fill (chosen window text),
letters (per gap element), src, ocr {tk, vision, tess: True/False/None}, verdict.
"""
import csv
import difflib
import glob
import json
import os
import re
import unicodedata

from .. import krakenocr
from .paths import BOOKS_JSON, DATA, OCR, PAGE_OFFSET, PAGEMAPS, TK, VOLUME

with open(BOOKS_JSON, encoding='utf-8') as _f:
    BOOKS = json.load(_f)
MK = '●⁂'
VOTERS = ('tk', 'vision', 'kraken')  # an OCR that alone confirms a JSON fill ('tess' only reports)


def strip_tags(s):
    s = re.sub(r'<(mn|cr)>.*?</\1>', ' ', s)
    return re.sub(r'<[^>]+>', '', s)


def strings(book):
    out = []

    def rec(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ('lemmas', 'xrefs', 'kind', 'label', 'marker', 'source', 'spelling', 'default'):
                    continue
                rec(v, path + '.' + k)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                rec(v, f'{path}[{i}]')
        elif isinstance(o, str):
            t = unicodedata.normalize('NFC', strip_tags(o))
            if t.strip():
                out.append((path, t.split()))
    rec(json.load(open(f'{DATA}/{book}.json')), book)
    for f in sorted(glob.glob(f'{DATA}/{book}/annotations/*.json')):
        rec(json.load(open(f)), book + '/ann/' + os.path.basename(f))
    return out


def norm(s, ocr=False):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('vv', 'w').replace('u', 'v').replace('j', 'i')
    if ocr:
        s = s.replace('f', 's')
    return re.sub(r'[^a-z0-9●⁂]', '', s)


def tok_re(tok):
    """regex over a raw JSON window for an XML gap token; one group per marker char (⁂ runs = one group)."""
    parts, i = [], 0
    while i < len(tok):
        c = tok[i]
        if c == '●':
            parts.append(r'(\S̄?)')
        elif c == '⁂':
            while i + 1 < len(tok) and tok[i + 1] == '⁂':
                i += 1
            parts.append(r'(.+?)')
        else:
            parts.append(re.escape(c))
        i += 1
    return re.compile(''.join(parts))


def ctx_match(x, y):
    """x: XML context token (may hold markers), y: JSON token."""
    nx, ny = norm(x), norm(y)
    if not nx:
        return not ny
    if '●' in nx or '⁂' in nx:
        pat = re.escape(nx).replace('●', '.').replace('⁂', '.*')
        return re.fullmatch(pat, ny) is not None
    return nx == ny


def strip_p(s):
    return ''.join(c for c in s if c in MK or c == ' ' or unicodedata.category(c)[0] in 'LNM')


def find_v(tok, L, R, corpus, stripped, vt='own'):
    rx = tok_re(tok)
    span = '⁂' in tok
    best = []
    for src, T in corpus:
        for i in range(len(T)):
            for w in (range(1, 5) if span else (1,)):
                if i + w > len(T):
                    break
                win = ' '.join(T[i:i + w])
                m = rx.fullmatch(strip_p(win) if stripped else win)
                if not m:
                    continue
                kl = 0
                for a in range(1, min(4, len(L)) + 1):
                    if i - a >= 0 and ctx_match(L[-a], T[i - a]):
                        kl += 1
                    else:
                        break
                kr = 0
                for a in range(min(4, len(R))):
                    if i + w + a < len(T) and ctx_match(R[a], T[i + w + a]):
                        kr += 1
                    else:
                        break
                real = kl + kr
                if not L and i == 0:
                    kl += 1
                if not R and i + w == len(T):
                    kr += 1
                if span and not (real >= 1 and kl >= 1 and kr >= 1):
                    continue
                best.append((kl + kr, win, m.groups(), src, T[i - 1] if i else '', T[i + w] if i + w < len(T) else '', m.string, [m.span(k + 1) for k in range(len(m.groups()))], vt))
    return best


def find(g, corpus):
    tok, L, R = g['tok'], g['L'], g['R']
    tiers = [[(tok, L, R, False, 'own')],
             [(strip_p(tok), L, R, True, 'own')]
             + ([(strip_p(L[-1] + tok), L[:-1], R, True, 'L')] if L else [])
             + ([(strip_p(tok + R[0]), L, R[1:], True, 'R')] if R else [])]
    found = []
    for ti, tier in enumerate(tiers):
        best = []
        for t, l, r, st, vt in tier:
            if t:
                best += find_v(t, l, r, corpus, st, vt)
        if best:
            top = max(b[0] for b in best)
            found.append((top, [b for b in best if b[0] == top], ti))
            if top >= 2:
                return found[-1]
    return max(found, key=lambda f: f[0]) if found else None


def ocr_rows(path):
    rows = []
    if not os.path.exists(path):
        return rows
    for r in csv.reader(open(path, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if len(r) > 11 and r[0] == '5' and r[11].strip():
            rows.append(r)
    return rows


def ocr_stream(rows):
    out = []
    i = 0
    while i < len(rows):
        w = rows[i][11]
        line = tuple(rows[i][2:5])
        if re.search(r'[-¬=⸗]$', w) and i + 1 < len(rows) and tuple(rows[i + 1][2:5]) != line:
            out.append((norm(w[:-1] + rows[i + 1][11], True), rows[i], rows[i + 1]))
            i += 2
            continue
        out.append((norm(w, True), rows[i], None))
        i += 1
    return [o for o in out if o[0]]


_PM = {}


def fileno(book, pdf):
    if book not in _PM:
        f = f'{PAGEMAPS}/pagemap-{book}.json'
        _PM[book] = {int(k): v for k, v in json.load(open(f)).items()} if os.path.exists(f) else {}
    return _PM[book].get(pdf) or (pdf - BOOKS[book]['first'] + 1)


def files(book, pb, eng):
    b = BOOKS.get(book, {})
    wiki = VOLUME.wiki_for(pb, b.get('first'), b.get('last')) or pb + PAGE_OFFSET
    out = []
    if eng == 'kraken':  # one ALTO per wiki page, no per-book numbering
        for k in (0, -1, 1, -2, 2):
            p = krakenocr.tsv_for(wiki + k, VOLUME)
            if p is not None:
                out.append(str(p))
        return out
    n = fileno(book, wiki)
    for k in (0, -1, 1, -2, 2):
        m = n + k
        if eng == 'tk':
            for p in (f'{TK}/{book}/{book}-{m:03d}.tsv', f'{TK}/{book}/{book}-{m}.tsv'):
                if os.path.exists(p) and p not in out:
                    out.append(p)
        else:
            p = f'{OCR}/{book}/{book}-{m:03d}.{eng}.tsv'
            if os.path.exists(p):
                out.append(p)
    return out


_CACHE = {}


def stream_of(p):
    if p not in _CACHE:
        _CACHE[p] = ocr_stream(ocr_rows(p))
    return _CACHE[p]


def nchars(s, gapspans=()):
    out = []
    for i, ch in enumerate(s):
        g = any(a <= i < b for a, b in gapspans)
        c = unicodedata.normalize('NFD', ch.lower())
        c = ''.join(x for x in c if not unicodedata.combining(x))
        c = c.replace('ſ', 's').replace('f', 's').replace('u', 'v').replace('j', 'i').replace('w', 'vv')
        c = c.replace('æ', 'ae').replace('œ', 'oe')
        c = re.sub(r'[^a-z0-9]', '', c)
        out += [(x, g) for x in c]
    return out


def ucase(s):
    out = []
    for ch in s:
        n = len(nchars(ch))
        out += [ch.isupper()] * n
    return out


def onorm(s):
    return ''.join(c for c, _ in nchars(s))


def ocr_agrees(book, pb, cand, eng):
    """OCR reads the fill with the gap letters the same, and a JSON neighbour close by."""
    win, letters, src, lw, rw, matched, spans = cand[:7]
    F = nchars(matched, spans)
    fs = ''.join(c for c, _ in F)
    gpos = [i for i, (c, g) in enumerate(F) if g]
    if not fs or not gpos:
        return False, None, None
    nl, nr = onorm(lw), onorm(rw)
    nw = len(win.split())
    short = len(fs) <= 3
    for p in files(book, pb, eng)[:3]:
        S = stream_of(p)
        ws = [onorm(r[11]) if r2 is None else onorm(r[11][:-1] + r2[11]) for _, r, r2 in S]
        for i in range(len(ws)):
            for k in ((nw, nw + 1) if not short else (nw,)):
                if i + k > len(ws):
                    continue
                o = ''.join(ws[i:i + k])
                exact = (o == fs)
                if not exact:
                    if short or k != nw or len(o) != len(fs) or len(fs) < 5:
                        continue
                    diff = [x for x in range(len(fs)) if fs[x] != o[x]]
                    if len(diff) != 1 or diff[0] in gpos:
                        continue
                rad = 3 if (exact and not short) else 1
                near = ws[max(0, i - rad):i] + ws[i + k:i + k + rad]
                def close(t):
                    if not t:
                        return False
                    return any(t == x or (exact and len(t) > 3 and difflib.SequenceMatcher(None, t, x).ratio() >= 0.75) for x in near)
                if close(nl) or close(nr) or (not nl and not nr and len(fs) >= 5):
                    rows = [S[j][1] for j in range(i, i + k)] + [S[j][2] for j in range(i, i + k) if S[j][2]]
                    rawo = ''.join(r[11] if r2 is None else r[11][:-1] + r2[11] for _, r, r2 in S[i:i + k])
                    uo, uf = ucase(rawo), ucase(matched)
                    if exact and len(uo) == len(uf) and any(uo[x] != uf[x] for x in gpos if fs[x].isalpha()):
                        return 'case', p, rows
                    return True, p, rows
    return False, None, None


def nown(tok):
    return len(re.findall(r'●|⁂+', tok))


def own_groups(tok, groups, vt):
    n = nown(tok)
    return list(groups[-n:]) if vt == 'L' else list(groups[:n])


def own_spans(tok, spans, vt):
    n = nown(tok)
    return list(spans[-n:]) if vt == 'L' else list(spans[:n])


def vote(gaps):
    """Set cand/votes/verdict on each gap row (in place) and return the rows."""
    corp = {}
    for g in gaps:
        b = g['book']
        if b not in corp:
            corp[b] = strings(b)
        r = find(g, corp[b])
        g['score'] = 0
        g['cand'] = []
        if r:
            top, tops, g['tier'] = r
            g['score'] = top
            seen = {}
            for t in tops:
                seen.setdefault(t[1], t)
            g['cand'] = [[w, own_groups(g['tok'], t[2], t[8]), t[3], t[4], t[5], t[6], own_spans(g['tok'], t[7], t[8]), t[8]] for w, t in seen.items()][:6]
        g['ocr'] = {}
        votes = []
        for ci, c in enumerate(g['cand']):
            o = {}
            for eng in ('tk', 'vision', 'tess', 'kraken'):
                ok, p, rows = ocr_agrees(b, g['pb'], c, eng)
                o[eng] = ok
                if ok and eng in ('tk', 'vision') and ci not in g.setdefault('boxes', {}):
                    g['boxes'][ci] = [p, [[int(x) for x in r[6:10]] for r in rows]]
            votes.append(o)
        g['votes'] = votes
        agree = [ci for ci, o in enumerate(votes) if any(o[e] is True for e in VOTERS)]
        if any(o[e] == 'case' for o in votes for e in VOTERS):
            agree = []
            g['casediff'] = True
        g['ocr'] = votes[0] if votes else {}
        if len(agree) == 1 and g['score'] >= 1 and (len(g['cand']) == 1 or (g['score'] >= 2 and '⁂' not in g['tok'])):
            g['pick'] = agree[0]
            c = g['cand'][agree[0]]
            if c[7] != 'own':
                g['verdict'] = 'scan-merge'
            elif g['book'] in ('genesis', 'exodus') and ('.articles[' in c[2] or '.intros[' in c[2]):
                g['verdict'] = 'scan-modern'
            else:
                g['verdict'] = 'fill'
        elif g.get('casediff'):
            g['verdict'] = 'scan-case'
        elif not g['cand']:
            g['verdict'] = 'scan-none'
        elif len(g['cand']) > 1:
            g['verdict'] = 'scan-ambig'
        elif g['score'] >= 2:
            g['verdict'] = 'scan-json'
        else:
            g['verdict'] = 'scan-weak'
    return gaps


def filled(tok, letters):
    """tok with each ● and each ⁂ run replaced by its group's letters, NFC."""
    out, gi, i = [], 0, 0
    while i < len(tok):
        c = tok[i]
        if c == '●':
            out.append(letters[gi]); gi += 1
        elif c == '⁂':
            while i + 1 < len(tok) and tok[i + 1] == '⁂':
                i += 1
            out.append(letters[gi]); gi += 1
        else:
            out.append(c)
        i += 1
    return unicodedata.normalize('NFC', ''.join(out))


def widen(g, old, new):
    """Add the gap-free neighbour tokens on each side so `old` is unique on its page."""
    lft = g['L'][-1] if g['L'] and not any(m in g['L'][-1] for m in MK) else ''
    rgt = g['R'][0] if g['R'] and not any(m in g['R'][0] for m in MK) else ''
    j = lambda *xs: ' '.join(x for x in xs if x)
    return j(lft, old, rgt), j(lft, new, rgt)


def rows_for(gaps, verdicts=('fill',)):
    """wordfix rows for the voted rows with one of `verdicts`."""
    out = []
    for g in gaps:
        if g.get('verdict') not in verdicts or 'pick' not in g:
            continue
        c = g['cand'][g['pick']]
        o, n = widen(g, g['tok'], filled(g['tok'], c[1]))
        eng = '+'.join(k for k in VOTERS if g['votes'][g['pick']].get(k) is True)
        out.append((g['book'], g['pb'], o, n, f'vote: JSON {c[2]} + {eng}'))
    return out
