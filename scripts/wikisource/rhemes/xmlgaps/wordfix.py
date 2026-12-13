"""Apply edit rows to the XML: every stage of `rh.py xml-gaps` writes its results in this one format.

A row is  book <TAB> pb <TAB> old <TAB> new [<TAB> comment]
  old  the XML text as gaps.extract shows it (● per lost letter, ⁂ per lost word or span, line-end markers
       left out). It must contain a gap and occur exactly once on that printed page of that book.
  new  the print reading. | is a hyphenated line end (<g ref="char:EOLhyphen"/>), ¦ an unhyphenated one
       (<g ref="char:EOLunhyphen"/>), ▪ is <g ref="char:punc">▪</g>. A macron may be precomposed; it is written
       as the letter plus <g ref="char:cmbAbbrStroke">̄</g>. `new` may not hold ● or ⁂.
  Two prefixes on `new` act on the <note> that holds `old`:
    {::}rest      `old` begins with the note's lone mark gap: write `rest` and set the note's n="::" (the note
                  must not have an n already)
    {del-note}    nothing is printed in the margin there: remove the note; it may hold nothing but gaps
Kinds of edit:
  gap-only    `new` is `old` with its gaps filled in; only the <gap> elements are replaced and all the markup
              around them (EOL markers, <hi>, milestones) stays.
  whole-word  any other change: the XML words around the gap were misread. The span may hold no tag other
              than gap/desc/g, and `new` must keep every line-end marker and ▪ of the span.
  mark, del-note  as above.
Edits are applied from the end of the file back, so their offsets stay valid.
"""
import difflib
import html
import re
import unicodedata
import xml.etree.ElementTree as ET

from . import books as B
from . import gaps as GP

EOL = {'|': '<g ref="char:EOLhyphen"/>', '¦': '<g ref="char:EOLunhyphen"/>'}
STROKE = '<g ref="char:cmbAbbrStroke">̄</g>'
PUNC = '<g ref="char:punc">▪</g>'
OK_TAG = re.compile(r'<(/?)(gap|desc|g)\b[^>]*>')
MARK, DEL = '{::}', '{del-note}'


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
    first = unicodedata.normalize('NFD', old[0])[0]
    for st in streams:
        ch = st['chars']
        for i in range(len(ch)):
            if ch[i][0] != old[0] and ch[i][0] != first:
                continue
            if i and ch[i - 1][0] != ' ' and old[0] != ' ':
                continue  # start on a word boundary
            j = match_at(ch, i, old)
            if j is None or (j < len(ch) and ch[j][0] != ' ' and not old.endswith(' ')):
                continue  # end on a word boundary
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


def groups(span):
    """The span's characters split into words at its space characters."""
    out, cur = [], []
    for c in span:
        if c[0] == ' ':
            if cur:
                out.append(cur); cur = []
        else:
            cur.append(c)
    if cur:
        out.append(cur)
    return out


def trim(span, old, new):
    """(chars, new text) of the part that changes. Gap-free words that `old` and `new` share at either end
    are left out: they are only there to make `old` unique. None when the words do not line up."""
    gs, ot, nt = groups(span), old.split(), new.split()
    if len(gs) != len(ot) or not nt:
        return None
    gap = lambda t: '●' in t or '⁂' in t
    k = 0
    while k < min(len(ot), len(nt)) - 1 and ot[k] == nt[k] and not gap(ot[k]):
        k += 1
    m = 0
    while m < min(len(ot), len(nt)) - k - 1 and ot[-1 - m] == nt[-1 - m] and not gap(ot[-1 - m]):
        m += 1
    inner = gs[k:len(gs) - m]
    a, b = span.index(inner[0][0]), span.index(inner[-1][-1])
    return span[a:b + 1], ' '.join(nt[k:len(nt) - m])


def keep_eol(raw, chars, new):
    """`new` with the span's line-end markers put back where they fall, by aligning the letters."""
    parts, marks, n = [], [], 0
    for x, y in zip(chars, chars[1:] + [None]):
        d = unicodedata.normalize('NFD', x[0])
        parts.append(d)
        n += len(d)
        if y is not None and len(x) >= 5 and len(y) >= 5:
            for t in re.findall(r'char:EOL(un)?hyphen', raw[x[4]:y[3]]):
                marks.append((n, '¦' if t else '|'))
    o, w = ''.join(parts), unicodedata.normalize('NFD', new)
    ops = difflib.SequenceMatcher(None, o, w, autojunk=False).get_opcodes()

    def where(p):
        for tag, i1, i2, j1, j2 in ops:
            if i1 <= p <= i2:
                return j1 + (p - i1) if tag == 'equal' else (j2 if p == i2 else j1 + min(j2 - j1, p - i1))
        return len(w)
    for p, m in sorted(marks, reverse=True):
        q = where(p)
        w = w[:q] + m + w[q:]
    return unicodedata.normalize('NFC', w)


def note_around(raw, s, e):
    """(note start, open-tag end, close end) of the <note> holding raw[s:e], or None."""
    ns = raw.rfind('<note', 0, s)
    if ns < 0 or not re.match(r'<note[\s>]', raw[ns:ns + 6]):
        return None
    te = raw.index('>', ns) + 1
    ce = raw.find('</note>', te)
    if ce < e or raw.find('<note', te, s) >= 0:
        return None
    return ns, te, ce + len('</note>')


