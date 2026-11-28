"""Apply gap fills to A11777.xml.

usage: applyxml.py decisions.json [--write]
decisions.json: list of {id, letters: [str per marker group]} OR fill.json rows with verdict 'fill' (pick).
Each gap element is replaced by its letters (XML-escaped). Refuses a row whose marker groups do not map
one-to-one onto its gap elements, or whose gap element offsets no longer hold a <gap>.
"""
import os, sys, re, json, html, unicodedata

STROKE = '<g ref="char:cmbAbbrStroke">\u0304</g>'


def markup(t):
    t = html.escape(unicodedata.normalize('NFD', t), quote=False)
    return unicodedata.normalize('NFC', t.replace('\u0304', STROKE))


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import XML


def groups_to_elems(g, letters):
    """marker groups in tok order -> {element ordinal: text}."""
    tok, gm = g['tok'], g['gm']
    out, gi, mi, i = {}, 0, 0, 0
    while i < len(tok):
        c = tok[i]
        if c == '●':
            out.setdefault(gm[mi], '')
            out[gm[mi]] += letters[gi]
            gi += 1; mi += 1
        elif c == '⁂':
            j = i
            elems = set()
            while j < len(tok) and tok[j] == '⁂':
                elems.add(gm[mi]); mi += 1; j += 1
            if len(elems) != 1:
                raise ValueError('a ⁂ run covers several gap elements')
            out[elems.pop()] = letters[gi]
            gi += 1
            i = j
            continue
        i += 1
    if gi != len(letters):
        raise ValueError(f'{len(letters)} letters for {gi} groups')
    return out


def main():
    rows = json.load(open(sys.argv[1]))
    write = '--write' in sys.argv
    raw = open(XML, encoding='utf-8').read()
    edits, bad = [], []
    for g in rows:
        if 'letters' in g and 'tok' in g:
            letters = g['letters']
        elif g.get('verdict') == 'fill':
            letters = g['cand'][g['pick']][1]
        else:
            continue
        try:
            m = groups_to_elems(g, letters)
        except Exception as e:
            bad.append((g['id'], str(e))); continue
        for k, (a, b, ext) in enumerate(g['gaps']):
            if k not in m:
                bad.append((g['id'], f'element {k} unfilled')); break
            if not raw[a:b].startswith('<gap') or not raw[a:b].endswith(('</gap>', '/>')):
                bad.append((g['id'], 'offset no longer a gap')); break
            t = m[k]
            if re.search(r'\s', t) and 'letter' in ext:
                bad.append((g['id'], 'space in a letter gap')); break
            edits.append((a, b, markup(t)))
    edits.sort(reverse=True)
    for i in range(1, len(edits)):
        if edits[i][1] > edits[i - 1][0]:
            raise SystemExit('overlapping edits')
    out = raw
    for a, b, t in edits:
        out = out[:a] + t + out[b:]
    print(len(edits), 'gap elements filled;', len(bad), 'refused')
    for x in bad[:30]:
        print('  refused', x)
    if write:
        open(XML, 'w', encoding='utf-8').write(out)
        print('written')


if __name__ == '__main__':
    main()
