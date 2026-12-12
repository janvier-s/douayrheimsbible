"""pagebreaks: the printed catchword fixes a page break (1609 OT page-break pass, 2026-11-28)."""
from rhemes import pagebreaks as pb


def W(s):
    return pb._keys(s)


def tsv(tmp_path, rows, width=3500):
    """A Vision TSV with one word per (left, top, text)."""
    head = 'level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n'
    head += f'1\t1\t0\t0\t0\t0\t0\t0\t{width}\t4800\t-1\t\n'
    body = ''
    for b, (left, top, text) in enumerate(rows, 1):
        body += f'5\t1\t{b}\t1\t1\t1\t{left}\t{top}\t{max(60, 52 * len(text))}\t100\t100\t{text}\n'
    p = tmp_path / 'p.vision.tsv'
    p.write_text(head + body)
    return p


def line(top, text, left=400, right=3000):
    """A justified body line spread from left to right."""
    ws = text.split()
    step = (right - left) // max(1, len(ws))
    return [(left + i * step, top, w) for i, w in enumerate(ws)]


def test_edges_reads_foot_catchword_and_hyphen(tmp_path):
    rows = line(300, 'and ſtroke Edom which had compaſſed him and al the cap-')
    rows += line(4200, 'thirtie phials of ſiluer a thouſand kniues twentie nine gob-')
    rows += [(2700, 4320, 'lettes'), (1500, 4330, 'Aaaa'), (1560, 4330, '2')]  # catchword and signature
    e = pb.edges(tsv(tmp_path, rows))
    assert e['catch'] == 'lettes'
    assert e['hyphen'] and e['foot'].endswith('gob-')


def test_place_moves_the_break_to_the_catchword():
    words = W('and he went downe and called the king of Iſrael ſaid to him I beſeech thee and doe this')
    prev = dict(foot='went downe and called the king of Iſrael ſaid to him', catch='I beſeech', hyphen=False)
    nxt = dict(first='I beſeech thee and doe this', catch='', foot='', hyphen=False)
    est = words.index('beseech')  # the alignment put 'I' on the previous page
    pos, split, how = pb.place(words, est, prev, nxt)
    assert how == 'catch' and words[pos] == 'i' and split == 0


def test_place_finds_a_two_word_catchword_vision_joined():
    words = W('and he did euil in the eies of our Lord his God neither did he')
    prev = dict(foot='And he did euil in the eies', catch='ofour', hyphen=False)
    nxt = dict(first='of our Lord his God neither did he', catch='', foot='', hyphen=False)
    pos, _, how = pb.place(words, words.index('ovr'), prev, nxt)
    assert how == 'catch' and words[pos] == 'os'


def test_place_splits_a_hyphenated_word():
    words = W('phials of ſiluer a thouſand kniues twentie nine goblettes of gold thirtie')
    prev = dict(foot='phials of ſiluer a thouſand kniues twentie nine gob-', catch='lettes', hyphen=True)
    nxt = dict(first='lettes of gold thirtie', catch='', foot='', hyphen=False)
    pos, split, how = pb.place(words, words.index('os', 7), prev, nxt)
    assert how == 'hyphen' and words[pos] == 'goblettes' and split == 3
    assert pb.split_word('goblettes', split) == ('gob', 'lettes', 'goblettes')


def test_place_reports_a_heading_catchword():
    prev = dict(foot='the people', catch='CHAP.', hyphen=False)
    assert pb.place(W('a b c'), 1, prev, dict(first='x', catch='', foot='', hyphen=False))[2] == '@chap'


def test_strict_place_needs_all_three_readings():
    words = W('and he went downe and called the king of Iſrael ſaid to him I beſeech thee and doe this')
    prev = dict(foot='something else entirely', catch='I beſeech', hyphen=False)
    nxt = dict(first='I beſeech thee and doe this', catch='', foot='', hyphen=False)
    assert pb.place(words, words.index('beseech'), prev, nxt, strict=True)[2] is None


def test_no_catchword_no_answer():
    words = W('one two three four five')
    prev = dict(foot='one two', catch='', hyphen=False)
    nxt = dict(first='three four five', catch='', foot='', hyphen=False)
    assert pb.place(words, 2, prev, nxt)[2] is None


def test_split_word_keeps_long_s_and_macrons():
    assert pb.split_word('{{verse|chapter=1|verse=2}}cōmandment', len(pb.norm('cōmand'))) == ('cōmand', 'ment', 'cōmandment')
    assert pb.split_word("''neighboures,", len(pb.norm('neigh'))) == ('neigh', 'boures,', 'neighboures,')


def test_wiki_words_sees_a_heading_after_a_section_label(tmp_path):
    # chapter_pages: <section begin="jeremie-ch8" /> stands before the heading that opens the page (1610 p. 562)
    p = tmp_path / '562.wiki'
    p.write_text('<noinclude>{{rh|562||}}</noinclude><section begin="jeremie-ch8" />{{c|{{larger|{{sc|{{Chapter|8|Chap. VIII.}}}}}}}}\n\nThe Babylonians')
    assert pb._wiki_words(p)[2]
