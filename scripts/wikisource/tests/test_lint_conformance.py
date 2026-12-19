"""§4.7 Wikisource conformance codes in lint.py, on tiny fixture pages."""
from rhemes import lint

PAGE = '<noinclude><pagequality level="{lvl}" user="{user}" />{{{{rh|1|X|Y}}}}</noinclude>{body}<noinclude>{foot}</noinclude>\n'


def codes(tmp_path, *pages, foot='', lvl='1', user=''):
    for k, body in enumerate(pages, 1):
        f = foot if isinstance(foot, str) else foot[k - 1]
        (tmp_path / f'{k}.wiki').write_text(PAGE.format(body=body, foot=f, lvl=lvl, user=user))
    return {c for c, n, m in lint.lint(tmp_path)}


def test_w_catchword(tmp_path):
    assert 'W-catchword' in codes(tmp_path, 'text', foot='{{rh|||And}}')
    assert 'W-catchword' not in codes(tmp_path, 'text', foot='{{continues|And}}')


def test_w_signature(tmp_path):
    assert 'W-signature' in codes(tmp_path, 'text', foot='{{rh||K ij|}}')
    assert 'W-signature' not in codes(tmp_path, 'text', foot='{{continues|And}}')
    assert 'W-signature' in codes(tmp_path, 'text', foot='{{rh||Ccc ij|And}}')
    assert 'W-signature' in codes(tmp_path, 'text', foot='{{rh||Bbb|}}')
    assert 'W-signature' not in codes(tmp_path, 'text', foot='{{rh||God|}}')
    assert 'W-signature' in codes(tmp_path, 'text', foot='{{rh|Nn ij||}}')
    assert 'W-signature' not in codes(tmp_path, 'text', foot='{{rh|||A}}')


def test_e_hw_title(tmp_path):
    assert 'E-hw-title' in codes(tmp_path, 'a {{hws|de|deſert.}}')
    assert 'E-hw-title' in codes(tmp_path, 'a {{hws|de|de{{ls}}ert.|title=de{{ls}}ert.}}')
    assert 'E-hw-title' in codes(tmp_path, "a {{hws|de|desert.|title=''desert.''}}")
    assert 'E-hw-title' in codes(tmp_path, 'a {{hws|forgi-|forgiuen|title=forgiuen}}')
    assert 'E-hw-title' not in codes(tmp_path, 'a {{hws|de|de{{ls}}ert.|title=desert.}}')


def test_e_margin_sup_word_split(tmp_path):
    assert 'E-margin' in codes(tmp_path, 'our Lord {{sup|c}}ōmaunded him')
    assert 'E-margin' in codes(tmp_path, 'right hā{{sup|d}}, and one')
    assert 'E-margin' not in codes(tmp_path, 'Apo{{ls}}tle{{ls}}hip {{sup|c}} for faith')
    assert 'E-margin' not in codes(tmp_path, 'the 2{{sup|d}} chapter')


def test_w_nop(tmp_path):
    assert 'W-nop' in codes(tmp_path, 'ends a paragraph.', '{{c|CHAP. II.}}\n\ntext')
    assert 'W-nop' not in codes(tmp_path, 'ends a paragraph.\n{{nop}}', '{{c|CHAP. II.}}\n\ntext')
    assert 'W-nop' not in codes(tmp_path, 'runs on', 'into the next page')
    assert 'W-nop' in codes(tmp_path, 'end.', '{{MarginNote|margin=left|margin-width=65|text=x}}{{dropinitial|T}}HE')


