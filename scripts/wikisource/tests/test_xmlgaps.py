"""rh.py xml-gaps: book spans, gap extraction, wordfix edits, note alignment and inference on a small XML fixture."""
import pytest

from rhemes.xmlgaps import books as B
from rhemes.xmlgaps import gaps as GP
from rhemes.xmlgaps import infer as I
from rhemes.xmlgaps import notealign as NA
from rhemes.xmlgaps import wordfix as W

G1 = '<gap reason="illegible" resp="#APEX" extent="1 letter"><desc>•</desc></gap>'
G2 = '<gap reason="illegible" resp="#APEX" extent="2 letters"><desc>••</desc></gap>'
GW = '<gap reason="illegible" resp="#APEX" extent="1 word"><desc>〈◊〉</desc></gap>'
GF = '<gap reason="foreign"><desc>〈 in non-Latin alphabet 〉</desc></gap>'
GD = '<gap reason="duplicate" extent="1 page"><desc>〈1 page duplicate〉</desc></gap>'
HY = '<g ref="char:EOLhyphen"/>'
PUNC = '<g ref="char:punc">▪</g>'

XML = f'''<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>
<div n="Genesis" type="book"><pb n="1"/>
<p>In the begin{G1}ing God cre{HY}ated <hi>hea{G1}en</hi> and earth. And the earth was {GW} and voide.<note place="margin">{G2} The firſt day.</note> And God ſaid ſo.<note place="margin">Pſal. 3{G1}. {PUNC}</note></p>
<pb n="2"/><p>Moyſes vvrote it, ſaith the Greke {GF} and the good ſan{G1}{HY}tified man.<note n="::" place="margin">{G1}More danger.</note><note place="margin">{G1}</note><note place="margin">Text {G1} here.</note></p>
</div>
<div n="Exodus" type="book"><pb n="3"/><p>Theſe are the names {G1}f the children.</p>{GD}<pb n="4"/></div>
<div n="Leviticus" type="book"><pb n="5"/><p>And our Lord cal{G1}ed Moyſes.</p></div>
</body></text></TEI>'''


@pytest.fixture
def sp():
    return B.book_spans(XML, ['genesis', 'exodus'])


def rows_by_tok(sp):
    return {g['tok']: g for g in GP.extract(XML, sp)}


# books


def test_parse_range_follows_books_json_order():
    slugs = ['genesis', 'exodus', 'leviticus', 'numbers']
    assert B.parse_range('exodus..numbers', slugs) == ['exodus', 'leviticus', 'numbers']
    assert B.parse_range('numbers,genesis', slugs) == ['numbers', 'genesis']
    with pytest.raises(SystemExit):
        B.parse_range('numbers..genesis', slugs)
    with pytest.raises(SystemExit):
        B.parse_range('josue', slugs)


def test_spans_come_from_the_book_divs(sp):
    assert list(sp) == ['genesis', 'exodus']
    a, b, name = sp['exodus']
    assert name == 'Exodus' and XML[a:].startswith('<div n="Exodus"') and XML[b:].startswith('<div n="Leviticus"')
    assert B.spans(XML)['leviticus'][1] == XML.index('</body>')
    assert B.outside_count(XML, sp) == 1  # Leviticus
    with pytest.raises(SystemExit):
        B.book_spans(XML, ['numbers'])


# extraction


def test_extract_tokens_context_and_kinds(sp):
    G = GP.extract(XML, sp)
    T = rows_by_tok(sp)
    assert len(G) == 12
    assert T['begin●ing']['pb'] == 1 and T['begin●ing']['where'] == 'body'
    assert T['begin●ing']['L'] == ['In', 'the'] and T['begin●ing']['R'][:2] == ['God', 'created']
    assert T['hea●en']['tok'] == 'hea●en'                  # inside <hi>, one token
    assert [g['R'][0] for g in G if g['tok'] == '⁂' and g['reason'] == ['illegible']] == ['and']  # a word gap is ⁂
    assert T['●●']['where'] == 'note'                         # 2 letters, in a note
    assert T['3●.']['where'] == 'note'
    assert T['ſan●tified']['pb'] == 2                         # EOL marker joins the word
    assert T['●f']['book'] == 'exodus'
    foreign = [g for g in G if g['foreign']]
    assert len(foreign) == 1 and foreign[0]['reason'] == ['foreign']
    dup = [g for g in G if g['reason'] == ['duplicate']]
    assert len(dup) == 1 and dup[0]['book'] == 'exodus'
    assert all(g['book'] != 'leviticus' for g in G)


