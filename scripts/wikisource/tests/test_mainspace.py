"""rh.py transclude: main-namespace pages of Bible (Douay-Rheims Original), generated from the data."""
import json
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
    ' | notes    = {{c|{{sc|Chapters}}<br>' + ' · '.join(f'[[/Chapter {n}|{n}]]' for n in range(1, 29)) + '}}\n'
    '}}\n'
    '__NOTOC__\n'
    # chapter 1 opens Matthew's title page, so nothing is left for the book page but the list
    '{{hidden export TOC|\n' + ''.join(f'* [[/Chapter {n}|Chapter {n}]]\n' for n in range(1, 29)) +
    '}}\n'
)

EXPECTED_TABLES = (
    '{{header\n'
    ' | title    = [[Bible (Douay-Rheims Original)|The Holie Bible (Douay-Rheims)]]\n'
    ' | section  = Tables after the Acts\n'
    ' | previous = [[../Acts|Acts]]\n'
    ' | next     = [[../Romans|Romans]]\n'
    ' | year     = 1582\n'
    ' | notes    = \n'
    '}}\n'
    '__NOTOC__\n'
    '{{sidenotes begin}}\n'
    '<templatestyles src="Bible (Douay-Rheims Original)/styles.css" />\n'
    '<div class="dro-column">\n'
    '<pages index="1582 Rhemes New Testament.pdf" from=402 to=404 />\n'
    '</div>\n'
    '{{sidenotes end}}\n'
)


def test_book_entry_shared_first_page():
    e = by_title(load_config(), '3 John')
    assert (e.first, e.fromsection, e.last, e.tosection) == (718, '3-john', 719, None)


def test_book_entry_shared_last_page():
    e = by_title(load_config(), '2 John')
    assert (e.first, e.fromsection, e.last, e.tosection) == (716, '2-john', 718, '2-john-intro')


def test_book_ends_on_shared_page_before_its_books_json_last():
    # Philemon's books.json range runs to 630, but Hebrews' Argument begins on 629
    e = by_title(load_config(), 'Philemon')
    assert (e.last, e.tosection) == (629, 'philemon-intro')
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


def test_front_matter_page_exact():
    """A front-matter item (no chapters) still renders the reading column and its <pages> tag."""
    cfg = load_config()
    i = index_of(cfg, 'Tables after the Acts')
    assert render_entry(cfg[i], cfg[i - 1], cfg[i + 1]) == EXPECTED_TABLES


def test_single_chapter_books_stay_on_their_book_page():
    """chapter_pages on a one-chapter book adds no subpage: the book page still transcludes it whole."""
    for t in ('Philemon', '2 John', '3 John', 'Jude'):
        e = by_title(load_config(), t)
        assert e.chapters == [] and e.subpages == [], t
    j = by_title(load_config(), 'Jude')
    assert (j.first, j.fromsection, j.last) == (720, None, 723)