def test_lint_ok_drops_only_the_scan_checked_warning(tmp_path):
    import json
    pages = tmp_path / 'pages'
    pages.mkdir()
    for k, body in enumerate(['the tribe of Benjamin, and Iuda', 'the tribe of Benjamin, and Ioel'], 1):
        (pages / f'{k}.wiki').write_text(PAGE.format(body=body, foot='', lvl='1', user=''))
    # page 1's Benjamin was read on the scan; page 2's was not, and an error is never dropped
    (tmp_path / 'volume.json').write_text(json.dumps({'lint_ok': {'W-modern-j': {'1': 'Benjamin'}}}))
    got = {(c, n) for c, n, m in lint.lint(pages)}
    assert ('W-modern-j', 1) not in got and ('W-modern-j', 2) in got


def test_e_tpl_italic(tmp_path):
    assert 'E-tpl-italic' in codes(tmp_path, "''open {{sc|''x''}} close''")
    assert 'E-tpl-italic' in codes(tmp_path, "''open {{MarginNote|margin=left|margin-width=65|text=x}} close''")
    assert 'E-tpl-italic' not in codes(tmp_path, "''open'' {{sc|''x''}} ''close''")
    assert 'E-tpl-italic' not in codes(tmp_path, "''open {{ls}} close''")


def test_e_foot_ital(tmp_path):
    assert 'E-foot-ital' in codes(tmp_path, 'text', foot="{{continues|''6. It}}")
    assert 'E-foot-ital' not in codes(tmp_path, 'text', foot="{{continues|''6. It''}}")
    assert 'E-foot-ital' in codes(tmp_path, 'text', foot="{{continues|dominion,''''}}")
    assert 'E-foot-ital' not in codes(tmp_path, 'text', foot="{{continues|''dominion,''}}")


def test_e_tag_forbids_leaked_data_tags(tmp_path):
    assert 'E-tag' in codes(tmp_path, 'the <{{sc|sc}}>HOLY</sc> cross')
    assert 'E-tag' in codes(tmp_path, '<col-left>1 Two</col-left>')


def test_e_tag_allows_a_balanced_classed_div(tmp_path):
    """A frozen page may wrap a paragraph in a classed div defined in the volume stylesheet (p. 402);
    the wrapper has to be balanced and carry the dro- class, or it is still a stray tag."""
    assert 'E-tag' not in codes(tmp_path, '<div class="dro-noindent">\ntext\n</div>')
    assert 'E-tag' in codes(tmp_path, '<div class="dro-noindent">\ntext')
    assert 'E-tag' in codes(tmp_path, '<div class="plain">text</div>')
    assert 'E-tag' in codes(tmp_path, '</div>')


def test_w_linebreak(tmp_path):
    assert 'W-linebreak' in codes(tmp_path, 'a line\nnext line')
    assert 'W-linebreak' not in codes(tmp_path, '{{c|A}}\n{{c|B}}')
    assert 'W-linebreak' not in codes(tmp_path, 'para one\n\npara two\n{{nop}}')


def test_e_status(tmp_path):
    assert 'E-status' in codes(tmp_path, 'text', lvl='3')
    assert 'E-status' not in codes(tmp_path, 'text', lvl='3', user='Beardo')
    assert 'E-status' not in codes(tmp_path, 'text', lvl='1')


def test_w_header_footer_optional(tmp_path):
    assert 'W-header' not in codes(tmp_path, 'text', foot='')


def test_w_linebreak_exempts_verse_and_open_templates(tmp_path):
    assert 'W-linebreak' not in codes(tmp_path, ":''Hic nempe iam regnant duo''\n:''Apostolorum principes:''")
    assert 'W-linebreak' not in codes(tmp_path, '{{center|\nPsal. 118.\nThat is,\n}}')


def test_w_nop_exempts_table_end(tmp_path):
    assert 'W-nop' not in codes(tmp_path, "{|\n| cell\n|}", "\n{| style='x'\n| more\n|}")


def test_w_nop_not_before_a_new_book_or_argument(tmp_path):
    assert 'W-nop' not in codes(tmp_path, 'end of the gospel.', '{{c|{{x-larger|THE ARGVMENT OF}}}}\n\ntext')
    assert 'W-nop' not in codes(tmp_path, 'end of the argument.', '{{c|{{xx-larger|THE HOLY GOSPEL}}}}\n\ntext')