# wordfix


def run(rows, sp):
    rows = [(b, pb, o, n, '') for b, pb, o, n in rows]
    edits, bad = W.plan(XML, rows, sp)
    return edits, bad, W.apply(XML, edits)


def test_gap_only_fill_keeps_the_markup_around_the_gap(sp):
    edits, bad, out = run([('genesis', 1, 'hea●en and', 'heauen and'),
                           ('genesis', 2, 'ſan●tified', 'ſanctified')], sp)
    assert not bad and {e[4] for e in edits} == {'gap-only'}
    assert '<hi>heauen</hi> and earth' in out
    assert f'ſanc{HY}tified' in out
    assert W.check(XML, out, sp) == []


def test_macron_is_written_as_the_stroke_glyph(sp):
    _, bad, out = run([('genesis', 1, 'begin●ing', 'begiōing')], sp)
    assert not bad
    assert 'begio<g ref="char:cmbAbbrStroke">̄</g>ing' in out


def test_whole_word_replaces_only_the_changed_words_and_puts_back_line_ends(sp):
    edits, bad, out = run([('genesis', 1, 'In the begin●ing God created', 'In the beginnyng God created')], sp)
    assert not bad and [e[4] for e in edits] == ['whole-word']
    assert XML[edits[0][0]:edits[0][1]].startswith('begin<gap')    # the neighbours are left alone
    assert f'In the beginnyng God cre{HY}ated' in out
    edits, bad, out = run([('genesis', 1, 'God cre●ted', 'God created')], sp)  # no gap there: refused
    assert bad and bad[0][1] == '0 matches'
    # a reading that leaves out the line end gets it back where the letters align
    edits, bad, out = run([('genesis', 2, 'the good ſan●tified man.', 'the good ſanctified man.')], sp)
    assert not bad and f'ſanc{HY}tified' in out


def test_whole_word_line_end_inserted_when_a_misread_word_is_replaced(sp):
    edits, bad, out = run([('genesis', 2, 'good ſan●tified', 'good ſainctified')], sp)
    assert not bad and edits[0][4] == 'whole-word'
    assert f'ſainc{HY}tified' in out


def test_refusals(sp):
    cases = {
        ('genesis', 1, 'God created', 'God created'): 'old has no gap',
        ('genesis', 1, 'hea●en', 'hea●en'): 'new still holds a gap marker',
        ('leviticus', 5, 'cal●ed', 'called'): 'leviticus is not in this run',
        ('genesis', 1, 'Pſal. 3●. ▪', 'Pſal. 34.'): 'new drops a ▪',
        ('genesis', 2, '●', 'x'): '2 matches',
    }
    for row, why in cases.items():
        _, bad, _ = run([row], sp)
        assert bad and bad[0][1] == why, (row, bad)
    _, bad, _ = run([('genesis', 1, 'created hea●en', 'made heauen')], sp)  # a whole-word edit across <hi>
    assert bad and bad[0][1].startswith("crosses ['<hi>']")


def test_mark_sets_n_and_removes_the_gap(sp):
    edits, bad, out = run([('genesis', 1, '●● The', '{::}The')], sp)
    assert not bad and {e[4] for e in edits} == {'mark'}
    assert '<note n="::" place="margin">The firſt day.</note>' in out
    # a note that already has n="::" only loses the gap
    edits, bad, out = run([('genesis', 2, '●More', '{::}More')], sp)
    assert not bad and len(edits) == 1
    assert '<note n="::" place="margin">More danger.</note>' in out


def test_del_note_only_for_an_empty_note(sp):
    edits, bad, out = run([('genesis', 2, '●', '{del-note}')], sp)
    assert bad and bad[0][1] == '2 matches'
    xml = XML.replace(f'<note place="margin">{G1}</note>', f'<note place="margin">{G2}</note>')
    sp2 = B.book_spans(xml, ['genesis', 'exodus'])
    edits, bad = W.plan(xml, [('genesis', 2, '●●', '{del-note}', '')], sp2)
    assert not bad and edits[0][4] == 'del-note'
    assert f'man.<note n="::" place="margin">{G1}More danger.</note><note place="margin">Text' in W.apply(xml, edits)
    edits, bad = W.plan(XML, [('genesis', 2, 'Text ● here.', '{del-note}', '')], sp)
    assert bad and bad[0][1] == 'the note holds text besides its gaps'