def test_job_and_ot_boundary():
    cfg = load_config()
    i = index_of(cfg, 'Job')
    page = render_entry(cfg[i], cfg[i - 1], mainspace.fallback('1610'))
    assert ' | next     = [[Index:1610 Douai Old Testament.pdf|The Second Tome (1610)]]\n' in page
    # chapter_pages: the book page keeps the Argument (p. 1079, where Esther ends) and chapter 42,
    # which opens on 1128, runs to the volume's last page with no tosection
    assert '<pages index="1609 Doway Old Testament.pdf" from=1079 to=1080 fromsection="job" />' in page
    j = cfg[i]
    assert [c.chapter for c in j.subpages] == list(range(1, 43))
    last = j.subpages[-1]
    assert (last.first, last.last, last.fromsection, last.tosection) == (1128, 1134, 'job-ch42', None)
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
    assert len(cfg) == 26 + 36 + 38  # 26 Tome 1, 36 Tome 2, 38 NT entries
    for vol, total, title_pages in (('1609', 1135, {1, 2}), ('1610', 1129, {1}), ('1582', 800, {1})):
        seen = {}
        for e in (x for b in cfg for x in (b, *b.subpages)):  # a chapter_pages book's chapters cover its pages
            if e.volume != vol:
                continue
            for n in range(e.first, e.last + 1):
                sec = e.fromsection if n == e.first and e.fromsection else e.tosection if n == e.last and e.tosection else None
                assert (n, sec) not in seen, (vol, n, e.title, seen.get((n, sec)))
                seen[(n, sec)] = e.title
        pages = {n for n, _ in seen}
        assert pages == set(range(1, total + 1)) - title_pages, (vol, sorted(set(range(1, total + 1)) - title_pages - pages))
        # a page with a book label is shared by two books, split by its labels (a chapter label may open its page)
        for n in {n for n, s in seen if s and not re.search(r'-(?:intro|ch\d+|essay\d+)$', s)}:
            assert sum(1 for m, _ in seen if m == n) >= 2, (vol, n)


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
    assert '<pages index="1609 Doway Old Testament.pdf" from=1 to=2 />' in root
    assert '<pages index="1610 Douai Old Testament.pdf" from=1 to=1 />' in root
    assert '<pages index="1582 Rhemes New Testament.pdf" from=1 to=1 />' in root
    assert '[[Index:1610 Douai Old Testament.pdf|' not in root
    assert root.rstrip().endswith('[[Category:Bible]]')


def test_build_writes_every_page(tmp_path):
    mainspace.build(tmp_path)
    files = sorted(p.name for p in tmp_path.glob('*.wiki'))
    assert len(files) == 102  # 100 entries + root + NT redirect; chapter subpages are in subdirectories
    assert '_root.wiki' in files and '_nt1582.wiki' in files and '2 John.wiki' in files
    assert (tmp_path / 'Psalms' / 'Chapter 13.wiki').exists()
    assert mainspace.title_of('_root') == 'Bible (Douay-Rheims Original)'
    assert mainspace.title_of('_nt1582') == 'The New Testament of Iesus Christ (1582)'
    assert mainspace.title_of('2 John') == 'Bible (Douay-Rheims Original)/2 John'


# --- posting (Task 4) ---

class FakeWiki:
    def __init__(self, pages):
        self.pages = dict(pages)
        self.edits = []    # (title, baserevid, text)
        self.creates = []  # (title, text)

    def login(self):
        return 'Sokonok@bot'

    def live_title(self, title):
        return self.pages.get(title)

    def edit_title(self, title, text, summary, baserevid):
        self.edits.append((title, baserevid, text))
        return {'edit': {'result': 'Success', 'newrevid': 1000 + len(self.edits)}}

    def create_title(self, title, text, summary):
        self.creates.append((title, text))
        return {'edit': {'result': 'Success', 'newrevid': 2000 + len(self.creates)}}


def live(user, revid, text='old'):
    return {'text': text, 'revid': revid, 'user': user}


@pytest.fixture
def ms_env(tmp_path, monkeypatch):
    pages = tmp_path / 'pages'
    pages.mkdir()
    for stem in ('Genesis', 'Preface', 'Jude', '_root'):
        (pages / f'{stem}.wiki').write_text(f'new {stem}\n')
    monkeypatch.setattr(mainspace, 'PAGES', pages)
    monkeypatch.setattr(mainspace, 'MANIFEST', tmp_path / 'manifest.json')
    return tmp_path


def test_refuses_page_last_edited_by_someone_else(ms_env):
    w = FakeWiki({'Bible (Douay-Rheims Original)/Genesis': live('Someone', 5)})
    with pytest.raises(SystemExit):
        mainspace.post(w, ['Genesis'], summary='x', really=True, delay=0)
    assert w.edits == []


def test_refuses_our_page_changed_since_the_manifest(ms_env):
    (ms_env / 'manifest.json').write_text('{"Bible (Douay-Rheims Original)/Genesis": {"revid": 4}}')
    w = FakeWiki({'Bible (Douay-Rheims Original)/Genesis': live('Sokonok', 5)})
    with pytest.raises(SystemExit):
        mainspace.post(w, ['Genesis'], summary='x', really=True, delay=0)