def test_w_nop_not_before_a_new_section_but_before_a_chapter(tmp_path):
    assert 'W-nop' not in codes(tmp_path, 'end of Iohn.', '{{c|{{larger|THE SVMME, AND THE ORDER}}}}\n\ntext')
    assert 'W-nop' in codes(tmp_path, 'end of chapter.', '{{c|{{larger|{{sc|Chap. II.}}}}}}\n\ntext')


def test_margin_note_with_only_greek_is_not_empty(tmp_path):
    assert 'E-margin' not in codes(tmp_path, 'a {{MarginNote|margin=left|margin-width=65|text={{lang|grc|Προσετίθει}}}}b')
    assert 'E-margin' in codes(tmp_path, 'a {{MarginNote|margin=left|margin-width=65|text={{nop}}}}b')


def test_w_nop_italic_continuation_is_not_an_annotation_head(tmp_path):
    assert 'W-nop' not in codes(tmp_path, "and ''in epiſto.'' 85 ''ad Euagrium''.", "2, Where he checketh")
    assert 'W-nop' in codes(tmp_path, 'the end.', "12. ''Then.''] text")
    assert 'W-nop' in codes(tmp_path, 'the end.', "''12. Then.''] text")


def test_e_ital_forbids_numerals(tmp_path):
    assert 'E-ital' in codes(tmp_path, "''Luc. 3, 31.''")
    assert 'E-ital' in codes(tmp_path, "text", foot="{{continues|''6. It''}}")
    assert 'E-ital' not in codes(tmp_path, "''Luc.'' 3, 31. and 12. ''Then.'']", foot="{{continues|6. ''It''}}")
    assert 'E-ital' not in codes(tmp_path, "'''Pag.''' 8")


def test_w_nop_not_before_a_small_caps_section_title(tmp_path):
    assert 'W-nop' not in codes(tmp_path, 'end.', '{{c|{{larger|{{sc|The Svmme of the Actes}}}}}}\n\ntext')


def test_e_lemma_split(tmp_path):
    # a lemma offset off by a letter puts the ‖ inside a word (Romans p421 'l{{sup|‖}} et vs')
    assert 'E-lemma-split' in codes(tmp_path, 'faith, l{{sup|‖}} et vs haue peace')
    assert 'E-lemma-split' in codes(tmp_path, 'as b{{sup|‖}} y one man')
    assert 'E-lemma-split' not in codes(tmp_path, 'faith, {{sup|‖}} let vs haue peace')
    assert 'E-lemma-split' not in codes(tmp_path, 'that{{sup|‖}} Abraham did finde')
    assert 'E-lemma-split' in codes(tmp_path, 'and vn{{sup|‖}} to them')
    assert 'E-lemma-split' not in codes(tmp_path, 'and that{{sup|‖}} he is come')  # a whole word: placed by hand


def test_w_rh_caps(tmp_path):
    page = '<noinclude><pagequality level="1" user="" />{head}</noinclude>text<noinclude></noinclude>\n'
    (tmp_path / '1.wiki').write_text(page.format(head='{{rh|82|THE GOSPEL|CHA. VI.}}'))
    assert 'W-rh-caps' in {c for c, n, m in lint.lint(tmp_path)}
    (tmp_path / '1.wiki').write_text(page.format(head='{{rh|82|{{sc|the gospel}}|{{sc|Cha. VI.}}}}'))
    assert 'W-rh-caps' not in {c for c, n, m in lint.lint(tmp_path)}


SIDE = '<noinclude><pagequality level="1" user="" />{{{{sidenotes begin}}}}{{{{rh|1|X|Y}}}}</noinclude>{body}<noinclude>{foot}</noinclude>\n'


def side_codes(tmp_path, body, foot='{{sidenotes end}}'):
    (tmp_path / '1.wiki').write_text(SIDE.format(body=body, foot=foot))
    return {c for c, n, m in lint.lint(tmp_path)}