def test_check_catches_changes_outside_the_run(sp):
    bad_out = XML.replace(f'cal{G1}ed', 'called')
    assert any('outside the run' in p for p in W.check(XML, bad_out, sp))
    assert any('parse' in p for p in W.check(XML, XML.replace('</note>', '', 1), sp))


def test_rows_round_trip(tmp_path):
    p = tmp_path / 'e.tsv'
    W.write_rows(p, [('genesis', 3, 'a●c', 'abc', 'x\ty')])
    assert W.read_rows(p) == [('genesis', 3, 'a●c', 'abc', 'x y')]


# notealign


def test_fits():
    assert NA.fits('Pſal. 3●.', 'Pſal. 34.')
    assert not NA.fits('Pſal. 3●.', 'Pſal. 345.')
    assert NA.fits('the ⁂ dwelt', 'the artificers dwelt')
    assert NA.fits('the ⁂ dwelt', 'the arte of man dwelt')
    assert not NA.fits('the ⁂ dwelt', 'the  dwelt')


def test_cv_orders_chapter_and_verse():
    assert NA.cv('12:3/notea') == (12, 3)
    assert NA.cv('12:sum') == (12, 0)
    assert NA.cv('2:art1/n3') == (2, 0)
    assert NA.cv('arg:0/n1') is None
    assert sorted(['10:1', '9:12', '9:2'], key=NA.cv) == ['9:2', '9:12', '10:1']


def texts(*items):
    return [(loc, s, [NA.norm(t) for t in s.split()]) for loc, s in items]


def test_choose_unique_and_tie_breaking():
    T = texts(('3:1/notea', 'Iudge not'), ('3:9/notea', 'Iudge not'), ('7:2/notea', 'Iudge not at al'),
              ('4:1/notea', 'An other note'), ('4:5/notea', 'A third note'))
    sc = lambda *ix: [(1.0, 2, i) for i in ix]
    assert NA.choose([(1.0, 2, 3), (0.5, 1, 4)], T, [], 0, 3) == ((1.0, 2, 3), 'unique')
    # a tie with no anchors after the note is refused
    best, why = NA.choose(sc(0, 1), T, [(10, 3)], 50, 2)
    assert best is None and 'disagree' in why
    # anchors 3:5 before and 4:1 after: only 3:9 lies between them
    best, how = NA.choose(sc(0, 1), T + texts(('3:5/notea', 'x')), [(10, 5), (90, 3)], 50, 2)
    assert best == (1.0, 2, 1) and how.startswith('between anchors (3, 5)..(4, 1)')
    # two tied notes between the anchors: the one of similar length wins
    T2 = texts(('3:1/notea', 'Iudge not'), ('3:2/notea', 'Iudge not at al and more words here'),
               ('2:9/notea', 'x'), ('4:1/notea', 'y'))
    best, how = NA.choose(sc(0, 1), T2, [(10, 2), (90, 3)], 50, 2)
    assert best == (1.0, 2, 0) and 'similar length' in how
    # two tied notes with the same text: either will do
    T3 = texts(('3:1/notea', 'Iudge not'), ('3:2/notea', 'Iudge not'), ('2:9/notea', 'x'), ('4:1/notea', 'y'))
    best, how = NA.choose(sc(0, 1), T3, [(10, 2), (90, 3)], 50, 2)
    assert best is not None and 'same text' in how


def test_diff_rows_gap_fill_mark_and_whole_word():
    n = {'book': 'genesis', 'pb': 1, 'is_note': True}
    rows, whole, refused = NA.diff_rows(n, '●● The firſt d●y of the weke'.split(), 'The firſt day of the weke'.split(), 'L', 1.0)
    assert ('genesis', 1, '●● The', '{::}The', 'L; lone mark opening the note = ::') in rows
    assert ('genesis', 1, 'firſt d●y of', 'firſt day of', 'L') in rows
    rows, whole, refused = NA.diff_rows(n, 'Then w●ixing proud'.split(), 'Then waxing proud'.split(), 'L', 0.9)
    assert not rows and whole == [('genesis', 1, 'Then w●ixing proud', 'Then waxing proud', 'L; whole-word')]
    rows, whole, refused = NA.diff_rows(n, 'Then w●ixing proud'.split(), 'Then waxing proud'.split(), 'L', 0.7)
    assert not rows and not whole and refused                    # not strong enough
    rows, whole, refused = NA.diff_rows(n, 'and pla ●eth it'.split(), 'and placeth it'.split(), 'L', 0.9)
    assert whole == [('genesis', 1, 'and pla ●eth it', 'and placeth it', 'L; whole-word')]
    rows, whole, refused = NA.diff_rows(n, '●More danger'.split(), 'More danger'.split(), 'L', 1.0)
    assert rows == [('genesis', 1, '●More danger', '{::}More danger', 'L; mark opening the note = ::')]


