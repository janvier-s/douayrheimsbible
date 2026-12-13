"""The XML <note>s that hold gap rows: their text with gap markers, and the body words before each mark."""
import html
import re

from . import fill as F


def note_text(raw, s, e):
    t = re.sub(r'<gap [^>]*extent="(\d+) letters?"[^>]*>.*?</gap>', lambda m: '●' * int(m.group(1)), raw[s:e], flags=re.S)
    t = re.sub(r'<gap .*?</gap>', '⁂', t, flags=re.S)
    t = t.replace('<g ref="char:cmbAbbrStroke">̄</g>', '̄')
    t = re.sub(r'<g ref="char:EOLhyphen"/>', '-|', t)
    t = re.sub(r'<g ref="char:EOLunhyphen"/>', '|', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    return html.unescape(re.sub(r'\s+', ' ', t).strip())


def notes_of(G, raw):
    """Gap rows grouped by the <note> that holds them (or, outside notes, a window of their context)."""
    by = {}
    for g in G:
        s = raw.rfind('<note', 0, g['span'][0])
        e = raw.find('</note>', g['span'][1])
        is_note = g['where'] == 'note' and s >= 0 and raw.find('</note>', s) == e
        if not is_note:
            s, e = g['Ls'][0][0] if g['Ls'] else g['span'][0], g['Rs'][-1][1] if g['Rs'] else g['span'][1]
        by.setdefault((s, e, is_note), []).append(g)
    out = []
    for (s, e, is_note), gs in sorted(by.items()):
        out.append({'book': gs[0]['book'], 'pb': gs[0]['pb'], 'ids': [g['id'] for g in gs], 'at': s,
                    'is_note': is_note, 'before': words_before(raw, s),
                    'toks': [g['tok'] for g in gs], 'text': note_text(raw, s, e)})
    return out


def words_before(raw, s, n=5):
    t = re.sub(r'<note.*?</note>', ' ', raw[max(0, s - 1500):s], flags=re.S)
    t = re.sub(r'<[^>]+>', '', re.sub(r'<g ref="char:EOL\w*"/>\s*', '', t))
    return [F.onorm(w) for w in t.split() if F.onorm(w)][-n:]
