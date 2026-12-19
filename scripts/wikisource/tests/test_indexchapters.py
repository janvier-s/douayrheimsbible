from rhemes.indexchapters import rebuild


def test_rebuild_links_heading_page_and_subpage_for_shared_page(tmp_path):
    (tmp_path / '5.wiki').write_text('{{Chapter|1|x}}')
    (tmp_path / '6.wiki').write_text('{{Chapter|2|x}} … {{Chapter|3|x}}')
    text = ("* [[Page:P.pdf/4|Argument]]\n'''Iob'''\n"
            "*: {{smaller|Chapters: [[Page:P.pdf/4|1]] · [[Page:P.pdf/6|2]]}}")
    new, changes = rebuild(text, 'P.pdf', {'job': {'first': 5, 'last': 6}}, tmp_path, {'job': 'Job'})
    assert new.endswith('Chapters: [[Page:P.pdf/5|1]] · [[Page:P.pdf/6|2]] · '
                        '[[Bible (Douay-Rheims Original)/Job/Chapter 3|3]]}}')
    assert [c[1] for c in changes] == [1, 3]


def test_rebuild_never_relists_a_front_matter_page(tmp_path):
    (tmp_path / '4.wiki').write_text('{{Chapter|1|x}}')
    text = "* [[Page:P.pdf/4|Argument]]\n'''Ruth'''\n*: {{smaller|Chapters: [[Page:P.pdf/4|1]]}}"
    new, _ = rebuild(text, 'P.pdf', {'ruth': {'first': 4, 'last': 4}}, tmp_path, {'ruth': 'Ruth'})
    assert '[[Bible (Douay-Rheims Original)/Ruth/Chapter 1|1]]' in new


def test_rebuild_finds_chapter_on_shared_previous_page(tmp_path):
    (tmp_path / '3.wiki').write_text(
        '<section begin="judges-ch21" />{{Chapter|21|x}}'
        '<section begin="ruth-ch1" />{{Chapter|1|y}}')
    (tmp_path / '4.wiki').write_text('{{Chapter|2|z}}')
    text = "'''Ruth'''\n*: {{smaller|Chapters: }}"
    new, _ = rebuild(text, 'P.pdf', {'ruth': {'first': 4, 'last': 4}}, tmp_path, {'ruth': 'Ruth'})
    assert new.endswith('Chapters: [[Page:P.pdf/3|1]] · [[Page:P.pdf/4|2]]}}')
