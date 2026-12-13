import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from rhemes import ocrpages

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[1]
GEN = [str(HERE / 'rh.py'), 'generate']
needs_ocr = pytest.mark.skipif(not (ocrpages.TK.exists() and ocrpages.SCAN.exists()), reason='OCR not on this machine')


def run(book, first, out, *extra):
    r = subprocess.run([sys.executable, '-I', *GEN, str(REPO), book, str(first), str(out), *map(str, extra)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    return out


def test_import_has_no_side_effects(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop('rhemes.generate', None)
    from rhemes import generate  # noqa: F401
    assert list(tmp_path.iterdir()) == []
    assert callable(generate.main)


def test_load_books():
    from rhemes import generate
    b = generate.load_books(REPO)
    assert {k: b['mark'][k] for k in ('first', 'last', 'ornaments')} == {'first': 114, 'last': 160, 'ornaments': False}
    assert all(v['ornaments'] is False for k, v in b.items() if k != 'hebrews')


@needs_ocr
def test_ornaments_default_off(tmp_path):
    run('john', 244, tmp_path, 3)
    text = ''.join(p.read_text() for p in tmp_path.glob('*.wiki'))
    assert 'image=' not in text and '[[File:' not in text


@needs_ocr
def test_ornaments_flag_on(tmp_path):
    run('john', 244, tmp_path, 1, '--ornaments')
    assert '[[File:' in (tmp_path / '244.wiki').read_text()


@needs_ocr
def test_matthew_stops_at_last(tmp_path):
    run('matthew', 31, tmp_path)
    assert (tmp_path / '113.wiki').exists()
    assert not (tmp_path / '114.wiki').exists()


@needs_ocr
def test_john_argument_generates(tmp_path):
    run('john', 242, tmp_path, 3)
    a, b = (tmp_path / '242.wiki').read_text(), (tmp_path / '243.wiki').read_text()
    hws = re.search(r'\{\{hws\|((?:[^|{}]|\{\{ls\}\})*)\|((?:[^|{}]|\{\{ls\}\})*)', a)
    hwe = re.search(r'\{\{hwe\|((?:[^|{}]|\{\{ls\}\})*)\|((?:[^|{}]|\{\{ls\}\})*)', b)
    assert hws and hwe and hws.group(2) == hwe.group(2) == 'Pa{{ls}}{{ls}}ion'


def body_of(t):
    return re.match(r'^<noinclude>.*?</noinclude>(.*)<noinclude>(.*?)</noinclude>\n?$', t, re.S).groups()


def test_footer_markup_catchwords():
    from rhemes import generate
    assert generate.footer("''6. It is''") == "{{continues|6. ''It is''}}"
    assert generate.footer("''62. If") == "{{continues|62. ''If''}}"
    assert generate.footer("dominion,''", ital_carry=True) == "{{continues|''dominion,''}}"
    assert generate.footer("dominion,''") == "{{continues|''dominion,''}}"
    assert generate.footer("vvorke.'']", ital_carry=True) == "{{continues|''vvorke.'']}}"
    assert generate.footer("2'', Where", ital_carry=True) == "{{continues|2, Where}}"
    assert generate.footer("17''. Which", ital_carry=True) == "{{continues|17. Which}}"
    assert generate.footer('{{sc|the}}') == '{{continues|{{sc|the}}}}'
    assert generate.footer('') == ''


def test_end_body():
    from rhemes import generate
    assert generate.end_body('x', True) == 'x\n{{nop}}'
    assert generate.end_body('x', False) == 'x'


@pytest.fixture(scope='module')
def mark_pages(tmp_path_factory):
    if not (ocrpages.TK.exists() and ocrpages.SCAN.exists()):
        pytest.skip('OCR not on this machine')
    out = run('mark', 114, tmp_path_factory.mktemp('mark'))
    return {int(p.stem): p.read_text() for p in out.glob('*.wiki')}


def test_no_signature_or_rh_footer(mark_pages):
    foots = {n: body_of(t)[1] for n, t in mark_pages.items()}
    assert not [n for n, f in foots.items() if '{{rh' in f]
    assert foots[119] == '{{continues|ANNOT.}}\n{{sidenotes end}}'


def test_nop_only_on_paragraph_end(mark_pages):
    # chapter_pages: a section end label closes the body after the {{nop}}
    nob = lambda t: re.sub(r'<section [^>]*/>', '', body_of(t)[0])
    nops = [n for n, t in mark_pages.items() if nob(t).endswith('\n{{nop}}')]
    assert nops and 160 not in nops
    for n in nops:  # the next page opens a paragraph, so it does not start mid-sentence
        nxt = re.sub(r'^(\{\{MarginNote\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}\s*)+', '', nob(mark_pages[n + 1]))
        assert not re.match(r'[a-zſ]', nxt), (n, nxt[:40])
    assert sum(1 for t in mark_pages.values() if '{{nop}}' in t) == len(nops)


def test_hw_titles_plain(mark_pages):
    assert '{{hws|de|de{{ls}}ert.|title=desert.}}' in mark_pages[115]
    assert '{{hwe|{{ls}}ert.|de{{ls}}ert.|title=desert.}}' in mark_pages[116]


def fin(s, **kw):
    from rhemes import generate
    return generate.sc_wiki(generate.finish(s, **kw))


def test_caps_to_sc():
    assert fin('IESVS said') == '{{sc|Iesvs}} said'
    assert fin('{{MOUTER|THE GOSPEL vpon Munday.}}') == '{{MOUTER|{{sc|The gospel}} vpon Munday.}}'
    assert fin('{{MOUTER|MVNDAY.}}And') == '{{MOUTER|{{sc|Mvnday}}.}}And'
    assert fin('CHAP. XII. ANNOT.') == 'CHAP. XII. ANNOT.'
    assert fin('S. Peter and A man') == 'S. Peter and A man'
    assert 'ſ' not in fin('MESSIAS')  # owner 2026-11-21: no long-s inside small caps (capitals have none)


def test_dropcap_rest_all_caps():
    from rhemes import generate
    generate.BOOK = 'mark'
    assert fin('{{verse|chapter=1|verse=1}}THE beginning', dropcap=True, ch=1) == \
        '{{dropinitial|T|fl={{verse|chapter=1|verse=1}}}}HE beginning'
    assert fin('{{verse|chapter=12|verse=1}}AT that time', dropcap=True, ch=12).startswith(
        '{{dropinitial|A|fl={{verse|chapter=12|verse=1}}}}T that')
    assert fin('{{verse|chapter=2|verse=1}}And it', dropcap=True, ch=2) == \
        '{{dropinitial|A|fl={{verse|chapter=2|verse=1}}}}nd it'


def test_greek_lang():
    from rhemes import generate
    assert generate.greek_lang("''Μισθὸς.''") == "''{{lang|grc|Μισθὸς}}.''"
    assert generate.greek_lang('λατρεύσεις.') == '{{lang|grc|λατρεύσεις}}.'
    assert generate.greek_lang("''Μετανοεῖν. Μετάνοια.''") == "''{{lang|grc|Μετανοεῖν. Μετάνοια}}.''"
    assert generate.greek_lang('no greek here') == 'no greek here'


def test_hebrew_lang():
    from rhemes import generate
    assert generate.hebrew_lang("''חטאת''") == "''{{lang|he|חטאת}}''"
    assert generate.hebrew_lang('· מרן אתה') == '· {{lang|arc|מרן אתה}}'
    assert generate.hebrew_lang("''c אתא מרן''") == "''c {{lang|arc|אתא מרן}}''"
    assert generate.hebrew_lang('נפש <i>{{lang|grc|ψυχή}}</i> שאול') == '{{lang|he|נפש}} <i>{{lang|grc|ψυχή}}</i> {{lang|he|שאול}}'
    assert generate.hebrew_lang('הללויה אמן') == '{{lang|he|הללויה אמן}}'
    assert generate.hebrew_lang('no hebrew here') == 'no hebrew here'


def test_tidy_space():
    from rhemes import generate
    assert generate.tidy_space('them )') == 'them)'
    assert generate.tidy_space('erre , and') == 'erre, and'
    assert generate.tidy_space('( so') == '(so'
    assert generate.tidy_space('{{verse|chapter=1|verse=2}} And') == '{{verse|chapter=1|verse=2}} And'
    assert generate.tidy_space('end.\n\nNext') == 'end.\n\nNext'


def test_caps_abbreviations_stay():
    assert fin('SS. Peter and Paul') == 'SS. Peter and Paul'


def test_no_nested_sc(mark_pages):
    assert not [n for n, t in mark_pages.items() if '{{sc|{{sc|' in t]


def test_sc_marks_collapses_nested():
    from rhemes import generate
    assert generate.sc_wiki(generate.sc_marks('the <sc><sc>HOLY CROSSE</sc></sc>:')) == 'the {{sc|Holy crosse}}:'


def test_dropcap_rest_not_merged():
    from rhemes import generate
    generate.BOOK = 'matthew'
    assert fin('{{verse|chapter=2|verse=1}}WHEN IESVS', dropcap=True, ch=2).endswith('}}HEN {{sc|Iesvs}}')
    assert fin('{{verse|chapter=12|verse=1}}IESVS came', dropcap=True, ch=12).startswith('{{dropinitial|I|fl=')
    assert '}}ESVS came' in fin('{{verse|chapter=12|verse=1}}IESVS came', dropcap=True, ch=12)


def test_argument_dropcap_plain_caps():
    """All drop caps (verse 1 and Arguments alike) keep the rest of the opening word in plain caps."""
    from rhemes import generate
    generate.BOOK = 'james'
    assert fin('THE Epistle', dropcap=True) == '{{dropinitial|T}}HE Epistle'


def test_norm_keeps_small_caps_letters():
    from rhemes import generate
    assert generate.norm('{{dropinitial|A|fl={{verse|chapter=2|verse=1}}}}ND') == 'and'
    assert generate.norm('{{sc|Iesvs}},') == 'iesvs'


def test_chapter_opening_word_starts_its_page(mark_pages):
    tail = re.compile(r'\{\{dropinitial\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}[A-Z]+(?:\n\{\{nop\}\})?$')
    assert not [n for n, t in mark_pages.items() if tail.search(body_of(t)[0])]


def test_annotation_note_before_title():
    from rhemes import generate
    generate.BOOK = 'matthew'
    a = {'verse': 18, 'title': 'Thou art Peter.', 'text': 'Chriſt <mn>[1]</mn> foretold',
         'notes': [{'marker': 1, 'text': '<i>Cyril.</i>'}, {'text': 'PETER.', 'place': 'before'}]}
    out = generate.render_annotation(a, 16, 0)
    assert out.startswith("{{MOUTER|PETER.}}''18. Thou art Peter.'']")
    assert '{{MINNER|<i>Cyril.</i>}}' in out


def test_dropcap_verse_opens_a_paragraph():
    from rhemes import generate
    S = [{'kind': 'verse', 'text': 'end.'}, {'kind': 'verse', 'text': '{{dropinitial|A|fl={{verse|chapter=16|verse=1}}}}ND'}]
    assert generate.opens_para(S, 1, set())
    assert not generate.opens_para(S, 0, set())


def test_dropcap_after_margin_note_opens_a_paragraph():
    from rhemes import generate
    S = [{'kind': 'verse', 'text': '⟦mn:0⟧{{MOUTER|The Goſpel vpō the 19 Sunday.}}{{dropinitial|A|fl={{verse|chapter=22|verse=1}}}}ND'}]
    assert generate.opens_para(S, 0, set())


@needs_ocr
def test_john_argument_heading_centred(tmp_path):
    run('john', 242, tmp_path, 3)
    assert '{{c|{{larger|Who{{ls}}e excellencie' in (tmp_path / '243.wiki').read_text()


def test_tidy_space_collapses_double_spaces():
    from rhemes import generate
    assert generate.tidy_space("text=∷ ''Exod''.}}∷  {{verse|chapter=13|verse=18}} the") == \
        "text=∷ ''Exod''.}}∷ {{verse|chapter=13|verse=18}} the"
    assert generate.tidy_space('a\n\nb') == 'a\n\nb'


def test_rh_small_caps():
    from rhemes import generate
    f = generate.rh_small_caps
    assert f('{{rh|82|THE GOSPEL|CHA. VI.}}') == '{{rh|82|{{sc|the gospel}}|{{sc|Cha. VI.}}}}'
    assert f('{{rh|CHA. XXI.|ACCORDING TO S. MATTHEW.|83 HOLY weeke.}}') == \
        '{{rh|{{sc|Cha. XXI.}}|{{sc|according to s. matthew.}}|83 {{sc|Holy}} weeke.}}'
    assert f('{{rh|HOLY weeke. 82|THE GOSPEL|CHA. XXI.}}') == '{{rh|{{sc|Holy}} weeke. 82|{{sc|the gospel}}|{{sc|Cha. XXI.}}}}'
    assert f('{{rh|1||CHAP. I.}}') == '{{rh|1||{{sc|Chap. I.}}}}'
    assert f('{{rh|4||Mt. Mr. Lu. Io.}}') == '{{rh|4||Mt. Mr. Lu. Io.}}'
    assert f('{{rh|||12}}') == '{{rh|||12}}'
    done = '{{rh|82|{{sc|the gospel}}|{{sc|Cha. VI.}}}}'
    assert f(done) == done  # idempotent
    # 1609 Douai OT running titles capitalize the initial letter in small caps ("Nvmeri.")
    assert f('{{rh|380|NVMERI.|Sacrifices for}}', title_cap=True) == '{{rh|380|{{sc|Nvmeri.}}|Sacrifices for}}'
    assert f('{{rh|the same tribes.|NVMERI.|397}}', title_cap=True) == '{{rh|the same tribes.|{{sc|Nvmeri.}}|397}}'


def test_lemma_must_start_a_word():
    from rhemes import generate
    with pytest.raises(ValueError):
        generate.render_verse({'verse': 1, 'text': 'by faith, let vs haue peace', 'lemmas': [[11, 6, 1]]}, 5)


def test_book_without_running_writes_its_argument_then_names_the_key(tmp_path):
    """A new book's Argument needs no running heads: it is written, then the run stops on the missing key."""
    import json
    repo = tmp_path / 'repo'
    ws = repo / 'wikisource/1582-rhemes-nt'
    ws.mkdir(parents=True)
    acts = json.loads((REPO / 'wikisource/1582-rhemes-nt/books.json').read_text())['acts']
    del acts['running']
    (ws / 'books.json').write_text(json.dumps({'acts': acts}))
    (repo / 'static/data').mkdir(parents=True)
    (repo / 'static/data/odr-original').symlink_to(REPO / 'static/data/odr-original')
    out = tmp_path / 'out'
    r = subprocess.run([sys.executable, '-I', *GEN, str(repo), 'acts', str(acts['argument_page']), str(out)],
                       capture_output=True, text=True)
    assert r.returncode != 0
    assert "'running'" in r.stderr and 'Traceback' not in r.stderr
    assert (out / f"{acts['argument_page']}.wiki").exists()


def test_sidenotes_body():
    from rhemes import generate
    b = generate.sidenotes_body(
        "{{MOUTER|Lect.}}{{dropinitial|T|fl={{verse|chapter=1|verse=1}}}}HE of the {{MINNER|''Luc. 3.''}}* generation of Abraham and of Dauid the King. "
        "{{verse|chapter=1|verse=2}} name {{MOUTER|∷ a=b}}∷ {{sc|Iesvs}}.\n\n{{MINNER|''Gen. 1.''}}* And", 'left', 'right')
    assert b == ("{{outside R|Lect.}}{{verse|chapter=1|verse=1|align=float}}{{outside L|''Luc. 3.''}}{{dropinitial|T}}HE of the * generation of Abraham and of Dauid the King. "
                 "{{verse|chapter=1|verse=2|align=float}}† name {{sup|∷}} {{outside R|1=∷ a=b}} {{sc|Iesvs}}.\n\n<nowiki/>* {{outside L|''Gen. 1.''}} And")


def test_sidenotes_body_unmarked_verse():
    from rhemes import generate
    mid = "that they should take the aſcentes of the mountaynes, by which there might be way to Ieruſalem, and should keepe watch. "
    body = "way, {{verse|chapter=4|verse=6}} " + mid + "{{verse|chapter=4|verse=7}} And the"
    # Judith 4:6 has no † in the print (overrides.UNMARKED_VERSES); 4:7 has one; another book keeps both
    assert generate.sidenotes_body(body, 'left', 'right', book='judith') == (
        "way, {{verse|chapter=4|verse=6|align=float}}" + mid + "{{verse|chapter=4|verse=7|align=float}}† And the")
    assert generate.sidenotes_body(body, 'left', 'right', book='tobias').count('†') == 2


def test_sidenotes_body_dagger_stop():
    from rhemes import generate
    # 2 Par 7:5 and 14:3 (pp. 900, 911): the print sets "†." with the stop against the dagger
    mid = "and brake the ſtatues, and cut downe the groues, and al the altars of ſtrange ſeruice in the land. "
    body = "excelſes, {{verse|chapter=14|verse=3}} . " + mid + "{{verse|chapter=14|verse=4}} And he"
    assert generate.sidenotes_body(body, 'left', 'right', book='2-paralipomenon') == (
        "excelſes, {{verse|chapter=14|verse=3|align=float}}†. " + mid + "{{verse|chapter=14|verse=4|align=float}}† And he")


def test_merge_close_verses():
    from rhemes import generate
    # Short verse 1 beside drop cap merges 1 and 2 ("1, 2 OVR")
    b1 = generate.sidenotes_body(
        "{{dropinitial|O|fl={{verse|chapter=28|verse=1}}}}VR Lord also said to Moyses: "
        "{{verse|chapter=28|verse=2}}Command the children of Israel, and thou shalt say to them:", 'right', 'left')
    assert '{{verse|chapter=28|verse=1|align=float|notext=1, 2}}{{dropinitial|O}}VR' in b1
    assert '{{verse|chapter=28|verse=2|align=float|notext=}}† Command' in b1
    # Consecutive short verses in a paragraph merge ("15, 16" and 3-verse chain "16, 17, 18")
    b2 = generate.sidenotes_body(
        "Cades. {{verse|chapter=27|verse=15}}To whom Moyses answered: "
        "{{verse|chapter=27|verse=16}}Our Lord the God of the spirites of al flesh prouide a man,", 'right', 'left')
    assert '{{verse|chapter=27|verse=15|align=float|notext=15, 16}}† To whom' in b2
    assert '{{verse|chapter=27|verse=16|align=float|notext=}}† Our Lord' in b2
    b3 = generate.sidenotes_body(
        "{{verse|chapter=5|verse=16}}Alvvaies reioyce. "
        "{{verse|chapter=5|verse=17}}Pray vvithout intermission. "
        "{{verse|chapter=5|verse=18}}In al things giue thankes: for this is the vvil of God.", 'left', 'right')
    assert '{{verse|chapter=5|verse=16|align=float|notext=16, 17, 18}}† Alvvaies' in b3
    assert '{{verse|chapter=5|verse=17|align=float|notext=}}† Pray' in b3
    assert '{{verse|chapter=5|verse=18|align=float|notext=}}† In al' in b3


def test_margin_letter_suppresses_quad_and_superscripts():
    from rhemes import generate
    generate.BOOK = 'romans'
    v5 = {
        'verse': 5,
        'text': 'Apoſtleſhip c <na>[1]</na><na>[2]</na> for faith <na>[3]</na> in al',
        'notes': [
            {'label': '1', 'text': 'c Faith muſt not', 'kind': 'gloss'},
            {'label': '2', 'text': '<i>c εἰς ὑπακοὴν</i>.', 'kind': 'word'},
            {'label': '3', 'text': 'S. Auguſtine', 'kind': 'gloss'},
        ],
    }
    out = generate.render_verse(v5, 1)
    assert f'Apoſtleſhip {generate.SUP0}c{generate.SUP1} ' in out
    assert '∷ c Faith' not in out and '∷ <i>c' not in out
    assert '{{MOUTER|c Faith muſt not}}' in out
    assert '{{MINNER|<i>c εἰς ὑπακοὴν</i>.}}' in out
    assert '{{MOUTER|∷ S. Auguſtine}}∷ ' in out
    # kind == 'word' notes default to MINNER across any book (not just INNER_NOTES overrides)
    generate.BOOK = 'ephesians'
    v_word = {
        'verse': 9,
        'text': 'hidden c <na>[1]</na><na>[2]</na> from vvorldes',
        'notes': [
            {'label': '1', 'text': 'c That is, for euer', 'kind': 'gloss'},
            {'label': '2', 'text': '<i>c ἀπὸ τῶν αἰώνων</i>', 'kind': 'word'},
        ],
    }
    out_word = generate.render_verse(v_word, 3)
    assert '{{MOUTER|c That is, for euer}}' in out_word
    assert '{{MINNER|<i>c ἀπὸ τῶν αἰώνων</i>}}' in out_word
    # English indefinite article 'a' before a gloss <na> is NOT superscripted and keeps ∷
    v_art = {
        'verse': 41,
        'text': 'receiueth a <na>[1]</na> iuſt man',
        'notes': [{'label': '1', 'text': 'The reward', 'kind': 'gloss'}],
    }
    out_art = generate.render_verse(v_art, 10)
    assert f'{generate.SUP0}a{generate.SUP1}' not in out_art
    assert '{{MOUTER|∷ The reward}}∷ ' in out_art
    # Macron words with b/c/d adjacent to ō/ā/ē/ū must NEVER be split into superscript margin letters
    v_macron = {
        'verse': 24,
        'text': 'cōmaunded bōdmen at thy right hād to apprehēd the ſecōd and foūd them cōmunication',
        'notes': [],
    }
    out_macron = generate.render_verse(v_macron, 1)
    assert generate.SUP0 not in out_macron and generate.SUP1 not in out_macron


def test_split_words_have_no_trailing_hyphen():
    from rhemes import overrides
    bad = [k for k, v in overrides.SPLIT_WORDS.items() if v[0].endswith('-')]
    assert not bad, f'SPLIT_WORDS part 1 must not end with "-": {bad}'


def test_backmatter_refuses_to_overwrite_frozen_pages(capsys):
    from rhemes import backmatter, paths
    assert backmatter.main(['--out', str(paths.PAGES)]) == 2
    assert 'REFUSED' in capsys.readouterr().err


def test_sidenotes_drop_opening():
    from rhemes import generate
    # verse 1 leaves the drop initial for the margin; a left note beside the initial goes before it
    b = generate.sidenotes_body("{{MOUTER|Lect.}}{{dropinitial|T|fl={{verse|chapter=1|verse=1}}}}HE of the "
                                "{{MINNER|''Luc. 3.''}}* generation. " + 'x ' * 100 + "{{MINNER|''Late.''}}* y\n\nz", 'left', 'right')
    assert b.startswith("{{outside R|Lect.}}{{verse|chapter=1|verse=1|align=float}}{{outside L|''Luc. 3.''}}"
                        "{{dropinitial|T}}HE of the * generation. x ")
    assert "x * {{outside L|''Late.''}} y\n\nz" in b  # far from the initial: stays by its anchor
    # two left notes beside the initial: one {{outside L}}, so the initial is not pushed below the second
    b = generate.sidenotes_body("{{dropinitial|I|fl={{verse|chapter=1|verse=1}}}}N {{MINNER|''Act.'' 14.}}"
                                "{{MINNER|''Psal.'' 32.}}the beginning\n\nz", 'left', 'right')
    assert b.startswith("{{verse|chapter=1|verse=1|align=float}}{{outside L|''Act.'' 14.{{br}}''Psal.'' 32.}}"
                        "{{dropinitial|I}}N ")


def test_split_margin_note():
    from rhemes import generate
    body = "text {{outside R|∷ Chri{{ls}}t {{ls}}hal be glorified, that is, by the great honour.}} end"
    updated, rem = generate.split_margin_note(body, 'that is, by the')
    assert updated == ("text {{outside R|∷ Chri{{ls}}t {{ls}}hal be glorified, that is, by the "
                       "<includeonly>great honour.</includeonly>}} end")
    assert rem == "great honour."

    body_hw = "text {{outside L|Peter beareth the per{{ls}}on of al.}} end"
    updated_hw, rem_hw = generate.split_margin_note(body_hw, ('Peter beareth the ', ('per', 'ſon', 'perſon')))
    assert updated_hw == ("text {{outside L|Peter beareth the {{hws|per|per{{ls}}on|title=person}}"
                          "<includeonly>{{hwe|{{ls}}on|per{{ls}}on|title=person}} of al.</includeonly>}} end")
    assert rem_hw == "{{hwe|{{ls}}on|per{{ls}}on|title=person}} of al."


def test_join_carried_note(tmp_path):
    """A note the data keeps as two notes is joined for transclusion; each Page: looks the same."""
    from rhemes import generate, text
    head, foot = '<noinclude><pagequality level="1" user="" />{{sidenotes begin}}</noinclude>', '<noinclude>{{sidenotes end}}</noinclude>\n'
    p0 = head + 'a {{outside R|∷ Such be heretikes, or that}} b {{outside R|x.}} c' + foot
    p1 = head + '{{sup|‖}} {{outside L|refu{{ls}}e to obey (a=b).}}for the body' + foot
    (tmp_path / '721.wiki').write_text(p0)
    (tmp_path / '722.wiki').write_text(p1)
    generate.join_carried_note(tmp_path, 722, 'or that')
    q0, q1 = (tmp_path / '721.wiki').read_text(), (tmp_path / '722.wiki').read_text()
    assert '{{outside R|1=∷ Such be heretikes, or that <includeonly>refu{{ls}}e to obey (a=b).</includeonly>}}' in q0
    assert '<noinclude>{{outside L|refu{{ls}}e to obey (a=b).}}</noinclude>for the body' in q1
    assert text.page_view(q1) == p1
    assert text.page_view(q0) == p0.replace('|∷', '|1=∷').replace('or that}}', 'or that }}')
    generate.join_carried_note(tmp_path, 722, 'or that')  # idempotent
    assert (tmp_path / '722.wiki').read_text() == q1


def test_render_two_cols():
    from rhemes import generate
    src = '<col-left>1 Left one. 2 Left two</col-left>. <col-right>1 Right one. 2 Right two</col-right>. After'
    out = generate.render_two_cols(src)
    assert '<col-left>' not in out and '<col-right>' not in out
    assert "{| style='border-collapse: collapse; border: none; width: 100%;'" in out
    assert '1 Left one.' in out and '2 Left two.' in out
    assert '1 Right one.' in out and '2 Right two.' in out
    assert out.endswith('|}\n\nAfter')


def test_generate_has_no_global_statement():
    import ast
    from rhemes import generate
    tree = ast.parse(Path(generate.__file__).read_text(encoding='utf-8'))
    globals_found = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Global)]
    assert globals_found == [], f'unexpected global statements in generate.py at lines {globals_found}'


@needs_ocr
def test_generate_in_process_twice_does_not_leak_markdiff(tmp_path):
    from rhemes import generate
    out1, out2 = tmp_path / 'run1', tmp_path / 'run2'
    generate.main([str(REPO), 'philemon', '628', str(out1)])
    generate.main([str(REPO), 'philemon', '628', str(out2)])
    assert (out1 / 'markdiff.json').read_text() == (out2 / 'markdiff.json').read_text()
    assert (out1 / 'report.txt').read_text() == (out2 / 'report.txt').read_text()
    assert (out1 / '628.wiki').read_text() == (out2 / '628.wiki').read_text()


def test_to_roman_ot_chapters():
    from rhemes import generate
    assert generate.to_roman(4) == 'IIII'
    assert generate.to_roman(28) == 'XXVIII'
    assert generate.to_roman(40) == 'XL'
    assert generate.to_roman(50) == 'L'
    assert generate.to_roman(66) == 'LXVI'
    assert generate.to_roman(150) == 'CL'


def test_ot_parenthesized_na_and_unstarred_refs():
    from rhemes import generate, volume
    run = generate.BookRun(book='genesis', vol=volume.Volume(unstarred_refs=True))
    v = {
        'verse': 22,
        'text': '<cr>[1]</cr> God called <na>(b)</na> Heauen and <na>(c)[1]</na> built.',
        'cross_refs': [{'text': 'Act. 14, 15.'}],
        'notes': [
            {'label': 'b', 'text': 'Likewiſe heauen', 'kind': 'gloss'},
            {'label': 'c', 'text': 'As we ſay brick', 'kind': 'gloss'},
            {'label': '1', 'text': 'Mat. 19, 5.', 'kind': 'gloss'},
        ],
    }
    out = generate.render_verse(v, 2, run=run)
    assert '<na>' not in out and generate.SUP0 not in out
    assert "{{MINNER|''Act. 14, 15.''}}" in out and '* ' not in out
    assert '{{MOUTER|∷ Likewiſe heauen}}∷ ' in out
    assert '{{MOUTER|∷ As we ſay brick}}∷ ' in out
    assert "{{MINNER|''Mat. 19, 5.''}}" in out


def test_chapter_head_has_anchor():
    from rhemes import generate
    assert generate.chapter_head(2) == '{{c|{{larger|{{sc|{{Chapter|2|Chap. II.}}}}}}}}'


@needs_ocr
def test_annotation_head_has_no_anchor(mark_pages):
    # a second chapter_N id under ANNOTATIONS would make the header links jump to the notes
    for t in mark_pages.values():
        for m in re.finditer(r'A N N O T A T I O N S\}\}\}\} \{\{c\|\{\{sc\|([^{}]*)', t):
            assert not m.group(1).startswith('{{Chapter'), m.group(0)
        assert '{{c|{{sc|{{Chapter|' not in t
    assert sum(t.count('{{Chapter|') for t in mark_pages.values()) == 16


def test_chapter_anchor_number_not_print_text():
    from rhemes import text
    assert text.wiki_to_plain('{{c|{{larger|{{sc|{{Chapter|2|Chap. II.}}}}}}}}').split() == ['Chap.', 'II.']


def test_section_split():
    from rhemes import generate
    assert generate.section_split('ruth', '1-kings') == '<section end="ruth" /><section begin="1-kings" />'


def test_wrap_sections_shared_page():
    from rhemes import generate
    body = 'tail of 1 Cor<section end="1-corinthians" /><section begin="2-corinthians" />Argument'
    assert generate.wrap_sections(body) == ('<section begin="1-corinthians" />tail of 1 Cor'
        '<section end="1-corinthians" /><section begin="2-corinthians" />Argument<section end="2-corinthians" />')


def test_wrap_sections_plain_page_unchanged():
    from rhemes import generate
    assert generate.wrap_sections('just text') == 'just text'


def test_next_in_stream():
    from rhemes import generate
    assert generate.next_in_stream('1-john') == '2-john'
    assert generate.next_in_stream('2-john') == '3-john'
    assert generate.next_in_stream('tobias') == 'judith'
    assert generate.next_in_stream('ruth') == '1-kings'
    assert generate.next_in_stream('matthew') is None


def test_chapter_sections_label_each_chapter():
    """chapter_pages: the sentinel before a chapter heading becomes "<book>-ch<N>", the labels follow one another
    from the one open at the top of the page, and a chapter that opens the page leaves no empty section."""
    from rhemes.generate import CHSEC, chapter_sections
    head = lambda n: CHSEC + '{{MOUTER|side}}{{c|{{larger|{{sc|{{Chapter|' + str(n) + '|Chap. X.}}}}}}}}'
    body, cur = chapter_sections('end of one\n' + head(2) + '\ntwo', 'bk-ch1', 'bk')
    assert body == ('<section begin="bk-ch1" />end of one\n<section end="bk-ch1" /><section begin="bk-ch2" />'
                    + head(2)[1:] + '\ntwo<section end="bk-ch2" />')
    assert cur == 'bk-ch2'
    body, cur = chapter_sections(head(3) + '\nthree', 'bk-ch2', 'bk')
    assert body.startswith('<section begin="bk-ch3" />{{MOUTER') and cur == 'bk-ch3'
    assert chapter_sections('no heading', 'bk-ch3', 'bk') == ('no heading', 'bk-ch3')
    with pytest.raises(ValueError):
        chapter_sections(CHSEC + 'no anchor', 'bk-ch3', 'bk')


def test_chapter_sections_label_an_essay_between_chapters():
    """An essay printed before chapter N opens "<book>-essay<N>", closing the chapter before it."""
    from rhemes.generate import ESSAY, chapter_sections
    body, cur = chapter_sections('end of seven\n\n' + ESSAY + '{{c|ESSAY}}\ntext', 'bk-ch7', 'bk')
    assert body == ('<section begin="bk-ch7" />end of seven\n\n<section end="bk-ch7" /><section begin="bk-essay8" />'
                    '{{c|ESSAY}}\ntext<section end="bk-essay8" />')
    assert cur == 'bk-essay8'
    with pytest.raises(ValueError):
        chapter_sections(ESSAY + 'x', 'bk-intro', 'bk')


def test_chapter_shared_page_labels_both_books():
    """chapter_pages on a book whose last page carries the next book's Argument: our part keeps the chapter
    open at its top, the next book's part its own key, so each transclusion cuts at its own label."""
    from rhemes.generate import CHSEC, SEC, chapter_shared_page
    head = lambda n: CHSEC + '{{c|{{larger|{{sc|{{Chapter|' + str(n) + '|Chap. X.}}}}}}}}'
    body, cur = chapter_shared_page('tail of cha 21' + SEC + "Ruth's Argument", 'judges-ch21', 'judges', 'ruth')
    assert body == ('<section begin="judges-ch21" />tail of cha 21<section end="judges-ch21" />'
                    '<section begin="ruth" />Ruth\'s Argument<section end="ruth" />')
    assert cur == 'judges-ch21'
    # a chapter heading on that page closes the chapter before it at the heading, then the page end
    body, cur = chapter_shared_page('tail of 20' + head(21) + '\ntail of 21' + SEC + "Ruth's Argument",
                                    'judges-ch20', 'judges', 'ruth')
    assert body.startswith('<section begin="judges-ch20" />tail of 20'
                           '<section end="judges-ch20" /><section begin="judges-ch21" />')
    assert body.endswith('<section end="judges-ch21" /><section begin="ruth" />'
                         "Ruth's Argument<section end=\"ruth\" />")
    assert cur == 'judges-ch21'


def test_lemma_on_the_drop_word_goes_after_it():
    """1609 Gen 1:1: a lemma at the start of a chapter's verse 1 is marked after the drop-initial word
    ("IN ‖ The beginning"), not before the verse (owner 2026-11-30)."""
    from rhemes import generate, volume
    v = {'verse': 1, 'text': 'IN THE beginning God created', 'lemmas': [[0, 13, 1]]}
    run = generate.BookRun(book='genesis', vol=volume.Volume(drop_word_sc=True))
    assert generate.render_verse(v, 1, run=run).endswith('IN ‖ THE beginning God created')
    other = generate.render_verse({**v, 'verse': 2}, 1, run=run)  # not a chapter opening: the mark stays first
    assert other.endswith('} ‖ IN THE beginning God created')


def test_unanchored_note_follows_its_word():
    """A note with no anchor floats on its word's line in the reader's column: it goes after the word
    (owner 2026-11-30, Gen p. 23 "2." beside "Secondly"); anchored notes and italic runs are left alone."""
    from rhemes import generate
    f = generate._note_after_word
    assert f('Gospel. {{outside R|2.}}Secondly holie') == 'Gospel. Secondly{{outside R|2.}} holie'
    assert f('† {{outside L|a}}al{{ls}}o {{ls}}aid') == '† al{{ls}}o{{outside L|a}} {{ls}}aid'
    for keep in ('the * {{outside L|b}} generation', 'and {{sup|∷}} {{outside R|∷ x}} they',
                 "x {{outside R|a}}''or b''", "x {{outside R|a}}God'' b", 'Melchi{{ls}}edech {{outside R|a}}, whom',
                 '{{outside L|a}}{{dropinitial|I}}N', 'x {{outside R|a}}word{{sup|c}} b'):
        assert f(keep) == keep
    body = 'Gospel. {{MOUTER|2.}}Secondly'
    assert generate.sidenotes_body(body, 'left', 'right') == 'Gospel. {{outside R|2.}}Secondly'
    assert generate.sidenotes_body(body, 'left', 'right', notes_after_word=True) == 'Gospel. Secondly{{outside R|2.}}'


def test_force_merge_overlapping_verse_numbers(monkeypatch):
    from rhemes import generate
    # Matt 5:4 is longer than MERGE_VERSE_CHARS, yet 4 and 5 share a line of the main-namespace column
    v4 = "Bleſſed are the meeke: for they ſhal poſſeſſe the land. "
    body = "{{verse|chapter=5|verse=4}} " + v4 + "{{verse|chapter=5|verse=5}} Bleſſed are they that mourne"
    monkeypatch.setattr(generate, 'FORCE_MERGE', set())
    plain = generate.sidenotes_body(body, 'left', 'right', book='matthew')
    assert '|notext=' not in plain
    monkeypatch.setattr(generate, 'FORCE_MERGE', {('matthew', 5, 4)})
    merged = generate.sidenotes_body(body, 'left', 'right', book='matthew')
    assert '{{verse|chapter=5|verse=4|align=float|notext=4, 5}}' in merged
    assert '{{verse|chapter=5|verse=5|align=float|notext=}}' in merged


def test_argument_letters_sup_and_note_lines():
    from rhemes.generate import argument_letters
    intro = {'text': 'the b ſonne of Zebedee, a whom he loued',
             'notes': [{'marker': '◦', 'text': 'Hier. in Catal. a Io. 21, 20. b Mat. 4, 21.'}]}
    out = argument_letters(intro, ('b ſonne of', 'a whom he'))
    assert out['text'] == 'the <sup>b</sup> ſonne of Zebedee, <sup>a</sup> whom he loued'
    assert out['notes'][0]['text'] == 'Hier. in Catal.{{br}}a Io. 21, 20.{{br}}b Mat. 4, 21.'
    assert intro['text'].startswith('the b ')  # the data is not changed


def test_cross_page_merge(tmp_path):
    """Verse v ends p. 1 and v+1 opens p. 2: each Page: keeps its number; transcluded, v+1 reads "v, v+1"."""
    from rhemes.generate import cross_page_merge
    from rhemes import text
    (tmp_path / '1.wiki').write_text('<noinclude>h</noinclude>a {{verse|chapter=12|verse=2|align=float}}† b<noinclude>f</noinclude>')
    (tmp_path / '2.wiki').write_text('<noinclude>h</noinclude>c {{verse|chapter=12|verse=3|align=float|notext=3, 4}}† d<noinclude>f</noinclude>')
    cross_page_merge(tmp_path, range(1, 2), 12, 2)
    a, b = (tmp_path / '1.wiki').read_text(), (tmp_path / '2.wiki').read_text()
    assert '{{verse|chapter=12|verse=2|align=float<includeonly>|notext=</includeonly>}}' in a
    assert '{{verse|chapter=12|verse=3|align=float|notext=<includeonly>2, </includeonly>3, 4}}' in b
    assert '{{verse|chapter=12|verse=3|align=float|notext=3, 4}}' in text.page_view(b)
    with pytest.raises(ValueError):
        cross_page_merge(tmp_path, range(1, 2), 9, 9)


def test_unrendered_notes_and_citations_are_reported():
    """A note or citation with no <na>/<cr> in the verse text is listed, never dropped silently (commit 758345f9)."""
    from rhemes import generate
    generate.UNRENDERED.clear()
    v = {'verse': 41, 'text': 'confirming the Churches: <na>[1]</na> commaunding them',
         'notes': [{'label': '1', 'text': 'Not only', 'kind': 'gloss'}, {'label': '2', 'text': 'Lost gloss', 'kind': 'gloss'}],
         'cross_refs': [{'text': 'Luc. 10, 11.'}, {'text': 'Act. 16, 4.', 'source': 'sancta'}]}
    generate.render_verse(v, 15)
    found = {(k[3], k[4]): t for k, t in generate.UNRENDERED.items()}
    assert found == {('note', '2'): 'Lost gloss', ('cross_ref', '1'): 'Luc. 10, 11.'}
    # combined OT tags count as anchored, and a blank citation needs no marker
    assert generate.unrendered_marks({}, 'x <na>(a)[1]</na> y', [{'text': ' '}],
                                     {'a': {'text': 'g'}, '1': {'text': 'Gen. 1.'}}) == []
    generate.UNRENDERED.clear()


def _toks(*texts):
    from rhemes import generate
    return [t for x in texts for t in generate.tokens_of(x)]


def test_opening_cut_matches_words_once():
    from rhemes import generate
    T = _toks('THE PROPHECIE OF AMOS.', 'graces in his Church.', 'In the reigne of Iozias')
    assert generate.opening_cut(T, 'graces in his Church.') == 8
    with pytest.raises(ValueError):
        generate.opening_cut(T, 'not there')


def test_opening_cut_ends_a_one_template_summary():
    from rhemes import generate
    T = _toks("{{c|class=dro-summary|1=''is caſt into the ſea, 15. and it is caulme.''}}", 'AND the word')
    assert generate.opening_cut(T, 'and it is caulme.') == 1


def test_split_opening_moves_the_chapter_sentinel_to_the_heading():
    # the title (with chapter 1's label sentinel) ends the previous book's page, the heading opens the next page
    from rhemes import generate
    C = generate.CHSEC
    T = _toks(C + '{{c|{{x-larger|THE PROPHECIE OF AMOS.}}}}', 'Amos a herdſman.', '{{c|{{larger|{{Chapter|1|Chap. I.}}}}}}', 'In the reigne')
    head, rest = generate.split_opening(T, 'a herdſman.', 'test')
    assert not any(C in t['text'] for t in head)
    assert rest[0]['text'].startswith(C + '{{c|{{larger|{{Chapter|1|')
    assert C in T[0]['text']  # the input is not changed


def test_split_opening_keeps_the_sentinel_with_its_heading():
    from rhemes import generate
    C = generate.CHSEC
    T = _toks(C + '{{c|{{x-larger|THE SECOND BOOKE}}}}', '{{c|{{larger|{{Chapter|1|Chap. I.}}}}}}', 'The Iewes in Ieruſalem write')
    head, rest = generate.split_opening(T, 'The Iewes in', 'test')
    assert C in head[0]['text'] and not any(C in t['text'] for t in rest)


def test_carry_chapter_sentinels_moves_the_sentinel_to_the_next_page_heading():
    # Osee p. 810: the title and its summary end the page, CHAP. I opens p. 811
    from rhemes import generate
    C = generate.CHSEC
    S = _toks('Argument end.', C + '{{c|{{x-larger|THE PROPHECIE OF OSEE.}}}}', 'Oſee prophecied',
              '{{c|{{larger|{{Chapter|1|Chap. I.}}}}}}', 'The word')
    h = next(i for i, t in enumerate(S) if '{{Chapter|' in t['text'])
    generate.carry_chapter_sentinels(S, [0, h])
    assert not any(C in t['text'] for t in S[:h])
    assert S[h]['text'].startswith(C + '{{c|{{larger|{{Chapter|1|')


def test_carry_chapter_sentinels_leaves_a_heading_on_the_same_page():
    from rhemes import generate
    C = generate.CHSEC
    S = _toks(C + '{{c|{{x-larger|THE PROPHECIE OF AMOS.}}}}', '{{c|{{larger|{{Chapter|1|Chap. I.}}}}}}', 'In the reigne', 'next page')
    generate.carry_chapter_sentinels(S, [0, len(S) - 2])
    assert S[0]['text'].startswith(C) and not any(C in t['text'] for t in S[1:])
