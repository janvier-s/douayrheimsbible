"""Which verse glosses the 1610 print runs as commentary in the text column (the Psalms).

    python3 -I scripts/wikisource/rhemes/commentary.py psalms 15 266

A gloss starts in the outer margin beside its verse; a long one carries on across the page below the
verse. Each page of the Kraken read is split at the edges of the verse column, and each note is matched
against the words inside the column and the words outside it. Where any gloss of a verse runs in the
column, all the verse's lettered glosses make one paragraph under it (generate.commentary_paragraph).
Writes wikisource/1610-douai-ot-vol2/commentary.json: {book: {"ch:verse": [note labels]}}.
"""
import collections
import json
import re
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
ALTO = Path.home() / 'facsimiles/kraken-spike/ot2/alto'
OUT = REPO / 'wikisource/1610-douai-ot-vol2/commentary.json'
N = 6          # letters per gram
BIN = 25       # letters per vote bin
MIN_LEN = 14   # a shorter note matches too many places to be classed
RUNS_UNDER = 0.5


def norm(text):
    t = unicodedata.normalize('NFD', re.sub(r'<[^>]+>', '', text).lower().replace('ſ', 's').replace('&', 'and'))
    return re.sub(r'[^a-z]', '', t.replace('vv', 'w').replace('v', 'u').replace('j', 'i').replace('f', 's'))


def page_lines(wiki):
    """(vpos, hpos, width, [(word hpos, word)]) for each line of the page."""
    out = []
    for line in ET.parse(ALTO / f'ot2-{wiki}.xml').getroot().iter():
        if line.tag.endswith('TextLine'):
            words = [(int(float(w.get('HPOS'))), w.get('CONTENT')) for w in line
                     if w.tag.endswith('String') and w.get('HPOS')]
            out.append((int(float(line.get('VPOS'))), int(float(line.get('HPOS'))),
                        int(float(line.get('WIDTH'))), words))
    return out


def column(lines, wiki):
    """(left, right) of the verse column, from the page's full verse lines."""
    full = [x for x in lines if 1180 < x[2] < 1380 and x[1] > 150]
    if len(full) < 3:
        return (330, 1600) if wiki % 2 == 0 else (210, 1480)
    left = statistics.median(x[1] for x in full)
    return left, left + statistics.median(x[2] for x in full)


class Stream:
    def __init__(self):
        self.text, self.pages, self.grams = '', [], collections.defaultdict(list)

    def add(self, text, wiki):
        self.text += text
        self.pages += [wiki] * len(text)

    def index(self):
        for i in range(len(self.text) - N + 1):
            self.grams[self.text[i:i + N]].append(i)

    def find(self, g, lo, hi):
        """(share of g's grams found together, their page) between pages lo and hi."""
        votes, m = collections.Counter(), len(g) - N + 1
        for j in range(m):
            for i in self.grams.get(g[j:j + N], ()):
                if lo <= self.pages[i] <= hi:
                    votes[(i - j) // BIN] += 1
        if not votes:
            return 0, None
        b = max(votes, key=lambda k: votes[k] + votes.get(k + 1, 0))
        at = max(0, min(len(self.pages) - 1, b * BIN + BIN // 2))
        return min(1, (votes[b] + votes.get(b + 1, 0)) / m), self.pages[at]


def streams(first, last):
    inside, outside = Stream(), Stream()
    for wiki in range(first, last + 1):
        lines = page_lines(wiki)
        left, right = column(lines, wiki)
        for vpos, _, _, words in sorted(lines):
            if vpos < 130:  # running head
                continue
            inside.add(norm(''.join(w for x, w in words if left - 25 <= x < right)), wiki)
            outside.add(norm(''.join(w for x, w in words if not left - 25 <= x < right)), wiki)
    inside.index()
    outside.index()
    return inside, outside


def classify(book, first, last):
    """{"ch:verse": [labels]} of the verses whose glosses run under them."""
    inside, outside = streams(first, last)
    out, page = {}, first
    for chap in book['chapters']:
        for v in chap['verses']:
            runs, extra = False, []
            for n in v.get('notes', []):
                g = norm(n['text'])
                if len(g) < MIN_LEN:
                    continue
                for ahead in (4, 12):
                    a, b = inside.find(g, page - 1, page + ahead), outside.find(g, page - 1, page + ahead)
                    if max(a[0], b[0]) >= 0.25:
                        break
                score, at = a if a[0] > b[0] else b
                if score >= 0.45:
                    page = at
                if a[0] >= RUNS_UNDER and a[0] > b[0]:
                    if n['label'].isalpha():
                        runs = True
                    elif len(g) >= 70 and a[0] >= 0.6:  # a numbered note as long as a commentary
                        extra.append(n['label'])
            labels = [n['label'] for n in v.get('notes', []) if runs and n['label'].isalpha()] + extra
            if labels:
                out[f'{chap["chapter"]}:{v["verse"]}'] = labels
    return out


def main(name, first, last):
    book = json.loads((REPO / f'static/data/odr-original/{name}.json').read_text())
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    data[name] = classify(book, int(first), int(last))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent='\t') + '\n')
    print(f'{name}: {len(data[name])} verses with commentary -> {OUT}')


if __name__ == '__main__':
    main(*sys.argv[1:4])
