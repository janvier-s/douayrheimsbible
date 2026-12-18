"""rh.py xml-gaps: fill the <gap>s of the OT XML book by book, cheapest evidence first.

python3 -I scripts/wikisource/rh.py xml-gaps STAGE --books FIRST..LAST [--work DIR] [options]

Stages, in order of cost. Each extracts the gaps afresh from the XML, so it sees only the gaps still open;
apply each stage's rows before running the next.
  extract              list the open gaps (DIR/gaps.json) and print a summary
  align                a. each note aligned with its own odr-original JSON note (whole-note diff), then
                          --by-anchor for the short notes it refused -> DIR/a-align.tsv;
                          whole-word replacements (strong alignment, misread XML letters) -> DIR/a-align-whole.tsv
  vote                 b. JSON word confirmed by Transkribus, Vision or Kraken OCR -> DIR/b-vote.tsv (DIR/vote.json)
  infer                c. the only corpus word that fits, where the JSON agrees -> DIR/c-infer.tsv
  crops                d. scan crops for what is left: full-width bands anchored by the body words before
                          the note mark, else whole-note tiles; word tiles for body gaps -> DIR/crops/
                          (sheet-NN.jpg, todo.tsv: fill column 4 with the print reading, then apply it)
  apply FILE [--write] [--show]  check FILE's rows (wordfix format), print what they do, and with --write write the XML
                       when no row is refused and the result is NFC, parses, and leaves the gaps outside
                       the run's books as they were
  pagemap [--write]    the page each OCR split file shows, from its running-head number; --write saves
                       pagemaps/pagemap-BOOK.json for a book whose split does not start on its books.json first page
  status               open gaps per book, each with its explanation from <volume>/xml-gaps-explained.tsv;
                       exits 1 while a gap is unexplained
Options: --books defaults to every book of books.json for status; --work defaults to
<xml_gaps_work of volume.json>/FIRST-LAST; --min (align score, default 0.6); --columns (crops: whole margin column
when a note cannot be placed); --xml PATH (instead of the volume's xml_path).
"""
import json
import os
import sys

from . import books as B
from . import paths as P
from . import wordfix as W