def test_sidenotes_format(tmp_path):
    ok = '{{verseline|1|1}}{{di|T}}HE booke of the * {{outside L|x}} generation. {{verseline|1|2}}† And ∷ {{outside RL|∷ y}} so.'
    assert not {'E-margin', 'W-mark', 'E-verse'} & side_codes(tmp_path, ok)
    assert 'E-margin' in side_codes(tmp_path, ok, foot='{{continues|And}}')  # no {{sidenotes end}}
    assert 'E-margin' not in side_codes(tmp_path, ok, foot='{{continues|And}}\n{{sidenotes end}}')
    assert 'E-margin' in side_codes(tmp_path, 'a {{outside L|{{nop}}}} b')
    assert 'W-mark' in side_codes(tmp_path, '{{verseline|1|1}}{{di|T}}HE x {{verseline|1|2}} And')  # † left out
    assert 'E-verse' in side_codes(tmp_path, '{{verseline|1|1}}{{di|T}}HE {{verseline|1|3}}† x')
    v = '{{dropinitial|T|fl={{verse|chapter=1|verse=1}}}}HE x {{verse|chapter=1|verse=2}}'
    assert 'W-mark' not in side_codes(tmp_path, v + '† And')
    assert 'W-mark' in side_codes(tmp_path, v + ' And')
    f = '{{dropinitial|T|fl={{verse|chapter=1|verse=1}}}}HE * {{outside L|x}} y {{verse|chapter=1|verse=2|align=float}}'
    assert not {'E-margin', 'W-mark', 'E-verse'} & side_codes(tmp_path, f + '† And ∷ {{outside R|∷ y}} so.')
    assert 'W-mark' in side_codes(tmp_path, f + ' And')
    assert 'E-margin' in side_codes(tmp_path, 'a {{outside R|{{nop}}}} b')
    assert 'E-tpl-italic' in side_codes(tmp_path, "''open * {{outside L|x}} close''")


def test_pipeline_guard_rules(tmp_path):
    # E-longs: forbidden s{{ls}} and illegal word-final i{{ls}}/a{{ls}}
    assert 'E-longs' in codes(tmp_path, 'tran{{ls}}gres{{ls}}eth')
    assert 'E-longs' in codes(tmp_path, 'Chri{{ls}}t i{{ls}} Gods.')
    assert 'E-longs' in codes(tmp_path, '{{ls}}pake a{{ls}} a dragon.')
    assert 'E-longs' not in codes(tmp_path, 'tran{{ls}}gre{{ls}}{{ls}}eth and is as')
    assert 'E-longs' not in codes(tmp_path, 'S{{ls}}{{ls}}{{ls}} 746.')  # capital S has no long-s form
    # E-lang: bare Greek / Hebrew / Aramaic outside {{lang|…}}
    assert 'E-lang' in codes(tmp_path, 'in Greeke λόγος here')
    assert 'E-lang' in codes(tmp_path, 'in Hebrue חטאת here')
    assert 'E-lang' not in codes(tmp_path, 'in Greeke {{lang|grc|λόγος}} and {{lang|he|חטאת}}')
    # E-artifact: double macron, half-brackets, box-drawing, modifier c, curly single quotes, raw HTML entities, nested sc
    assert 'E-artifact' in codes(tmp_path, 'preparatiō\u0304')
    assert 'E-artifact' in codes(tmp_path, '˹Con{{ls}}tantinus˺')
    assert 'E-artifact' in codes(tmp_path, 'rock. │ ┘')
    assert 'E-artifact' in codes(tmp_path, '· ᶜ The')
    assert 'E-artifact' in codes(tmp_path, '‘to vvhom’')
    assert 'E-artifact' in codes(tmp_path, 'Peter &amp; Paul')
    assert 'E-artifact' in codes(tmp_path, '{{sc|{{sc|Iesvs}}}}')
    assert 'E-artifact' not in codes(tmp_path, "preparatiō `to vvhom' Peter & Paul {{sc|Iesvs}}")
    # W-spaced-caps, W-modern-j, W-orphan
    assert 'W-spaced-caps' in codes(tmp_path, 'that I E S V S is')
    assert 'W-spaced-caps' not in codes(tmp_path, '{{c|{{larger|A N N O T A T I O N S}}}}')
    assert 'W-modern-j' in codes(tmp_path, 'to the Jews and John')
    assert 'W-modern-j' not in codes(tmp_path, 'Iunij 26 and ij and Ievves and Iohn')
    assert 'W-orphan' in codes(tmp_path, 'Body paragraph.\n\n{{c|{{larger|A N N O T A T I O N S}}}}\n{{c|{{sc|Chap. II.}}}}')
    assert 'W-orphan' in codes(tmp_path, 'Body paragraph.\n\n{{dropinitial|A}}ND three words.')
    assert 'W-orphan' not in codes(tmp_path, 'Body paragraph.\n\n{{dropinitial|A}}ND here are plenty of words continuing well past ten words on the page.')


