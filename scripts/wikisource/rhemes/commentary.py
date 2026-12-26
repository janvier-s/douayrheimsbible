"""Which verse glosses the 1610 print runs as commentary in the text column (the Psalms).

    python3 -I scripts/wikisource/rhemes/commentary.py psalms 15 266

A gloss starts in the outer margin beside its verse; a long one carries on across the page below the
verse. Each page of the Kraken read is split at the edges of the verse column, and each note is matched
against the words inside the column and the words outside it. Where any gloss of a verse runs in the
column, all the verse's lettered glosses are set in the column (generate.commentary_paragraph), where
the print has them: under their own verse, or after later verses of the psalm, when the page set those
first. A gloss of a title that opens the psalm's first verse may stand between the two ("t" + verse).
Writes wikisource/1610-douai-ot-vol2/commentary.json: {book: {"ch:verse": {label: anchor}}}.
"""
import collections
import json
import re
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

from . import paths

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / 'scripts/wikisource'))
from rhemes import psalter  # noqa: E402
ALTO = paths.FACSIMILES / 'kraken-spike/ot2/alto'
OUT = REPO / 'wikisource/1610-douai-ot-vol2/commentary.json'
N = 6          # letters per gram
BIN = 25       # letters per vote bin
MIN_LEN = 14   # a shorter note matches too many places to be classed
PLACE_LEN = 30  # and a shorter one than this too many places to say where it stands
RUNS_UNDER = 0.5


def in_column(column, margin):
    """Whether shares found in the column and outside it say the note runs in the column. A page
    break or a bad reading lowers the share, so a lower one counts when the margin has next to none."""
    return column > margin and (column >= RUNS_UNDER or (column >= 0.38 and column >= 3 * margin))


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
        """(share of g's grams found together, their page, where they start) between pages lo and hi."""
        votes, m = collections.Counter(), len(g) - N + 1
        for j in range(m):
            for i in self.grams.get(g[j:j + N], ()):
                if lo <= self.pages[i] <= hi:
                    votes[(i - j) // BIN] += 1
        if not votes:
            return 0, None, None
        b = max(votes, key=lambda k: votes[k] + votes.get(k + 1, 0))
        at = max(0, min(len(self.pages) - 1, b * BIN + BIN // 2))
        return min(1, (votes[b] + votes.get(b + 1, 0)) / m), self.pages[at], max(0, b * BIN)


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


def line_starts(chap, inside, page):
    """[(position in the column, anchor)] of the psalm's verses, in order; the title and the first
    line of a verse that holds both are two entries. Returns the page reached too."""
    first = psalter.first_line(chap['chapter'], chap['verses'])
    found = []
    for v in chap['verses']:
        text = re.sub(r'<(na|cr)>.*?</\1>', '', v['text'])
        parts = [(v['verse'], text)]
        if first and first[0] == v['verse']:
            title, line = psalter.split_title(text, first[1])
            if title:
                parts = [(f't{v["verse"]}', title), (v['verse'], line)]
        for anchor, part in parts:
            g = norm(part)[:80]
            if len(g) < MIN_LEN:
                continue
            score, _, pos = inside.find(g, page - 1, page + max(3, len(chap['verses']) // 6))
            if score >= 0.35:
                found.append((pos, anchor))
    out = in_order(found)
    return out, inside.pages[out[-1][0]] if out else page


def in_order(found):
    """The longest run of (position, anchor) whose positions rise, so that one false match does not
    cost the lines around it."""
    runs = []
    for x in found:
        runs.append(max((r for r in runs if r[-1][0] <= x[0] + BIN), key=len, default=[]) + [x])
    return max(runs, key=len, default=[])


def rank(anchor):
    """Order of anchors in a psalm: before verse 1 ("b1"), its title ("t1"), then the verse."""
    if isinstance(anchor, str):
        return (int(anchor[1:]), -1 if anchor[0] == 'b' else 0)
    return (anchor, 1)


def anchor_of(pos, own, starts, opening, title):
    """The line a gloss found at `pos` follows: the last one that starts before it, never before the
    gloss's own verse (or its title); "b" + the first verse when it stands before the psalm's `opening` line."""
    # only where the opening line was found: else the gloss may stand under it
    if starts and starts[0][1] == opening and pos < starts[0][0] - BIN:
        head = starts[0][1]
        return f'b{int(head[1:]) if isinstance(head, str) else head}'
    before = [a for p, a in starts if p <= pos]
    best = max(before, key=rank, default=own)
    low = f't{own}' if title else own
    return best if rank(best) >= rank(low) else own


def classify(book, first, last):
    """{"ch:verse": {label: anchor}} of the glosses set in the column."""
    inside, outside = streams(first, last)
    out, page = {}, first
    found = []
    for chap in book['chapters']:  # the psalms' lines first: they bound each psalm's pages
        starts, page = line_starts(chap, inside, page)
        found.append((chap, starts))
    page = first
    for i, (chap, starts) in enumerate(found):
        own_pages = [inside.pages[p] for p, _ in starts] or [page]
        following = next((inside.pages[st[0][0]] for _, st in found[i + 1:] if st), last)
        lo, hi = min(own_pages), max(max(own_pages), following) + 1
        line = psalter.first_line(chap['chapter'], chap['verses'])
        opening = chap['verses'][0]['verse']
        if line and line[0] == opening:
            text = re.sub(r'<(na|cr)>.*?</\1>', '', chap['verses'][0]['text'])
            if psalter.split_title(text, line[1])[0]:
                opening = f't{opening}'
        for v in chap['verses']:
            runs, extra, at_pos = False, [], {}
            title = set()
            if line and line[0] == v['verse']:
                title = psalter.title_labels(v['text'], line[1])
            for n in v.get('notes', []):
                g = norm(n['text'])
                if len(g) < MIN_LEN:
                    continue
                a, b = inside.find(g, lo, hi), outside.find(g, lo, hi)
                if in_column(a[0], b[0]):
                    if len(g) >= PLACE_LEN:
                        at_pos[n['label']] = a[2]
                    if n['label'].isalpha():
                        runs = True
                    elif len(g) >= 70:  # a numbered note as long as a commentary
                        extra.append(n['label'])
            labels = [n['label'] for n in v.get('notes', []) if runs and n['label'].isalpha()] + extra
            if not labels:
                continue
            # a short gloss goes with the one before it
            anchors, held = {}, None
            for label in labels:
                if label in at_pos:
                    held = anchor_of(at_pos[label], v['verse'], starts, opening, label in title)
                elif held is None:
                    held = f't{v["verse"]}' if label in title else v['verse']
                anchors[label] = held
            out[f'{chap["chapter"]}:{v["verse"]}'] = anchors
    return out


def main(name, first, last):
    book = json.loads((REPO / f'static/data/odr-original/{name}.json').read_text())
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    data[name] = classify(book, int(first), int(last))
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent='\t') + '\n')
    print(f'{name}: {len(data[name])} verses with commentary -> {OUT}')


if __name__ == '__main__':
    main(*sys.argv[1:4])