def opt(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def load(argv):
    xml = opt(argv, '--xml', P.XML)
    if not xml:
        raise SystemExit(f'xml-gaps: no xml_path in {P.VOLUME_DIR}/volume.json (or pass --xml PATH)')
    with open(xml, encoding='utf-8') as f:
        raw = f.read()
    slugs = B.order(P.BOOKS_JSON)
    if not slugs:
        raise SystemExit(f'xml-gaps: no books in {P.BOOKS_JSON}')
    spec = opt(argv, '--books')
    if not spec:
        if argv[0] != 'status':
            raise SystemExit('xml-gaps: --books FIRST..LAST is required')
        chosen = slugs
    else:
        chosen = B.parse_range(spec, slugs)
    sp = B.book_spans(raw, chosen)
    if not opt(argv, '--work') and not P.WORK and argv[0] != 'status':
        raise SystemExit(f'xml-gaps: no xml_gaps_work in {P.VOLUME_DIR}/volume.json (or pass --work DIR)')
    work = opt(argv, '--work') or os.path.join(P.WORK, chosen[0] if len(chosen) == 1 else f'{chosen[0]}-{chosen[-1]}')
    return xml, raw, sp, work


def extract(raw, sp, work=None):
    from . import gaps as GP
    G = GP.extract(raw, sp)
    if work:
        os.makedirs(work, exist_ok=True)
        with open(os.path.join(work, 'gaps.json'), 'w', encoding='utf-8') as f:
            json.dump(G, f, ensure_ascii=False, indent=0)
    return G


def refusals(refused, label):
    for n, why in refused:
        toks = ' '.join(n['toks']) if 'toks' in n else n['tok']
        print(f'  {label} refused {n["book"]} {n["pb"]} {toks!r}: {why}')


def voted(raw, sp, work):
    from . import fill as F
    G = F.vote(extract(raw, sp, work))
    with open(os.path.join(work, 'vote.json'), 'w', encoding='utf-8') as f:
        json.dump(G, f, ensure_ascii=False, indent=0)
    return G


def cmd_align(raw, sp, work, argv):
    from . import notealign as NA
    G = extract(raw, sp, work)
    rows, whole, refused, handled = NA.align(G, raw, sp, float(opt(argv, '--min', 0.6)))
    arows, arefused = NA.by_anchor([g for g in G if g['id'] not in handled], raw)
    W.write_rows(os.path.join(work, 'a-align.tsv'), rows + arows)
    W.write_rows(os.path.join(work, 'a-align-whole.tsv'), whole)
    refusals(refused, 'align')
    refusals(arefused, 'anchor')
    print(f'align: {len(rows)} rows, by anchor: {len(arows)} rows, whole-word: {len(whole)} rows '
          f'(review {work}/a-align-whole.tsv before applying it)')


def cmd_vote(raw, sp, work):
    from collections import Counter
    from . import fill as F
    G = voted(raw, sp, work)
    rows = F.rows_for(G)
    W.write_rows(os.path.join(work, 'b-vote.tsv'), rows)
    print('verdicts:', dict(Counter(g['verdict'] for g in G)))
    print(f'vote: {len(rows)} rows -> {work}/b-vote.tsv')


def cmd_infer(raw, sp, work):
    from . import infer as I
    G = voted(raw, sp, work)
    rows, refused = I.rows_for(G)
    W.write_rows(os.path.join(work, 'c-infer.tsv'), rows)
    refusals(refused, 'infer')
    print(f'infer: {len(rows)} rows -> {work}/c-infer.tsv')


def todo_row(g, k, how, n):
    from .fill import widen
    old, _ = widen(g, g['tok'], g['tok'])
    guess = ' / '.join(c[0] for c in (g.get('cand') or [])[:3])
    return (g['book'], g['pb'], old, '', f'tile #{k} {how}; note: {n["text"][:80]}; JSON: {guess or "-"}')


def cmd_crops(raw, sp, work, argv):
    from . import crops as C
    from . import notecrops as NC
    G = voted(raw, sp, work)
    out = os.path.join(work, 'crops')
    os.makedirs(out, exist_ok=True)
    tiles, todo, missed = [], [], []
    byid = {g['id']: g for g in G}
    for n in NC.notes_of(G, raw):
        gs = [byid[i] for i in n['ids']]
        k = len(tiles) + 1
        t, how = None, ''
        kt = [C.kraken_tile(g, k + j) for j, g in enumerate(gs)]
        if all(x is not None for x in kt):
            for j, (g, x) in enumerate(zip(gs, kt)):
                tiles.append(x)
                todo.append(todo_row(g, k + j, 'kraken', n))
            continue
        if n['is_note']:
            from . import krakenloc as K
            strip = K.margin_strip(n, k)
            if strip is not None:
                t, how = strip, 'strip'
        if t is None and n['is_note']:
            b = NC.band(n)
            if b:
                t, how = NC.band_tile(b[0], b[1], b[2], f'#{k} {n["book"]} {n["pb"]} [band]'), 'band'
            else:
                t, flag = NC.note_tile(n, k, '--columns' in argv)
                how = 'note' + flag
        elif t is None:
            t = C.word_tile(gs[0], k)
            how = 'word'
        if t is None:
            missed.append(n); continue
        tiles.append(t)
        for g in gs:
            todo.append(todo_row(g, k, how, n))
    n_sheets = C.pack(tiles, out)
    W.write_rows(os.path.join(out, 'todo.tsv'), todo)
    for n in missed:
        print(f'  not placed on a scan: {n["book"]} {n["pb"]} {n["text"][:60]!r}')
    print(f'crops: {len(tiles)} tiles on {n_sheets} sheets, {len(todo)} rows in {out}/todo.tsv, {len(missed)} not placed')


def cmd_apply(xml, raw, sp, argv):
    path = argv[1] if len(argv) > 1 and not argv[1].startswith('--') else None
    if not path:
        raise SystemExit('xml-gaps apply FILE [--write]')
    rows = [r for r in W.read_rows(path) if r[3]]
    edits, bad = W.plan(raw, rows, sp)
    out = W.apply(raw, edits)
    if '--show' in argv:
        for a, b, m, r, kind in edits:
            print(f'  {kind} {r[0]} {r[1]}: {" ".join(raw[a:b].split())!r} -> {m!r}')
    for line in W.report(edits, bad, raw, out):
        print(line)
    problems = W.check(raw, out, sp)
    for p in problems:
        print('CHECK', p)
    before, after = B.gap_counts(raw, sp), B.gap_counts(out, {s: B.spans(out)[s] for s in sp})
    print('gaps per book:', ', '.join(f'{s} {before[s]}->{after[s]}' for s in sp if before[s] or after[s]) or 'none')
    if '--write' in argv:
        if bad or problems:
            print('not written: fix the refused rows and failed checks first')
            return 1
        with open(xml, 'w', encoding='utf-8') as f:
            f.write(out)
        print('written', xml)
    return 1 if (bad or problems) else 0


def cmd_status(raw, sp):
    from . import status as S
    res = S.open_gaps(raw, list(sp), S.explained(P.EXPLAINED))
    unexplained = 0
    for s in sp:
        rows = res.get(s, [])
        n_un = sum(1 for _, why in rows if not why)
        unexplained += n_un
        if rows or len(sp) <= 3:
            print(f'{s}: {len(rows)} open gap token(s), {n_un} unexplained')
        for g, why in rows:
            print(f'  {g["pb"]} {g["where"]} {" ".join(g["L"][-2:])} [{g["tok"]}] {" ".join(g["R"][:2])}'
                  f' -- {why or "UNEXPLAINED"}')
    total = sum(len(v) for v in res.values())
    print(f'{total} open gap token(s) in {len(sp)} book(s), {unexplained} unexplained')
    return 1 if unexplained else 0


def main(argv):
    if not argv or argv[0] in ('-h', '--help') or argv[0] not in (
            'extract', 'align', 'vote', 'infer', 'crops', 'apply', 'status', 'pagemap'):
        print(__doc__)
        return 2
    xml, raw, sp, work = load(argv)
    cmd = argv[0]
    if cmd == 'status':
        return cmd_status(raw, sp)
    if cmd == 'apply':
        return cmd_apply(xml, raw, sp, argv)
    if cmd == 'pagemap':
        from . import pagemap
        pagemap.cmd(sp, argv)
        return 0
    os.makedirs(work, exist_ok=True)
    if cmd == 'extract':
        from .gaps import summary
        print(summary(extract(raw, sp, work)), '->', work)
    elif cmd == 'align':
        cmd_align(raw, sp, work, argv)
    elif cmd == 'vote':
        cmd_vote(raw, sp, work)
    elif cmd == 'infer':
        cmd_infer(raw, sp, work)
    elif cmd == 'crops':
        cmd_crops(raw, sp, work, argv)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