def test_braces_edge_cases():
    assert lint.braces('plain {{a|{{b}}}} text') == ''
    assert lint.braces('{{{}}}') == ''
    assert lint.braces('line1\n{{open\nstill') == '1 unclosed {{ (outermost opened on line 2)'
    assert lint.braces('ok\nline2\n}}') == 'line 3: }} without a matching {{'


def test_e_chapter_without_anchor(tmp_path):
    assert 'E-chapter' in codes(tmp_path, '{{c|{{larger|{{sc|Chap. II.}}}}}}\n{{verse|chapter=2|verse=1|align=float}}X')


def test_e_chapter_number_mismatch(tmp_path):
    assert 'E-chapter' in codes(tmp_path, '{{c|{{larger|{{sc|{{Chapter|3|Chap. II.}}}}}}}}\n{{verse|chapter=2|verse=1|align=float}}X')


def test_e_chapter_ok(tmp_path):
    assert 'E-chapter' not in codes(tmp_path, '{{c|{{larger|{{sc|{{Chapter|2|Chap. II.}}}}}}}}\n{{verse|chapter=2|verse=1|align=float}}X')
    assert 'E-chapter' not in codes(tmp_path, '{{c|{{larger|{{sc|{{Chapter|2|Chap. II.}}}}}}}}')  # no verse follows on the page


def test_e_section_unbalanced(tmp_path):
    assert 'E-section' in codes(tmp_path, '<section begin="ruth" />text')


def test_e_section_bad_label(tmp_path):
    # labels are books.json keys (checked against books.json when the volume has one)
    assert 'E-section' in codes(tmp_path, '<section begin="No Book" />a<section end="No Book" />')


def test_e_section_ok(tmp_path):
    assert 'E-section' not in codes(tmp_path, '<section begin="ruth" />a<section end="ruth" /><section begin="1-kings" />b<section end="1-kings" />')


def test_w_quote_ignores_section_tags(tmp_path):
    assert 'W-quote' not in codes(tmp_path, '<section begin="ruth" />a<section end="ruth" />')
    assert 'W-quote' in codes(tmp_path, 'a "b" c')


def test_w_nop_sees_past_section_end(tmp_path):
    assert 'W-nop' not in codes(tmp_path, 'a\n{{nop}}<section end="ruth" />', '{{dropinitial|B}}b')


def test_e_ligature(tmp_path):
    for bad in ("''Seß.'' 4.", 'reﬆt', 'ﬁre', 'Duacen{{Ligature Latin long-s-i}}'):
        assert 'E-ligature' in codes(tmp_path, bad), bad
    assert 'E-ligature' not in codes(tmp_path, "''Se{{ls}}s.'' 4. Cæsar œconomie")