def test_refuses_all_before_posting_any(ms_env):
    w = FakeWiki({'Bible (Douay-Rheims Original)/Genesis': live('Someone', 5)})
    with pytest.raises(SystemExit):
        mainspace.post(w, ['Jude', 'Genesis'], summary='x', really=True, delay=0)
    assert w.creates == [] and w.edits == []


def test_overwrite_ok_preface(ms_env):
    w = FakeWiki({'Bible (Douay-Rheims Original)/Preface': live('MasterOfHighground', 7)})
    mainspace.post(w, ['Preface'], summary='x', really=True, delay=0)
    assert w.edits[0][:2] == ('Bible (Douay-Rheims Original)/Preface', 7)


def test_creates_missing_page_and_records_it(ms_env):
    w = FakeWiki({})
    mainspace.post(w, ['Jude'], summary='x', really=True, delay=0)
    assert w.creates == [('Bible (Douay-Rheims Original)/Jude', 'new Jude\n')]
    m = json.loads((ms_env / 'manifest.json').read_text())
    assert m['Bible (Douay-Rheims Original)/Jude']['revid'] == 2001


def test_our_page_with_manifest_revid_is_edited(ms_env):
    (ms_env / 'manifest.json').write_text('{"Bible (Douay-Rheims Original)/Genesis": {"revid": 5}}')
    w = FakeWiki({'Bible (Douay-Rheims Original)/Genesis': live('Sokonok', 5)})
    mainspace.post(w, ['Genesis'], summary='x', really=True, delay=0)
    assert w.edits[0][:2] == ('Bible (Douay-Rheims Original)/Genesis', 5)


def test_unchanged_page_is_skipped(ms_env):
    w = FakeWiki({'Bible (Douay-Rheims Original)/Jude': live('Someone', 5, 'new Jude')})
    mainspace.post(w, ['Jude'], summary='x', really=True, delay=0)
    assert w.edits == [] and w.creates == []


def test_dry_run_posts_nothing(ms_env):
    w = FakeWiki({})
    mainspace.post(w, ['Jude'], summary='x', really=False, delay=0)
    assert w.edits == [] and w.creates == []
    assert not (ms_env / 'manifest.json').exists()


def test_neighbours_link_across_all_three_volumes():
    cfg = load_config()
    links = {e.title: (prev, nxt) for e, prev, nxt in mainspace.neighbours(cfg)}
    assert links['To the Courteous Reader'][1].title == 'Approbatio'
    assert links['Approbatio'][0].title == 'To the Courteous Reader'
    assert links['Errata (1610)'][1].title == 'Censure and Approbation'
    assert links['Censure and Approbation'][0].title == 'Errata (1610)'
    assert links['Job'][1].title == 'To the Courteous Reader'


@pytest.fixture
def with_tome2(tmp_path, monkeypatch):
    """mainspace.json with a 1610 volume that has two books (Psalms ending mid-page, Proverbs starting there)."""
    vol = tmp_path / '1610'
    (vol / 'pages').mkdir(parents=True)
    (vol / 'books.json').write_text(json.dumps({'psalms': {'first': 15, 'last': 17}, 'proverbs': {'first': 17, 'last': 18}}))
    pages = {15: '{{Chapter|1|PSALME I.}} a', 16: '{{Chapter|2|PSALME II.}} b',
             17: '{{Chapter|3|PSALME III.}} c<section end="psalms" /><section begin="proverbs" />{{Chapter|1|CHAP. I.}} d',
             18: '{{Chapter|2|CHAP. II.}} e'}
    for n, t in pages.items():
        (vol / 'pages' / f'{n}.wiki').write_text(t)
    cfg = json.loads(mainspace.CONFIG.read_text())
    cfg['volumes']['1610']['dir'] = str(vol)
    cfg['entries'] = [item for item in cfg['entries'] if item['volume'] != '1610']
    i = next(i for i, it in enumerate(cfg['entries']) if it['volume'] == '1582')
    cfg['entries'][i:i] = [{'book': 'psalms', 'volume': '1610'}, {'book': 'proverbs', 'volume': '1610'}]
    conf = tmp_path / 'mainspace.json'
    conf.write_text(json.dumps(cfg))
    monkeypatch.setattr(mainspace, 'CONFIG', conf)
    return load_config()


