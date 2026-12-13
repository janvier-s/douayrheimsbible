"""rhemes.text: the folding and wiki-text helpers, pinned to what they did before the move.
The folding functions differ on purpose (each comparison needs its own key); they stay separate."""
import pytest

from rhemes import text

PQ = '<noinclude><pagequality level="3" user="Bob" />x</noinclude>\n'


@pytest.mark.parametrize('w, key', [('Vvhē', 'whe'), ('ſ', 's'), ('IESVS,', 'iesus'), ('vpō', 'upo'), ('“ſinne,”', 'sinne')])
def test_fold_word(w, key):
    assert text.fold_word(w) == key  # marks dropped, not expanded


@pytest.mark.parametrize('w, c', [('“ſinne,”', 'ſinne'), ('(Iohn)', 'Iohn'), ('...', '')])
def test_core(w, c):
    assert text.core(w) == c


@pytest.mark.parametrize('w, chars, key', [('æneas,', 'aeneas,', 'aeneas'), ('Æneas', 'Æneas', 'neas'),
                                           ('Vvhy?', 'Vvhy?', 'vhy'), ('ſœ', 'soe', 'soe')])
def test_fold_chars_and_key(w, chars, key):
    # current behaviour: capitals are not folded (Æ, Vv); pinned, not fixed here
    assert text.fold_chars(w) == chars
    assert text.fold_key(w) == key


@pytest.mark.parametrize('w, key', [('{{dropinitial|T}}HE', 'the'), ('{{sc|Iesvs}}', 'iesvs'), ('⟦v3⟧fuffer', 'svsser'),
                                    ('ſāint', 'saint'), ('Iudas{{ls}}', 'ivdas')])
def test_wiki_word_key(w, key):
    assert text.wiki_word_key(w) == key


@pytest.mark.parametrize('w, p', [('po{{ls}}sible <i>and</i> {{sc|Lord}}', 'poſsible  and   Lord '),
                                  ('{{rh|12|{{sc|the gospel}}|x}}', ' 12  the gospel  x '),
                                  ('[[File:a.png|20px]] b', '  b'),
                                  ('{{verse|chapter=1|verse=2}}text', ' 1 2 text'),
                                  ('{{verse|chapter=1|verse=2|align=float}}text', ' 1 2 text')])
def test_wiki_to_plain(w, p):
    assert text.wiki_to_plain(w) == p


def test_long_s_round_trip():
    assert text.ls_to_wiki('poſſible') == 'po{{ls}}{{ls}}ible'
    assert text.wiki_to_ls('po{{ls}}sible') == 'poſsible'


def test_pagequality():
    assert text.pagequality_bare(PQ) == '<noinclude><pagequality />x</noinclude>'
    assert text.pagequality_blank_user(PQ) == '<noinclude><pagequality level="3" user="" />x</noinclude>'


def test_nfc():
    assert text.nfc('ō') == 'ō'


@pytest.mark.parametrize('src, want', [
    ("''Luc. 3, 31.''", "''Luc.'' 3, 31."),
    ("''Mat. 14, 17. 15, 34.''", "''Mat.'' 14, 17. 15, 34."),
    ("''3. Thamar.'']", "3. ''Thamar.'']"),
    ("''1 Cor. 7, 10.''", "1 ''Cor.'' 7, 10."),
    ("''Aug. li. 2. c. 4.''", "''Aug. li.'' 2. ''c.'' 4."),
    ("''34. Come ye, 41 get ye away.'']", "34. ''Come ye,'' 41 ''get ye away.'']"),
    ("''2. Cor. 5, 19. & 6, 1.''", "2. ''Cor.'' 5, 19. & 6, 1."),
    ("''(1. Cor. 7.)''", "(1. ''Cor.'' 7.)"),
    ("''1. Bi{{ls}}hop.''", "1. ''Bi{{ls}}hop.''"),
    ("''11, 40''", "11, 40"),
    ("''12,{{br}}15.''", "12,{{br}}15."),
    ("'''Pag.''' 8 ''1 Cor. 7.''", "'''Pag.''' 8 1 ''Cor.'' 7."),
    ("{{c|''The pedegree. 5 Wherevpon 13 and Peter.''}}", "{{c|''The pedegree.'' 5 ''Wherevpon'' 13 ''and Peter.''}}"),
])
def test_unitalic_digits(src, want):
    assert text.unitalic_digits(src) == want
    assert text.unitalic_digits(want) == want  # idempotent


@pytest.mark.parametrize('src, want', [
    ('<i>Luc. 3, 31.</i>', '<i>Luc.</i> 3, 31.'),
    ('<i>Mat. 14, 17. 15, 34.</i>', '<i>Mat.</i> 14, 17. 15, 34.'),
    ('<i>1 Cor. 7, 10.</i>', '1 <i>Cor.</i> 7, 10.'),
    ('<i>Aug. li. 2. c. 4.</i>', '<i>Aug. li.</i> 2. <i>c.</i> 4.'),
    ('<i>2. Cor. 5, 19. & 6, 1.</i>', '2. <i>Cor.</i> 5, 19. & 6, 1.'),
    ('<i>(1. Cor. 7.)</i>', '(1. <i>Cor.</i> 7.)'),
    ('<i>11, 40</i>', '11, 40'),
    ('<i>(ep. 65. & ep. 49 ad Cornel.)</i>', '<i>(ep.</i> 65. <i>& ep.</i> 49 <i>ad Cornel.)</i>'),
])
def test_unitalic_html_digits(src, want):
    assert text.unitalic_html_digits(src) == want
    assert text.unitalic_html_digits(want) == want  # idempotent


def test_old_names_alias():
    from rhemes import fidelity, generate, ladder, livecheck, triage, wikifetch, wikipost
    assert ladder.fold is text.fold_word and ladder.core is text.core
    assert triage.fold_char is text.fold_chars and triage.fold_key is text.fold_key
    assert generate.norm is text.wiki_word_key and generate.to_ls is text.ls_to_wiki
    assert generate.SENT is text.SENT and generate.DROPI is text.DROPI
    assert fidelity.plain is text.wiki_to_plain
    assert wikipost.norm is text.pagequality_bare
    assert wikifetch.norm is text.pagequality_blank_user and livecheck.norm_text is text.pagequality_blank_user
