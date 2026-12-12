from rhemes import commentary, generate


def test_commentary_paragraph_follows_the_marks():
    run = generate.BookRun(book='psalms', commentary={(3, 4): ['e', 'f']})
    verse = {'verse': 4, 'text': 'But <na>(e)</na> thou art my <na>(f)</na> glorie',
             'notes': [{'label': 'f', 'text': 'geuing <i>victorie</i>,'}, {'label': 'e', 'text': 'But I auouch,'}]}
    out = generate.commentary_paragraph(verse, 3, run=run)
    assert out.index('auouch') < out.index('victorie')
    assert out.count('{{sup|∷}}') == 2
    body = generate.render_verse(verse, 3, run=run)
    assert body.count('{{sup|∷}}') == 2
    assert 'auouch' not in body and '{{MOUTER' not in body


def test_a_verse_without_commentary_has_no_paragraph():
    run = generate.BookRun(book='psalms')
    assert generate.commentary_paragraph({'verse': 1, 'text': '', 'notes': []}, 3, run=run) == ''


def test_norm_reads_long_s_and_double_v_as_the_ocr_does():
    assert commentary.norm('ſo vvhat <i>Iuſt</i> & v.') == commentary.norm('so what Iust and u.')
