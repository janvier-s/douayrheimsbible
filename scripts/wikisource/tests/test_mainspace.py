"""rh.py transclude: main-namespace pages of Bible (Douay-Rheims Original), generated from the data."""
import re
from pathlib import Path

import pytest

from rhemes import mainspace
from rhemes.mainspace import load_config, render_entry, render_redirect, render_root

REPO = Path(__file__).resolve().parents[3]


def by_title(cfg, title):
    return next(e for e in cfg if e.title == title)


def index_of(cfg, title):
    return next(i for i, e in enumerate(cfg) if e.title == title)


EXPECTED_MATTHEW = (
    '{{other versions|Matthew (Bible)}}\n'
    '{{header\n'
    ' | title    = [[Bible (Douay-Rheims Original)|The Holie Bible (Douay-Rheims)]]\n'
    ' | section  = Matthew\n'
    ' | previous = [[../Sum of the New Testament|Sum of the New Testament]]\n'
    ' | next     = [[../Mark|Mark]]\n'
    ' | year     = 1582\n'
    ' | notes    = {{c|{{sc|Chapters}}<br>' + ' · '.join(f'[[#chapter_{n}|{n}]]' for n in range(1, 29)) + '}}\n'
    '}}\n'
    '__NOTOC__\n'
    '{{sidenotes begin}}\n'
    '<pages index="1582 Rhemes New Testament.pdf" from=31 to=113 />\n'
    '{{sidenotes end}}\n'
)


def test_book_entry_shared_first_page():
    e = by_title(load_config(), '3 John')
    assert (e.first, e.fromsection, e.last, e.tosection) == (718, '3-john', 719, None)


def test_book_entry_shared_last_page():
    e = by_title(load_config(), '2 John')
    assert (e.first, e.fromsection, e.last, e.tosection) == (716, '2-john', 718, '2-john')


def test_book_ends_on_shared_page_before_its_books_json_last():
    # Philemon's books.json range runs to 630, but Hebrews' Argument begins on 629
    e = by_title(load_config(), 'Philemon')
    assert (e.last, e.tosection) == (629, 'philemon')
    h = by_title(load_config(), 'Hebrews')
    assert (h.first, h.fromsection) == (629, 'hebrews')


def test_genesis_starts_with_its_argument():
    assert by_title(load_config(), 'Genesis').first == 19


def test_single_chapter_book_has_no_chapter_list():
    for t in ('Jude', 'Philemon', '2 John', '3 John'):
        page = render_entry(by_title(load_config(), t), None, None)
        assert 'chapter_' not in page and 'Chapters' not in page, t


def test_chapters_from_anchors_within_sections():
    cfg = load_config()
    assert by_title(cfg, '2 Peter').chapters == [1, 2, 3]  # chapter 1's heading is on 1 Peter's last page
    assert by_title(cfg, '1 Peter').chapters == [1, 2, 3, 4, 5]
    assert by_title(cfg, 'Job').chapters == list(range(1, 43))


def test_matthew_page_exact():
    cfg = load_config()
    i = index_of(cfg, 'Matthew')
    assert render_entry(cfg[i], cfg[i - 1], cfg[i + 1]) == EXPECTED_MATTHEW


def test_job_and_ot_boundary():
    cfg = load_config()
    i = index_of(cfg, 'Job')
    page = render_entry(cfg[i], cfg[i - 1], mainspace.TOME2)
    assert ' | next     = [[Index:1610 Douai Old Testament.pdf|The Second Tome (1610)]]\n' in page
    assert '<pages index="1609 Doway Old Testament.pdf" from=1079 to=1134 fromsection="job" />' in page
    assert '{{other versions|Job (Bible)}}' in page


def test_header_fields_are_plain():
    for e in load_config():
        page = render_entry(e, None, None)
        header = page.split('| notes')[0]
        assert '{{ls}}' not in header and '{{sc|' not in header and 'ſ' not in header, e.title


def test_front_matter_has_no_other_versions():
    page = render_entry(by_title(load_config(), 'Preface'), None, None)
    assert 'other versions' not in page
    assert '<pages index="1582 Rhemes New Testament.pdf" from=3 to=24 />' in page


def test_print_order_and_coverage():
    cfg = load_config()
    titles = [e.title for e in cfg]
    assert titles[0] == 'Preface to the Old Testament' and titles[-1] == 'Errata (1582)'
    assert titles.index('Job') < titles.index('To the Courteous Reader') < titles.index('Censure and Approbation') < titles.index('Matthew')
    assert len(cfg) == 20 + 27 + 16  # 5 OT + 11 NT front/back matter items (the plan table)
    for vol, total, title_pages in (('1609', 1135, {1, 2}), ('1582', 800, {1})):
        seen = {}
        for e in cfg:
            if e.volume != vol:
                continue
            for n in range(e.first, e.last + 1):
                sec = e.fromsection if n == e.first and e.fromsection else e.tosection if n == e.last and e.tosection else None
                assert (n, sec) not in seen, (vol, n, e.title, seen.get((n, sec)))
                seen[(n, sec)] = e.title
        pages = {n for n, _ in seen}
        assert pages == set(range(1, total + 1)) - title_pages, (vol, sorted(set(range(1, total + 1)) - title_pages - pages))
        # a page covered twice is a shared page, split by its labels
        for n in {n for n, s in seen if s}:
            assert sum(1 for m, _ in seen if m == n) == 2, (vol, n)


def test_douay_names_and_other_versions():
    cfg = load_config()
    assert [e.title for e in cfg if e.volume == '1609' and e.chapters][:8] == [
        'Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy', 'Josue', 'Judges', 'Ruth']
    assert by_title(cfg, '3 Kings').other_versions == '1 Kings (Bible)'
    assert by_title(cfg, '2 Esdras').other_versions == 'Nehemiah (Bible)'
    assert by_title(cfg, 'Apocalypse').other_versions == 'Revelation (Bible)'


def test_redirect():
    assert render_redirect() == '#REDIRECT [[Bible (Douay-Rheims Original)]]\n'


def test_root_lists_every_entry_in_order():
    cfg = load_config()
    root = render_root(cfg)
    links = re.findall(r'\[\[/([^|\]]+)\|', root)
    assert links == [e.title for e in cfg]
    assert root.startswith('{{other versions|Bible (Douay-Rheims)}}\n{{header\n')
    assert '[[Index:1610 Douai Old Testament.pdf|' in root
    assert '<pages index="1609 Doway Old Testament.pdf" from=1 to=2 />' in root
    assert '<pages index="1582 Rhemes New Testament.pdf" from=1 to=1 />' in root
    assert root.rstrip().endswith('[[Category:Bible]]')


def test_build_writes_every_page(tmp_path):
    mainspace.build(tmp_path)
    files = sorted(p.name for p in tmp_path.glob('*.wiki'))
    assert len(files) == 65
    assert '_root.wiki' in files and '_nt1582.wiki' in files and '2 John.wiki' in files
    assert mainspace.title_of('_root') == 'Bible (Douay-Rheims Original)'
    assert mainspace.title_of('_nt1582') == 'The New Testament of Iesus Christ (1582)'
    assert mainspace.title_of('2 John') == 'Bible (Douay-Rheims Original)/2 John'
