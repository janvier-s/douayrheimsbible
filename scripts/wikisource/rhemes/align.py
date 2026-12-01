"""OCR-to-stream page alignment, paragraph snapping, bar placement, and page-start overrides.

Extracted from generate.py so stream rendering and OCR alignment can be read and tested separately.
"""
import difflib
import json
import os
import re
import unicodedata

from . import text
from .overrides import BARS, MANUAL_PARAS, NO_PARAS, PAGE_STARTS

SENT = text.SENT
norm = text.wiki_word_key

MARKDIFF = []
MACRON = []


def align(pages, S, run=None):
    """Returns the stream index where each page starts, plus paragraph starts."""
    if run is not None:
        markdiff, macron = run.markdiff, run.macron
    else:
        MARKDIFF.clear()
        MACRON.clear()
        markdiff, macron = MARKDIFF, MACRON
    idx = [i for i, t in enumerate(S) if t['norm']]
    words = [S[i]['norm'] for i in idx]
    starts, paras, quality = [], set(), []
    cur = 0
    prev_tail = None
    prev_catch = ''
    for p in pages:
        W, Windent, Wmark, Wraw, Wline, Wbox = [], [], [], [], [], []
        for li, line in enumerate(p['body']):
            first, pending = True, ''
            for w, box in zip(line['words'], line['boxes']):
                n = norm(w)
                lead = re.match(r'^[^A-Za-zſ]*', w).group(0)
                if len(n) < 2:
                    pending += w
                    continue
                # A mark glued to the end of the previous word ("And*") belongs to this one.
                if W and re.search(r'[*"“”]$', Wraw[-1]) and not pending:
                    pending = re.search(r'[*"“”]+$', Wraw[-1]).group(0)
                marks = pending + lead
                flag = ('*' if '*' in marks else '') + ('‖' if re.search(r'["“”\'‘’]', marks) else '')
                W.append(n); Windent.append(line.get('indent') and first); Wmark.append(flag); Wraw.append(w)
                Wbox.append((p['src'], box))
                Wline.append(li)
                first, pending = False, ''
        hi = min(len(words), cur + len(W) * 2 + 150)
        lo = max(0, cur - 40)
        sm = difflib.SequenceMatcher(None, W, words[lo:hi], autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size >= 3]
        # A short match far ahead of the last one is a stray phrase (often from a
        # page's chapter summary, which is not in the stream); it would drag the
        # cursor and every later page with it.
        kept = []
        for b in blocks:
            if kept and b.size < 5:
                k = kept[-1]
                if b.b - (k.b + k.size) > 3 * (b.a - (k.a + k.size)) + 60:
                    continue
            kept.append(b)
        blocks = kept
        if not blocks:
            starts.append(cur); quality.append(0.0); continue
        b0 = blocks[0]
        # Walk back from the first solid match over OCR words that still
        # resemble the stream (garbled but real), to find the page's first word.
        a, bb = b0.a, lo + b0.b
        while a > 0 and bb > (starts[-1] if starts else 0) and \
                difflib.SequenceMatcher(None, W[a - 1], words[bb - 1]).ratio() >= 0.6:
            a -= 1; bb -= 1
        # The previous page ends where its last solid match ends plus the OCR
        # words left after it; together with the walk-back that brackets the
        # start. Pick the position whose text best matches this page's first
        # OCR line (often badly read, but rarely unrecognisable as a whole).
        if starts and prev_tail is not None:
            # Compare letters only: the OCR glues words ("tAndvvhen") and drops
            # short ones, so word-by-word comparison misjudges the first line.
            first_raw = next((l['words'] for l in p['body'] if l['words']), [])
            fl = norm(''.join(first_raw))[:60]
            fl = re.sub(r'^[t]+(?=[a-z])', '', fl) if fl[:1] == 't' and not fl.startswith('th') else fl
            lo_c, hi_c = min(prev_tail, bb) - 6, max(prev_tail, bb) + 3
            best, best_r = bb, -1
            for pos in range(max(starts[-1] + 1, lo_c), min(len(words), hi_c + 1)):
                cand = ''.join(words[pos:pos + 25])[:len(fl)]
                r = difflib.SequenceMatcher(None, fl, cand, autojunk=False).ratio()
                # The previous page's catchword is this page's first word.
                if prev_catch and len(prev_catch) >= 2:
                    wd = words[pos]
                    if difflib.SequenceMatcher(None, prev_catch, wd).ratio() >= 0.75 or \
                            (len(prev_catch) >= 3 and (wd.endswith(prev_catch) or wd.startswith(prev_catch))):
                        r += 0.15
                if r > best_r + 0.02 or (abs(r - best_r) <= 0.02 and abs(pos - bb) < abs(best - bb)):
                    best, best_r = pos, r
            if best_r >= 0.5:
                bb = best
        starts.append(bb)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'replace' and i2 - i1 == j2 - j1:
                for k in range(i2 - i1):
                    o, u = Wraw[i1 + k], words[lo + j1 + k]
                    on = norm(o.replace('6', 'o'))
                    for q in range(1, len(u)):
                        if u[q] in 'nm' and u[q - 1] in 'aeiov' and u[:q] + u[q + 1:] == on:
                            macron.append((len(starts) - 1, o, S[idx[lo + j1 + k]]['text'][-30:]))
        matched = sum(b.size for b in blocks)
        quality.append(matched / max(1, len(W)))
        seen_lines = set()
        # The OCR line and box of every matched stream word on this page
        tok_at = {idx[lo + b.b + k]: (Wline[b.a + k], Wbox[b.a + k][1]) for b in blocks for k in range(b.size)}
        if os.environ.get('WS_DEBUG') == p['src']:
            for b in blocks:
                print('block', b.a, b.size, 'lines', sorted({Wline[b.a + k] for k in range(b.size)}), W[b.a:b.a + b.size][:6])
        for b in blocks:
            for k in range(b.size):
                ti = idx[lo + b.b + k]
                # The first word matched on an indented line opens the paragraph,
                # even when the OCR garbled the line's first word (often the †).
                ai = b.a + k
                li = Wline[ai]
                if li not in seen_lines:
                    seen_lines.add(li)
                    if p['body'][li].get('indent'):
                        # estimate the line's first word: back off over the OCR
                        # words before this match on the same line
                        lead = sum(1 for x in range(ai) if Wline[x] == li)
                        est = idx[max(0, lo + b.b + k - lead)]
                        sp = snap_para(S, est, ti, ok=lambda j, li=li, est=est: line_start(S, tok_at, j, est, li, p['body']))
                        if os.environ.get('WS_DEBUG'):
                            print('indent', p['src'], ' '.join(p['body'][li]['words'])[:40], '| est', S[est].get('ch'), S[est].get('verse'), S[est].get('w'), '| ti', S[ti].get('verse'), S[ti].get('w'), '->', sp if sp < 0 else (S[sp].get('verse'), S[sp].get('w')))
                        if sp >= 0:
                            paras.add(sp)
                t = S[ti]
                pre = re.sub(r'\{\{[^{}]*(\{\{[^{}]*\}\}[^{}]*)*\}\}', '', SENT.sub('', t['text']))
                pre = re.match(r'^[^A-Za-zſ]*', pre).group(0)
                ours = ('*' if ('*' in pre or '∷' in pre) else '') + ('‖' if '‖' in pre else '')
                t['ocr'] = Wmark[b.a + k]
                t['box'] = Wbox[b.a + k]
                if ours != Wmark[b.a + k]:
                    markdiff.append(dict(page=len(starts) - 1, box=Wbox[b.a + k], ch=t.get('ch'), verse=t.get('verse'), w=t.get('w'),
                                         ann=t.get('ann'), tags=re.findall(r'⟦([^⟧]*)⟧', t['text']),
                                         token=SENT.sub('', t['text'])[-40:], ocr=Wmark[b.a + k], ours=ours))
        # An indented line with no solid match (glued or garbled OCR words):
        # place it from the next matched block and accept only a nearby verse start.
        for li, line in enumerate(p['body']):
            if not line.get('indent') or li in seen_lines:
                continue
            first = next((x for x in range(len(W)) if Wline[x] == li), None)
            nxt = next((b for b in blocks if b.a > first), None) if first is not None else None
            if nxt is None:
                continue
            est_w = lo + nxt.b - (nxt.a - first)
            if not (0 <= est_w < len(idx)):
                continue
            est = idx[est_w]
            nxt_ch = S[idx[lo + nxt.b]].get('ch')
            if S[est]['kind'] != 'verse' or S[est].get('ch') != nxt_ch:
                continue  # centered chapter summary/heading line: never snap backward across a chapter boundary
            # Glued OCR words make the line look shorter than it is, so the
            # estimate runs late: look back further than forward.
            for d in (0, -1, -2, 1, -3, -4, 2, -5, -6, -7, -8):
                j = est + d
                if 0 <= j < len(S) and S[j]['kind'] == 'verse' and S[j].get('w') == 0 and S[j].get('ch') == nxt_ch:
                    paras.add(j)
                    seen_lines.add(li)
                    break
        if os.environ.get('WS_DEBUG'):
            for li, line in enumerate(p['body']):
                if line.get('indent') and li not in seen_lines:
                    ws_ = [W[x] for x in range(len(W)) if Wline[x] == li]
                    print('UNMATCHED indent', p['src'], li, ws_[:10])
        last = blocks[-1]
        cur = lo + last.b + last.size
        prev_tail = cur + (len(W) - (last.a + last.size))
        prev_catch = norm(p.get('catch') or '')
    # map word positions back to stream token indices
    starts = [idx[s] if s < len(idx) else len(S) for s in starts]
    if starts:
        starts[0] = 0  # the first page opens the book
    return starts, paras, quality


