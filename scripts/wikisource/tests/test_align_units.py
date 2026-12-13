"""align.line_start: which verse start can open an indented OCR line (cases checked on the scans)."""
from rhemes.align import line_start, norm


def _line(words, x0=300, top=100):
    boxes, x = [], x0
    for w in words:
        boxes.append((x, top, 12 * len(w), 40))
        x += 12 * len(w) + 14
    return dict(words=words, boxes=boxes, left=x0, top=top, bottom=top + 50)


def _stream(words):
    return [dict(norm=norm(w), text=w) for w in words]


def test_verse_start_ending_the_line_above():
    # Genesis 1:31 (wiki p. 23): the line above ends "† And", the indented-looking line opens "God ſawe"
    body = [_line(['they', 'may', 'feede.', '¢', 'And', 'gether', 'make']), _line(['God', 'fawe', 'al', 'things'])]
    S = _stream(['And', 'God', 'fawe', 'al', 'things'])
    tok_at = {1: (1, body[1]['boxes'][0]), 2: (1, body[1]['boxes'][1])}
    assert not line_start(S, tok_at, 0, 1, 1, body)
    assert line_start(S, tok_at, 1, 1, 1, body)


def test_and_ending_the_line_above_without_a_mark():
    # Matthew 19:3: the OCR dropped "† And there"; the line above ends "cured them there."
    body = [_line(['cured', 'them', 'there.']), _line(['came', 'to', 'him', 'the', 'Pharifees'])]
    S = _stream(['And', 'there', 'came', 'to'])
    tok_at = {2: (1, body[1]['boxes'][0])}
    assert line_start(S, tok_at, 0, 2, 1, body)


def test_verse_start_further_along_the_line():
    # Leviticus 20:15: "middes of you. † He that"
    body = [_line(['neither', 'shal']), _line(['middes', 'of', 'you.', '†', 'He', 'that'])]
    S = _stream(['middes', 'of', 'you.', 'He', 'that'])
    tok_at = {0: (1, body[1]['boxes'][0]), 3: (1, body[1]['boxes'][4])}
    assert not line_start(S, tok_at, 3, 0, 1, body)


def test_marks_and_verse_numbers_before_the_first_word():
    # 1 Corinthians 7:8: "8 † ∷ But I ſay"; a one-letter word is never matched
    body = [_line(['so.']), _line(['8', '†', '::', 'But', 'I', 'fay'])]
    S = _stream(['But', 'I', 'fay'])
    tok_at = {0: (1, body[1]['boxes'][3]), 2: (1, body[1]['boxes'][5])}
    assert line_start(S, tok_at, 0, 0, 1, body)


def test_word_matched_to_another_line():
    body = [_line(['a', 'b']), _line(['c', 'd'])]
    S = _stream(['And', 'c'])
    assert not line_start(S, {0: (0, body[0]['boxes'][0])}, 0, 1, 1, body)
