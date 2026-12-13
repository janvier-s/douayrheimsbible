"""The 1610 Psalter's layout: a psalm's title stands on its own, with the glosses marked in it, and
the psalm begins on a new line with the drop initial. In the data the title is its own verse or
opens one; the psalm's first word is in capitals, except where listed here."""
import re

# psalm: (verse, the psalm's first words), where the data does not spell them in capitals
FIRST_LINE = {
    7: (2, 'O'), 17: (1, 'I wil'), 61: (2, 'Shal'), 69: (2, 'O'), 71: (2, 'O'), 74: (2, 'We'),
    75: (2, 'God'), 76: (2, 'With'), 78: (1, 'O God'), 79: (2, 'Thou'), 80: (2, 'Reioice'),
    81: (1, 'God ſtood'), 82: (2, 'O'), 83: (2, 'How'), 84: (2, 'O'), 85: (1, 'Incline'),
    87: (2, 'O'), 89: (1, 'Lord'), 90: (1, 'He'), 108: (2, 'O'), 110: (1, 'I wil'),
    114: (1, 'I'), 115: (1, 'I'), 137: (1, 'I wil'), 147: (1, 'O'),
}

_CAPS = re.compile(r'(?<![\w<])(?:[A-ZÆŒ]{2}[A-Za-zſæ]*|I(?= W[iI][lL]\b| [A-ZÆŒ]{2}))')
_ROMAN = re.compile(r'[IVXL]{2,}')
_NA = re.compile(r'<na>\s*[\[(](\w+)[\])]\s*</na>')


def _plain(t):
    return re.sub(r'<(na|cr)>.*?</\1> ?|<[^>]+>', '', t)


def first_line(chapter, verses):
    """(verse number, first words) of the line that opens the psalm itself, or None."""
    if chapter in FIRST_LINE:
        return FIRST_LINE[chapter]
    for v in verses[:4]:
        for m in _CAPS.finditer(_plain(v['text'])):
            if not _ROMAN.fullmatch(m.group()):
                return v['verse'], m.group()
    return None


def _start(s, words):
    """Where `words` open the psalm in s, outside any template; -1 if they do not."""
    pat = re.compile(r'(?<![\w<|=])' + re.escape(words) + r'(?![\w])')
    for m in pat.finditer(s):
        before = s[:m.start()]
        if before.count('{{') == before.count('}}'):
            return m.start()
    return -1


def split_title(rendered, words):
    """(title, psalm) halves of a rendered verse; ('', rendered) when the psalm opens it."""
    k = _start(rendered, words)
    if k <= 0 or not re.search(r'[^\W\d_]{2}', re.sub(r'<[^>]*>|⟦[^⟧]*⟧|\{\{[^{}]*\}\}', '', rendered[:k])):
        return '', rendered
    return rendered[:k].rstrip(), rendered[k:]


def title_labels(text, words):
    """The labels of the marks that stand in the title of a data verse that also opens the psalm."""
    k = _start(_NA.sub(lambda m: ' ' * len(m.group()), text), words)
    return set(_NA.findall(text[:k])) if k > 0 else set()
