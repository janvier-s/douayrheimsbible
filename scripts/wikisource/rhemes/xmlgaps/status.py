"""Open <gap>s per book of a volume, and which of them are explained.

A gap with reason="duplicate" (EEBO's duplicated page image) is explained by itself. Any other
explanation is a line of <volume>/xml-gaps-explained.tsv:  book <TAB> pb <TAB> tok <TAB> reason
(tok as gaps.extract shows it). A book is done when every gap left in its XML span is explained.
This module takes the volume directory as an argument and binds no paths at import, so `rh.py status`
can call it for whichever volume is active.
"""
import json
from pathlib import Path

from . import books as B
from . import gaps as GP


def explained(path):
    out = {}
    p = Path(path)
    if p.exists():
        for line in p.read_text(encoding='utf-8').splitlines():
            if line.strip() and not line.startswith('#'):
                b, pb, tok, why = (line.split('\t') + ['', '', '', ''])[:4]
                out[(b, int(pb), tok)] = why
    return out


def volume_xml(ws_dir):
    """(xml path, books.json slugs) of a volume, or (None, []) when it names no XML."""
    vf, bf = Path(ws_dir) / 'volume.json', Path(ws_dir) / 'books.json'
    if not vf.exists() or not bf.exists():
        return None, []
    xp = json.loads(vf.read_text(encoding='utf-8')).get('xml_path')
    if not xp or not Path(xp).expanduser().exists():
        return None, []
    return Path(xp).expanduser(), B.order(bf)


DUPLICATE = 'EEBO reason="duplicate": a duplicated page image, not lost text'


def open_gaps(raw, slugs, expl):
    """slug -> [(row, reason or None)] for the gap tokens left in each book's span. A duplicate-page gap
    explains itself."""
    sp = {s: v for s, v in B.spans(raw).items() if s in slugs}
    out = {s: [] for s in slugs if s in sp}
    for g in GP.extract(raw, sp):
        why = expl.get((g['book'], g['pb'], g['tok'])) or (DUPLICATE if g['reason'] == ['duplicate'] else None)
        out[g['book']].append((g, why))
    return out


def warnings(ws_dir, xml=None):
    """One line per book of the volume with unexplained gaps in its XML span (for `rh.py status`)."""
    xp, slugs = volume_xml(ws_dir)
    xp = Path(xml) if xml else xp
    if not xp or not slugs:
        return []
    raw = xp.read_text(encoding='utf-8')
    sp = {s: v for s, v in B.spans(raw).items() if s in slugs}
    counts = B.gap_counts(raw, sp)
    todo = [s for s in slugs if counts.get(s)]
    if not todo:
        return []
    res = open_gaps(raw, todo, explained(Path(ws_dir) / 'xml-gaps-explained.tsv'))
    lines = []
    for s in todo:
        n = sum(1 for _, why in res.get(s, []) if not why)
        if n:
            lines.append(f'warning: {s}: {n} unexplained <gap> token(s) in its XML span; run rh.py xml-gaps status --books {s}')
    return lines