def line_start(S, tok_at, j, est, li, body):
    """Stream word j can open OCR line li (of the page's lines body), whose first word is
    estimated to be est. Not when the OCR matched j to another line, or to this one after a real
    word (Leviticus 20:15, "middes of you. † He that"), nor when the words from j up to est end the
    line above after a verse mark (Genesis 1:31: "… † And" / "God ſawe"). The OCR often drops a line's first words
    ("† And there came", Matthew 19:3), so a word it did not match counts for nothing."""
    line = body[li]
    if j in tok_at:
        lj, (x, _y, _w, _h) = tok_at[j]
        if lj != li or any(b[0] < x and len(re.sub(r'[^A-Za-zſ]', '', w)) >= 3
                           for w, b in zip(line['words'], line['boxes'])):
            return False
    if j < est and li:
        lead = [S[k]['norm'] for k in range(j, est) if S[k]['norm']]
        # after a verse mark (the † often read as ¢, + or t); a garbled word or a margin note's
        # words may follow on the OCR line
        ws = body[li - 1]['words']
        for k in range(max(0, len(ws) - len(lead) - 3), len(ws) - len(lead) + 1):
            if lead and [norm(w) for w in ws[k:k + len(lead)]] == lead and (
                    not re.match(r'[A-Za-zſ]', ws[k]) or (k and re.fullmatch(r'[^A-Za-zſ]*|[tT]', ws[k - 1]))):
                return False
    return True


