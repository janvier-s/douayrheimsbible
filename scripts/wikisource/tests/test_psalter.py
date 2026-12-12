from rhemes import psalter


def v(n, text):
    return {'verse': n, 'text': text}


def test_first_line_is_the_first_capitals_word():
    assert psalter.first_line(4, [v(1, 'Vnto the end, a Pſalme of Dauid.'), v(2, 'WHEN <na>(c)</na> I inuocated')]) == (2, 'WHEN')
    assert psalter.first_line(24, [v(1, 'Vnto <na>(a)</na> the end. TO THEE ô Lord')]) == (1, 'TO')
    assert psalter.first_line(9, [v(1, 'Vnto the end.'), v(2, 'I WIL confeſſe')]) == (2, 'I')


def test_first_line_where_the_data_has_no_capitals():
    assert psalter.first_line(17, [v(1, 'Vnto the end: (2. Reg. 22.) <na>[1]</na> I wil <na>(d)</na> loue')]) == (1, 'I wil')
    assert psalter.first_line(61, [v(1, 'Vnto the end.'), v(2, 'Shal not my ſoule')]) == (2, 'Shal')


def test_split_at_the_first_line():
    head, tail = psalter.split_title('Vnto the end, a Pſalme of Dauid. {{sup|∷}} LORD thou', 'LORD')
    assert head == 'Vnto the end, a Pſalme of Dauid. {{sup|∷}}'
    assert tail == 'LORD thou'
    assert psalter.split_title('BEATVS man', 'BEATVS') == ('', 'BEATVS man')


def test_title_marks():
    text = 'Vnto <na>(a)</na> the end. <na>[1]</na> I wil <na>(d)</na> loue'
    assert psalter.title_labels(text, 'I wil') == {'a', '1'}