# inference


def test_infer_needs_one_json_reading_and_one_corpus_form():
    lex = {'chap.': 5, 'cheap.': 2, 'leg.': 3, 'Leg.': 1, 'seg.': 1, 'Pſal.': 9, 'tithes': 4}
    g = lambda tok, fills: {'tok': tok, 'cand': [[None, list(f), 'src', '', '', '', [], 'own'] for f in fills]}
    assert I.infer(g('tith●s', ['e']), lex)[0] == 'tithes'
    assert I.infer(g('Pſ●l.', ['a']), lex)[0] == 'Pſal.'
    assert I.infer(g('●eg.', ['l']), lex)[0] is None            # leg. and seg. both fit
    assert I.infer(g('tith●s', ['e', 'a']), lex)[0] is None      # two JSON readings
    assert I.infer(g('tith●s', []), lex)[0] is None              # no JSON reading
    assert I.infer(g('c. 1●.', ['2']), lex)[0] is None           # citation numbers are never inferred
    assert I.infer(g('t⁂s', ['ithe']), lex)[0] is None           # word gaps are not inferred


def _tsv(path, words):
    hdr = 'level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n'
    rows = ''.join(f'5\t1\t1\t1\t{i}\t1\t{x}\t{y}\t40\t30\t90\t{t}\n' for i, (x, y, t) in enumerate(words, 1))
    path.write_text(hdr + rows, encoding='utf-8')
    return str(path)


def test_pagemap_reads_the_running_head_number_only(tmp_path):
    from rhemes.xmlgaps import pagemap as PM
    head = _tsv(tmp_path / 'a.tsv', [(100, 40, 'THE'), (1400, 42, '112'), (100, 300, '23'), (100, 2000, 'end')])
    body = _tsv(tmp_path / 'b.tsv', [(100, 40, 'PSALME'), (100, 900, '23'), (100, 2000, 'end')])
    assert PM.head_number(head) == 112
    assert PM.head_number(body) is None


def test_pagemap_offset_is_the_mode_and_maps_every_file():
    from rhemes.xmlgaps import pagemap as PM
    # Psalms: the split leaves out the preface, so file 1 is page 15; misprinted heads are outvoted
    heads = {1: 15, 2: 16, 3: 9, 4: 18, 5: None, 6: 224, 7: 21}
    assert PM.offset(heads) == 14
    pm = PM.build(heads, 7)
    assert pm[15] == 1 and pm[19] == 5 and pm[21] == 7 and len(pm) == 7
    assert PM.build({1: 15, 2: 90}, 2) is None          # no settled offset: keep books.json
    assert PM.build(heads, 2, page_offset=4)[19] == 1
    # a volume whose offset changes part-way keys the map by the real wiki page (tome 2: +4 from p. 1006)
    wk = lambda p: p + (4 if p >= 1006 else 0)
    assert PM.build({1: 1028, 2: 1029, 3: 1030, 4: 1031}, 4, wiki_of=wk) == {1032: 1, 1033: 2, 1034: 3, 1035: 4}
    # printed pages the volume prints twice resolve to None: they follow their neighbours' consecutive wiki pages
    dup = lambda p: None if p < 1005 else p + 4
    assert PM.build({1: 1002, 2: 1003, 3: 1004, 4: 1005, 5: 1006, 6: 1007}, 6, wiki_of=dup) == {1006: 1, 1007: 2, 1008: 3, 1009: 4, 1010: 5, 1011: 6}


def test_fileno_prefers_a_pagemap_over_the_books_json_offset(monkeypatch):
    from rhemes.xmlgaps import fill as F
    monkeypatch.setitem(F.BOOKS, 'zz-book', {'first': 3, 'last': 20})
    monkeypatch.setitem(F._PM, 'zz-book', {15: 1, 16: 2})
    assert F.fileno('zz-book', 15) == 1
    assert F.fileno('zz-book', 10) == 8                 # outside the map: the plain offset


def test_tile_box_gives_a_word_its_neighbours_and_stays_on_the_page():
    from rhemes.xmlgaps import crops as C
    assert C.tile_box([[500, 400, 200, 60]], (2000, 3000)) == (320, 346, 880, 514)
    assert C.tile_box([[10, 5, 200, 60]], (400, 90)) == (0, 0, 390, 90)