def test_three_volumes_in_print_order(with_tome2):
    cfg = with_tome2
    titles = [e.title for e in cfg]
    assert titles.index('To the Courteous Reader') + 1 == titles.index('Psalms')
    assert titles.index('Proverbs') + 1 == titles.index('Censure and Approbation')
    links = {e.title: (prev, nxt) for e, prev, nxt in mainspace.neighbours(cfg)}
    assert links['To the Courteous Reader'][1].title == 'Psalms'
    assert links['Psalms'][0].title == 'To the Courteous Reader'
    assert links['Proverbs'][1].title == 'Censure and Approbation'
    assert links['Censure and Approbation'][0].title == 'Proverbs'
    root = render_root(cfg)
    assert 'Second Tome' not in root
    assert ('== Tome 2 (1610) ==\n<pages index="1610 Douai Old Testament.pdf" from=1 to=1 />\n\n'
            '{{div col|colwidth=11em}}\n* [[/Psalms|Psalms]]\n* [[/Proverbs|Proverbs]]\n{{div col end}}\n') in root
    assert root.index('Tome 1 (1609)') < root.index('Tome 2 (1610)') < root.index('The New Testament (1582)')


def test_psalms_header_lists_psalms_not_chapters(with_tome2):
    cfg = with_tome2
    ps, pr = by_title(cfg, 'Psalms'), by_title(cfg, 'Proverbs')
    assert (ps.first, ps.last, ps.tosection, pr.first, pr.fromsection) == (15, 17, 'psalms', 17, 'proverbs')
    assert ' | notes    = {{c|{{sc|Psalms}}<br>[[#chapter_1|1]] · [[#chapter_2|2]] · [[#chapter_3|3]]}}\n' in render_entry(ps, None, None)
    assert '{{sc|Chapters}}<br>[[#chapter_1|1]] · [[#chapter_2|2]]}}' in render_entry(pr, None, None)
    assert '{{other versions|Song of Songs (Bible)}}' not in render_entry(pr, None, None)
    assert ps.other_versions == 'Psalms (Bible)' and ps.index == '1610 Douai Old Testament.pdf' and ps.year == 1610


def test_chapter_spans_cut_by_the_labels(tmp_path):
    """A labelled page closes its labels at its end: a chapter runs to the page where the next begins, or the page
    before when the next opens its page; the last runs to the book's end."""
    pages = {
        1: '<section begin="bk-intro" />Title<section end="bk-intro" /><section begin="bk-ch1" />one<section end="bk-ch1" />',
        2: 'one more',
        3: '<section begin="bk-ch1" />end of one<section end="bk-ch1" /><section begin="bk-ch2" />two<section end="bk-ch2" />',
        4: '<section begin="bk-ch3" />three<section end="bk-ch3" />',  # chapter 3 opens its page
        5: 'three more',
    }
    for n, t in pages.items():
        (tmp_path / f'{n}.wiki').write_text(t)
    assert mainspace.chapter_spans(tmp_path, 'bk', 1, 5) == {
        'bk-intro': (1, 1, 'bk-intro', 'bk-intro'),
        'bk-ch1': (1, 3, 'bk-ch1', 'bk-ch1'),
        'bk-ch2': (3, 3, 'bk-ch2', 'bk-ch2'),
        'bk-ch3': (4, 5, 'bk-ch3', None),
    }


def test_chapter_spans_on_a_page_that_starts_the_next_book(tmp_path):
    """chapter_pages: the book's last page closes its last chapter at the next book's label, so the chapter's
    transclusion ends there and the next book's book page starts at its own key."""
    pages = {
        1: '<section begin="bk-ch1" />one<section end="bk-ch1" />',
        2: '<section begin="bk-ch1" />more<section end="bk-ch1" /><section begin="bk-ch2" />two',
        3: ('<section begin="bk-ch2" />end of two<section end="bk-ch2" />'
            '<section begin="nxt" />Argument<section end="nxt" />'),
    }
    for n, t in pages.items():
        (tmp_path / f'{n}.wiki').write_text(t)
    assert mainspace.chapter_spans(tmp_path, 'bk', 1, 3) == {
        'bk-ch1': (1, 2, 'bk-ch1', 'bk-ch1'),
        'bk-ch2': (2, 3, 'bk-ch2', 'bk-ch2'),
    }


