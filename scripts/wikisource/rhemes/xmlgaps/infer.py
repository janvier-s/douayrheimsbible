"""Stage c: single-reading inference, for gap words no OCR confirmed.

A row is inferred only when all of these hold:
- the gap token has only letter gaps (●, no ⁂), at most 2 of them and at least 3 legible characters (letters,
  or letters and the full stop of an abbreviation), and is not foreign;
- the JSON has exactly one reading for it (every fill.vote candidate fills it the same way);
- that reading is the only word in the whole odr-original corpus that fits the pattern (case aside), and the
  corpus has it at least MIN_COUNT times;
- the letters it supplies are letters: a citation number is never inferred.
Standard citation abbreviations (c●ap., Pſ●l.) and plain words both pass this way; numbers never do.
"""
import glob
import json
import os
import re
import unicodedata
from collections import Counter

from . import fill as F
from .paths import DATA

EDGE = '()[],;:▪?!"\'·'
MIN_COUNT = 2
_LEX = {}


def core(t):
    return unicodedata.normalize('NFC', t).strip(EDGE)


def lexicon(data=DATA):
    """Counter of word forms (outer punctuation stripped, NFC) over every odr-original text."""
    if data not in _LEX:
        c = Counter()
        def rec(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k not in ('lemmas', 'xrefs', 'kind', 'label', 'marker', 'source', 'spelling', 'default'):
                        rec(v)
            elif isinstance(o, list):
                for v in o:
                    rec(v)
            elif isinstance(o, str):
                c.update(w for w in (core(x) for x in F.strip_tags(o).split()) if w)
        for f in sorted(glob.glob(os.path.join(data, '*.json')) + glob.glob(os.path.join(data, '*', 'annotations', '*.json'))):
            with open(f, encoding='utf-8') as fh:
                rec(json.load(fh))
        _LEX[data] = c
    return _LEX[data]


def pattern(tok):
    return re.compile(''.join(r'[^\W\d_]' if ch == '●' else re.escape(ch) for ch in core(tok)), re.I)


def infer(g, lex):
    """(reading, why) for a voted gap row, or (None, why not)."""
    tok = g['tok']
    c = core(tok)
    n_gap = c.count('●')
    known = [ch for ch in c if ch != '●' and (ch.isalpha() or ch == '.')]
    if '⁂' in tok or g.get('foreign'):
        return None, 'word or span gap'
    if not n_gap or n_gap > 2 or len(known) < 3:
        return None, f'{n_gap} gap letters, {len(known)} legible'
    reads = {F.filled(tok, cand[1]) for cand in g.get('cand') or [] if cand[7] == 'own'}
    if len(reads) != 1:
        return None, f'{len(reads)} JSON readings'
    reading = reads.pop()
    m = re.fullmatch(''.join('(.)' if ch == '●' else re.escape(ch) for ch in tok), reading)
    if not m or not all(x.isalpha() for x in m.groups()):
        return None, 'the JSON reading supplies a non-letter'
    rx = pattern(tok)
    forms = {w.lower() for w in lex if rx.fullmatch(w)}
    if forms != {core(reading).lower()}:
        return None, f'{len(forms)} corpus words fit: {sorted(forms)[:4]}'
    k = lex[core(reading)]
    if k < MIN_COUNT:
        return None, f'{core(reading)!r} is in the corpus only {k}x'
    return reading, f'only reading of {c!r} in odr-original ({k}x)'


def rows_for(gaps, lex=None):
    """(wordfix rows, refused) for the voted rows that are not already 'fill'."""
    lex = lex or lexicon()
    rows, refused = [], []
    for g in gaps:
        if g.get('verdict') == 'fill':
            continue
        reading, why = infer(g, lex)
        if reading is None:
            refused.append((g, why)); continue
        o, n = F.widen(g, g['tok'], reading)
        src = next(c[2] for c in g['cand'] if c[7] == 'own')
        rows.append((g['book'], g['pb'], o, n, f'infer: {why}; JSON {src} agrees'))
    return rows, refused