def read_rows(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip() or line.startswith('#'):
                continue
            r = line.rstrip('\n').split('\t')
            rows.append((r[0], int(r[1]), unicodedata.normalize('NFC', r[2]), unicodedata.normalize('NFC', r[3]),
                         r[4] if len(r) > 4 else ''))
    return rows


def write_rows(path, rows):
    with open(path, 'w', encoding='utf-8') as f:
        for r in rows:
            f.write('\t'.join(str(x).replace('\t', ' ') for x in r) + '\n')


def plan(raw, rows, spans):
    """(edits, refused): edits are (start, end, text, row, kind); refused are (row, why)."""
    cache, edits, bad = {}, [], []
    for r in rows:
        book, pb, old, new = r[0], int(r[1]), r[2], r[3]
        op = MARK if new.startswith(MARK) else DEL if new.startswith(DEL) else None
        if op:
            new = new[len(op):]
        if not ('●' in old or '⁂' in old):
            bad.append((r, 'old has no gap')); continue
        if '●' in new or '⁂' in new:
            bad.append((r, 'new still holds a gap marker')); continue
        if book not in spans:
            bad.append((r, f'{book} is not in this run')); continue
        if book not in cache:
            a, b, _ = spans[book]
            cache[book] = GP.streams(raw, a, b)[0]
        hits = find(cache[book], pb, old)
        if len(hits) != 1:
            bad.append((r, f'{len(hits)} matches')); continue
        span = hits[0]
        if op == DEL:
            s, e = next(c[3] for c in span if len(c) >= 5), next(c[4] for c in reversed(span) if len(c) >= 5)
            nt = note_around(raw, s, e)
            if not nt:
                bad.append((r, 'not inside a <note>')); continue
            inner = re.sub(r'<gap\b.*?</gap>|<gap\b[^>]*/>', '', raw[nt[1]:nt[2] - 7], flags=re.S)
            if re.sub(r'<[^>]+>', '', inner).strip():
                bad.append((r, 'the note holds text besides its gaps')); continue
            edits.append((nt[0], nt[2], '', r, 'del-note'))
            continue
        fills = gap_only(old, new, span) if op is None else None
        if fills is not None:
            edits.extend((gs, ge, markup(t), r, 'gap-only') for (gs, ge), t in fills)
            continue
        inner = trim(span, old, new)
        if inner is None:
            bad.append((r, 'old and new do not line up word for word at the ends')); continue
        chars, new = inner
        if any(len(c) < 5 for c in chars):
            bad.append((r, 'crosses a block boundary')); continue
        s, e = chars[0][3], chars[-1][4]
        seg = raw[s:e]
        other = [t for t in re.findall(r'<[^>]+>', seg) if not OK_TAG.fullmatch(t)]
        if other:
            bad.append((r, f'crosses {other[:2]}')); continue
        n_eol = seg.count('char:EOLhyphen') + seg.count('char:EOLunhyphen')
        if n_eol and not any(m in new for m in EOL):
            new = keep_eol(raw, chars, new)
        if sum(new.count(m) for m in EOL) < n_eol:
            bad.append((r, f'new drops {n_eol} line-end marker(s)')); continue
        if seg.count('char:punc') > new.count('▪'):
            bad.append((r, 'new drops a ▪')); continue
        if op == MARK:
            nt = note_around(raw, s, e)
            if not nt:
                bad.append((r, 'not inside a <note>')); continue
            tag = raw[nt[0]:nt[1]]
            has_n = re.search(r'\sn="([^"]*)"', tag)
            if has_n and has_n.group(1) != '::':
                bad.append((r, f'the note already has n="{has_n.group(1)}"')); continue
            if re.sub(r'<[^>]+>', '', raw[nt[1]:s]).strip():
                bad.append((r, 'the mark gap is not at the start of the note')); continue
            if not has_n:
                edits.append((nt[0], nt[1], '<note n="::"' + tag[len('<note'):], r, 'mark'))
            edits.append((s, e, markup(new), r, 'mark'))
            continue
        edits.append((s, e, markup(new), r, 'whole-word'))
    edits.sort(key=lambda x: (x[0], x[1]))
    keep = []
    for x in edits:
        if keep and keep[-1][1] > x[0]:
            bad.append((x[3], 'overlaps ' + keep[-1][3][2])); continue
        keep.append(x)
    return keep, bad


def apply(raw, edits):
    out = raw
    for s, e, m, _, _ in sorted(edits, key=lambda x: (x[0], x[1]), reverse=True):
        out = out[:s] + m + out[e:]
    return out


def check(raw, out, spans):
    """Problems with a written file: not NFC, does not parse, gaps changed outside the run's books."""
    bad = []
    if not unicodedata.is_normalized('NFC', out):
        bad.append('not NFC')
    try:
        ET.fromstring(out.encode('utf-8'))
    except ET.ParseError as e:
        bad.append(f'does not parse: {e}')
    sp_new = B.spans(out)
    a = B.outside_count(raw, spans)
    b = B.outside_count(out, {s: sp_new[s] for s in spans})
    if a != b:
        bad.append(f'gap count outside the run changed: {a} -> {b}')
    return bad


def report(edits, bad, raw, out):
    """Lines describing a plan: refusals, whole-word replacements and note edits listed apart."""
    lines = [f'REFUSED {r[0]} {r[1]} {r[2]!r} -> {r[3]!r}: {why}' for r, why in bad]
    rows = {}
    for s, e, m, r, kind in edits:
        rows.setdefault(kind, {})[r[:4]] = r
    for kind in ('whole-word', 'mark', 'del-note'):
        for r in rows.get(kind, {}).values():
            lines.append(f'{kind.upper()} {r[0]} {r[1]} {r[2]!r} -> {r[3]!r}  {r[4]}')
    counts = ', '.join(f'{len(v)} {k}' for k, v in sorted(rows.items()))
    lines.append(f'{sum(len(v) for v in rows.values())} rows ok ({counts or "none"}), {len(bad)} refused; '
                 f'gap elements removed: {raw.count("<gap ") - out.count("<gap ")}')
    return lines