def snap_para(S, est, ti, ok=lambda j: True):
    """A print paragraph opens at a † (verse start) or, rarely, at a sentence
    start inside a verse. Look around the estimated line start for the nearest
    verse start (within three words), else a sentence start (within one word of
    the first matched word); otherwise drop it. ok(j): word j can open the
    indented line."""
    def plain(t):
        return SENT.sub('', re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', '', t['text'])).strip()
    for d in (0, 1, -1, 2, -2, 3, -3):
        j = est + d
        if 0 <= j < len(S) and S[j]['kind'] == 'verse' and S[j].get('w') == 0 and abs(j - ti) <= 10 and ok(j):
            return j
    for j in (est, ti):
        if S[j]['kind'] != 'verse' and ok(j):
            return j
        if j and re.search(r'[.:?!⊣]["’]*$', plain(S[j - 1])) and ok(j):
            return j
    return -1


def move_bars(S, book_name=''):
    """The print's ‖ is not always at the catchword: follow the OCR when it sees
    the ‖ within two words of ours, in the same verse."""
    for i, t in enumerate(S):
        if t['kind'] != 'verse' or '‖' not in t['text'] or 'ocr' not in t or '‖' in t['ocr']:
            continue
        for d in (1, -1, 2, -2):
            j = i + d
            if 0 <= j < len(S) and S[j].get('verse') == t.get('verse') and S[j]['kind'] == 'verse' \
                    and '‖' in S[j].get('ocr', '') and '‖' not in S[j]['text']:
                t['text'] = t['text'].replace('‖ ', '', 1)
                m = re.match(r'^((?:⟦[^⟧]*⟧|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[*∷†] ?)*)', S[j]['text'])
                S[j]['text'] = S[j]['text'][:m.end()] + '‖ ' + S[j]['text'][m.end():]
                S[j]['ocr_bar_moved'] = True
                break
    # ‖ positions checked on the scan that neither the lemmas nor the OCR give
    for i, t in enumerate(S):
        if t['kind'] != 'verse':
            continue
        for frm, to in BARS.get((book_name, t['ch'], t['verse']), []):
            if t['w'] == frm:
                assert '‖ ' in t['text'], (t['ch'], t['verse'], t['text'])
                t['text'] = t['text'].replace('‖ ', '', 1)
            if t['w'] == to:
                m = re.match(r'^((?:⟦[^⟧]*⟧|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[*∷†] ?)*)', t['text'])
                t['text'] = t['text'][:m.end()] + '‖ ' + t['text'][m.end():]


def apply_page_starts(S, starts, book_name='', first=0):
    for n in range(1, len(starts)):
        want = PAGE_STARTS.get((book_name, first + n))
        if not want:
            continue
        lo, hi = max(0, starts[n] - 900), min(len(S), starts[n] + 900)
        if want.startswith('@'):  # the page opens with a heading block: '@annhead' or '@chap'
            heads = [i for i in range(lo, hi) if S[i]['kind'] == want[1:] and S[i - 1]['kind'] != want[1:]]
            if heads:
                starts[n] = min(heads, key=lambda i: abs(i - starts[n]))
                continue
            print(f'warning: page start override for {first + n} not found near the estimate')
            continue
        if want.startswith('~'):  # a token whose wikitext contains this text (a heading set as one token)
            hits = [i for i in range(lo, hi) if want[1:] in S[i]['text']]
            if hits:
                starts[n] = min(hits, key=lambda i: abs(i - starts[n]))
            else:
                print(f'warning: page start override for {first + n} not found near the estimate')
            continue
        want = want.split()
        cands = [i for i in range(lo, hi) if S[i]['norm'] == want[0]]
        for i in sorted(cands, key=lambda i: abs(i - starts[n])):
            got, j = [], i
            while len(got) < len(want) and j < len(S):
                if S[j]['norm']:
                    got.append(S[j]['norm'])
                j += 1
            if got == want:
                starts[n] = i
                break
        else:
            print(f'warning: page start override for {first + n} not found near the estimate')


def export_paragraphs(S, paras, out_dir, book_name=''):
    """The print's paragraphs: chapter -> [[verse, word], ...], word 0 = verse start."""
    out = {}
    for i, t in enumerate(S):
        if t['kind'] != 'verse':
            continue
        manual = [t.get('verse'), t.get('w')] in MANUAL_PARAS.get((book_name, t['ch']), [])
        if manual:
            paras.add(i)
        if [t.get('verse'), t.get('w')] in NO_PARAS.get((book_name, t['ch']), []):
            paras.discard(i)
        if (t.get('verse') == 1 and t.get('w') == 0) or manual or (i in paras and not t.get('nopara')):
            out.setdefault(str(t['ch']), []).append([t['verse'], t['w']])
    (out_dir / 'paragraphs.json').write_text(json.dumps(out))


_TEMPLATE_NAME = re.compile(r'\{\{\s*[^|{}]*\|?|[a-z-]+=')


def scan_words(s):
    """The comparable words of a page (wiki body or OCR): 5+ letters, ſ/u-v/i-j/w-vv folded."""
    s = _TEMPLATE_NAME.sub(' ', unicodedata.normalize('NFC', s)).lower()
    s = s.replace('ſ', 's').replace('w', 'vv').replace('v', 'u').replace('j', 'i')
    return set(re.findall(r'[a-z]{5,}', s))


def page_shifts(bodies, scans, margin=0.15, min_words=30):
    """Pages whose body matches a neighbouring scan better than its own: a dropped, doubled or
    mis-sorted scan shifts every body after it (2 Paralipomenon 899-952, Nov 2026).

    bodies, scans: parallel lists of page text. Returns [(index, own, neighbour_offset, neighbour)]."""
    B = [scan_words(b) for b in bodies]
    O = [scan_words(o) for o in scans]
    bad = []
    for n, bw in enumerate(B):
        if len(bw) < min_words or len(O[n]) < min_words:
            continue
        own = len(bw & O[n]) / len(bw)
        best = max(((d, len(bw & O[n + d]) / len(bw)) for d in (-1, 1) if 0 <= n + d < len(O) and len(O[n + d]) >= min_words),
                   key=lambda x: x[1], default=None)
        if best and best[1] > own + margin:
            bad.append((n, own, best[0], best[1]))
    return bad


def page_number_shifts(scans, printed, run_len=2):
    """Runs of pages whose scan's running head reads the printed number of a neighbouring page.

    The OCR reads about two heads in three and misreads a lone one by ±1 rarely (4 in ~1100,
    never twice running), so run_len consecutive reads off by the same d mean the scan list itself
    is shifted against the page numbers (a dropped or doubled scan), which page_shifts cannot see.
    scans: page OCR texts; printed: the printed page number each should carry.
    Returns [(first index of the run, d, run length)]."""
    reads = []
    for n, (s, want) in enumerate(zip(scans, printed)):
        head = ' '.join(s.splitlines()[:4])
        nums = {int(x) for x in re.findall(r'(?<!\d)(\d{1,4})(?!\d)', head)}
        if want in nums:
            reads.append((n, 0))
        elif {want - 1, want + 1} & nums and not {want - 1, want + 1} <= nums:
            reads.append((n, 1 if want + 1 in nums else -1))
    out, i = [], 0
    while i < len(reads):
        j = i
        while j + 1 < len(reads) and reads[j + 1][1] == reads[i][1]:
            j += 1
        if reads[i][1] and j - i + 1 >= run_len:
            out.append((reads[i][0], reads[i][1], j - i + 1))
        i = j + 1
    return out