def test_judges_ends_its_last_chapter_where_ruth_begins():
    """chapter_pages on a book whose last page starts the next book: the last chapter's transclusion ends at its
    own label on that page, and Ruth's (already live) book page still starts at "ruth" on the same page."""
    j = by_title(load_config(), 'Judges')
    assert (j.first, j.last) == (536, 536)
    assert [c.chapter for c in j.subpages] == list(range(1, 22))
    last = j.subpages[-1]
    assert (last.first, last.last, last.fromsection, last.tosection) == (582, 584, 'judges-ch21', 'judges-ch21')
    r = by_title(load_config(), 'Ruth')
    assert (r.first, r.fromsection) == (584, 'ruth')


def test_genesis_has_chapter_subpages(tmp_path):
    """Genesis (chapter_pages) is too large for one transclusion: its book page keeps the Argument, each chapter
    is a subpage (the book title opens Chapter 1), and the chapter subpages chain from the book page to Exodus."""
    g = by_title(load_config(), 'Genesis')
    assert (g.first, g.last, g.tosection) == (19, 20, None)
    assert [c.chapter for c in g.subpages if c.chapter] == list(range(1, 51))
    c1, c50 = g.subpages[0], g.subpages[-1]
    assert (c1.title, c1.first, c1.fromsection) == ('Genesis/Chapter 1', 21, 'genesis-ch1')
    assert (c50.last, c50.tosection) == (173, None)
    files = mainspace.build(tmp_path)
    assert '[[/Chapter 1|1]]' in files['Genesis']
    # WS Export ignores the {{header}}: the chapters reach the EPUB through a hidden ws-summary list
    essays = {8: 'The Church and Religion in the First Age', 12: 'The Church and Religion in the Second Age'}
    slugs = [s for n in range(1, 51) for s in ([essays[n]] if n in essays else []) + [f'Chapter {n}']]
    toc = '{{hidden export TOC|\n' + ''.join(f'* [[/{s}|{s}]]\n' for s in slugs) + '}}\n'
    assert toc in files['Genesis'] and 'hidden export TOC' not in files['Genesis/Chapter 1']
    assert ' | previous = [[../|Genesis]]\n' in files['Genesis/Chapter 1']
    assert ' | next     = [[../../Exodus|Exodus]]\n' in files['Genesis/Chapter 50']


def test_essays_between_chapters_get_their_own_subpages(tmp_path):
    """The 1609 OT's essays on the Church in each age ("<book>-essay<N>" labels) are subpages between the chapters
    they stand between, linked in italics from the book page; the fifth, printed between two books, is an entry."""
    g = by_title(load_config(), 'Genesis')
    e1 = by_title(g.subpages, 'Genesis/The Church and Religion in the First Age')
    assert (e1.first, e1.last, e1.fromsection, e1.chapter) == (49, 55, 'genesis-essay8', None)
    c7 = by_title(g.subpages, 'Genesis/Chapter 7')
    assert (c7.first, c7.last) == (46, 48)
    files = mainspace.build(tmp_path)
    page = files['Genesis/The Church and Religion in the First Age']
    assert ' | previous = [[../Chapter 7|Chapter 7]]\n' in page and ' | next     = [[../Chapter 8|Chapter 8]]\n' in page
    assert "''[[/The Church and Religion in the First Age|The Church and Religion in the First Age]]''" in files['Genesis']
    k = by_title(load_config(), '3 Kings')
    e4 = by_title(k.subpages, '3 Kings/The Church and Religion in the Fourth Age')
    assert (e4.first, e4.last, e4.fromsection, e4.tosection) == (721, 737, '3-kings-essay7', '3-kings-essay7')
    assert ' | previous = [[../The Church and Religion in the Fifth Age|The Church and Religion in the Fifth Age]]\n' \
        in files['1 Esdras']
