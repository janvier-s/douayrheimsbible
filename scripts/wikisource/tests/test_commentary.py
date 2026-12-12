from rhemes import commentary, generate


def test_commentary_paragraph_follows_the_marks():
    run = generate.BookRun(book='psalms', commentary={(3, 4): {'f': 4, 'e': 4}})
    verse = {'verse': 4, 'text': 'But <na>(e)</na> thou art my <na>(f)</na> glorie',
             'notes': [{'label': 'f', 'text': 'geuing <i>victorie</i>,'}, {'label': 'e', 'text': 'But I auouch,'}]}
    out = generate.commentary_paragraph([verse], 3, 4, run=run)
    assert out.index('auouch') < out.index('victorie')
    assert out.count('{{sup|∷}}') == 2
    body = generate.render_verse(verse, 3, run=run)
    assert body.count('{{sup|∷}}') == 2
    assert 'auouch' not in body and '{{MOUTER' not in body


def test_glosses_set_after_a_later_verse_gather_there():
    run = generate.BookRun(book='psalms', commentary={(28, 3): {'a': 4}, (28, 4): {'b': 4}})
    verses = [{'verse': 3, 'text': '<na>(a)</na> x', 'notes': [{'label': 'a', 'text': 'first'}]},
              {'verse': 4, 'text': '<na>(b)</na> y', 'notes': [{'label': 'b', 'text': 'second'}]}]
    assert generate.commentary_paragraph(verses, 28, 3, run=run) == ''
    out = generate.commentary_paragraph(verses, 28, 4, run=run)
    assert out.index('first') < out.index('second')


def test_anchor_is_the_last_line_before_the_gloss():
    starts = [(0, 't1'), (100, 1), (200, 2), (300, 3)]
    assert commentary.anchor_of(150, 2, starts, 2, False) == 2  # never before its own verse
    assert commentary.anchor_of(350, 2, starts, 2, False) == 3
    assert commentary.anchor_of(50, 1, starts, 't1', True) == 't1'


def test_norm_reads_long_s_and_double_v_as_the_ocr_does():
    assert commentary.norm('ſo vvhat <i>Iuſt</i> & v.') == commentary.norm('so what Iust and u.')


def test_psalm_catchword_marks_a_heading_break():
    from rhemes.pagebreaks import heading_catch
    for read in ('PSALME,', 'PSAL.', 'PSAIME,', 'PALME'):
        assert heading_catch(read) == '@chap', read
    assert heading_catch('ANNO-') == '@annhead'
    assert heading_catch('CHAP.') == '@chap'
    assert heading_catch('Pſalme') is None  # a word of the text, not a heading
    assert heading_catch('delectable,') is None
    assert heading_catch('') is None


def test_one_false_match_does_not_lose_the_lines_after_it():
    assert commentary.in_order([(10, 'a'), (900, 'x'), (200, 'b'), (300, 'c')]) == [(10, 'a'), (200, 'b'), (300, 'c')]
    assert commentary.in_order([]) == []


def test_a_column_match_that_clearly_beats_the_margin_runs_under():
    assert commentary.in_column(0.47, 0.12) and commentary.in_column(0.6, 0.55)
    assert not commentary.in_column(0.45, 0.3) and not commentary.in_column(0.3, 0.0)


def test_a_gloss_before_the_psalm_starts_is_set_before_it():
    starts = [(100, 't1'), (200, 1)]
    assert commentary.anchor_of(50, 1, starts, 't1', False) == 'b1'
    assert commentary.anchor_of(50, 1, [(200, 1)], 't1', False) == 1  # title not found
    assert commentary.rank('b1') < commentary.rank('t1') < commentary.rank(1)
