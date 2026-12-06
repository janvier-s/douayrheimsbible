"""rh.py sh-sweep: which words go to agy, and the ledger edit for an agreed reading."""
from PIL import Image, ImageDraw

from rhemes.shsweep import agreed, edit, needs_reading, r_value


def test_needs_reading_thresholds():
    # no threshold: every word is read
    assert needs_reading('s', 0.5, None, None) and needs_reading('ſ', 0.0, None, None)
    # 1609 OT: a data s with r >= 0.22 is settled round
    assert not needs_reading('s', 0.3, 0.22, None) and needs_reading('s', 0.1, 0.22, None)
    # 1582 NT: a data ſ with |r| < 0.12 is settled long
    assert not needs_reading('ſ', -0.05, None, 0.12) and needs_reading('ſ', 0.2, None, 0.12)
    assert needs_reading('s', None, 0.22, 0.12)


def test_agreed_needs_two_matching_letters():
    assert agreed({1: 'L', 2: 'S', 3: '?', 4: 'L'}, {1: 'L', 2: 'L', 3: '?'}) == {1: 'L'}


def test_edit_widens_until_unique():
    t = 'and she shal come, and she shal goe'
    assert edit(t, 'shal', 1, 0, 'ſ') == ('she shal goe', 'she ſhal goe')
    assert edit(t, 'she', 0, 0, 'ſ') == ('and she shal come,', 'and ſhe shal come,')


def test_edit_states():
    assert edit('my daies ſhal be', 'shal', 0, 0, 'ſ') == 'done'
    assert edit('my daies shal be', 'shew', 0, 0, 'ſ') == 'noword'
    assert edit('my daies shal be', 'shal', 1, 0, 'ſ') == 'noord'
    assert edit('thou ſhalt', 'ſhalt', 0, 0, 's') == ('ſhalt', 'shalt')
    # tags are not words, and a word inside tags is found
    assert edit('<i>fleſh</i> and flesh', 'flesh', 1, 3, 'ſ') == ('flesh', 'fleſh')


def _word(tall_s):
    """A synthetic 'sh': the s rises to the h's top (long) or starts at x-height (round)."""
    im = Image.new('L', (1897, 200), 255)
    d = ImageDraw.Draw(im)
    d.rectangle((100, 40 if tall_s else 90, 130, 150), fill=0)  # s
    d.rectangle((170, 40, 200, 150), fill=0)  # h
    return im


def test_r_value_separates_long_and_round():
    box = (95, 30, 110, 125)
    assert abs(r_value(_word(True), box, 'sh', 0)) < 0.12
    assert r_value(_word(False), box, 'sh', 0) >= 0.22
