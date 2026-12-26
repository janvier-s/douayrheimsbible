"""Wikisource page generator v2: page breaks and paragraphs from the OCR.

python3 -I scripts/wikisource/rh.py generate <repo> <book> <first-wiki-page> <outdir> [max-pages]

Builds one token stream for the book from odr-original (headings, verses,
annotations), aligns the sancta-scan OCR of each page to it, cuts the stream
at the page starts and opens a paragraph wherever the print indents a line.
Also writes report.txt: alignment quality per page and macron candidates.
"""
import unicodedata
from dataclasses import dataclass, field, replace
import json, os, re, sys
from pathlib import Path

from .sources import book_pages
from . import align as alignmod, config, pagebreaks, paths, psalter, sources, text, volume
from .overrides import (ANN_NUMBERS, ARGUMENT_LETTERS, ARGUMENT_TITLES, ARGUMENT_BREAKS, ARGUMENT_SPLIT, INNER_ARGUMENT_NOTES, SUMMARY_STARS,
                        SIDE_SC, PAREN_TITLES, OUTER_NOTES, INNER_NOTES, STAR_NOTES, NOTE_MARKS, NOTE_MARK_KEEP, CREND_AT, CATCHWORDS, SPLIT_WORDS,
                        SPLIT_NOTES, CARRIED_NOTES, SPLIT_SUMMARIES, SHIFT_OK, TRAILING_ARGUMENTS, ARGUMENT_ON_TITLE_PAGE, TRAILING_OPENINGS, TITLE_INTROS, UNMARKED_VERSES, FORCE_MERGE, NOTE_PARAGRAPHS, END_MATTERS, SC_MIXED,
                        CROSS_PAGE_MERGE, ANNOT_IN_VERSE)

# Module-level defaults let unit tests call helpers directly (e.g., setting generate.BOOK).
# main(argv) constructs an isolated BookRun per invocation with no shared mutable globals.
REPO = paths.REPO
BOOK, FIRST, OUT, MAXP = '', 0, None, 10 ** 6
CFG = config.from_dict('', {'first': 0, 'last': 0})
DATA = REPO / 'static/data/odr-original'


@dataclass
class BookRun:
    """Isolated per-book execution context for generate.main() (thread-safe, no leaked globals)."""
    repo: Path = paths.REPO
    book: str = ''
    first: int = 0
    out: Path | None = None
    maxp: int = 10 ** 6
    cfg: object = field(default_factory=lambda: config.from_dict('', {'first': 0, 'last': 0}))
    vol: volume.Volume = field(default_factory=volume.load)
    data: Path = paths.REPO / 'static/data/odr-original'
    ornaments: dict = field(default_factory=dict)
    commentary: dict = field(default_factory=dict)  # (chapter, verse): labels of the glosses set under the verse
    markdiff: list = field(default_factory=list)
    macron: list = field(default_factory=list)


load_books = sources.load_books
ITALIC_REF = re.compile(r'^\s*(<i>)?\s*[0-9]?\.?\s*[A-Z][a-zæ]*\.\s*[0-9]')
ROMAN = ['', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIIII', 'XV',
         'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII', 'XXIII', 'XXIIII', 'XXV', 'XXVI', 'XXVII', 'XXVIII']


# Where a book's stream also writes the start of the next book (its Argument or opening on a shared
# page): the sentinel marks the cut and becomes section labels per page (transclusion, WS:BIBLE).
SEC = '\ue004'
NEXT_IN_STREAM = {'1-corinthians': '2-corinthians', '1-thessalonians': '2-thessalonians', '1-timothy': '2-timothy',
                  '2-timothy': 'titus', 'titus': 'philemon', 'philemon': 'hebrews', 'judges': 'ruth', 'ruth': '1-kings',
                  '1-kings': '2-kings', '2-kings': '3-kings', '4-kings': '1-paralipomenon',
                  '1-paralipomenon': '2-paralipomenon', '1-peter': '2-peter', '1-john': '2-john', '2-john': '3-john'}


def next_in_stream(book_name):
    """The book whose start this book's stream writes on its last page, or None."""
    return (NEXT_IN_STREAM.get(book_name) or TRAILING_ARGUMENTS.get(book_name, {}).get('next')
            or TRAILING_OPENINGS.get(book_name, {}).get('next'))


def section_split(prev: str, nxt: str) -> str:
    return '<section end="' + prev + '" /><section begin="' + nxt + '" />'


_SPLIT = re.compile(r'<section end="([^"]+)" /><section begin="([^"]+)" />')


def wrap_sections(body: str) -> str:
    """A page that ends one book and starts the next: label both parts."""
    m = _SPLIT.search(body)
    if not m:
        return body
    return '<section begin="' + m.group(1) + '" />' + body + '<section end="' + m.group(2) + '" />'


# A chapter_pages book (books.json): the sentinel before each body chapter heading (and its side head)
# becomes a chapter section label per page, so the main namespace can give each chapter its own subpage.
CHSEC = ''
_CHSEC_AT = re.compile(CHSEC + r'(?=.*?\{\{Chapter\|(\d+)\|)', re.S)
# A titled article that stands between two chapters of a chapter_pages book (the 1609 OT's essays on the state
# of the Church in each age): its sentinel opens a label "<book>-essay<N>" (N, the chapter it precedes), so the
# essay gets its own main-namespace subpage instead of ending the chapter before it (owner 2026-12-05).
ESSAY = '\ue006'
_SENTINEL_AT = re.compile(ESSAY + '|' + _CHSEC_AT.pattern, re.S)


def chapter_sections(body: str, cur: str, book: str) -> tuple:
    """Turn the chapter sentinels on one page into labels "<book>-ch<N>" (N from the {{Chapter|N|…}} that
    follows). The page's labels run one after the other: cur (the label open at the top of the page:
    "<book>-intro" before chapter 1) up to the last chapter begun. Returns (body, label open at the end)."""
    first = cur

    def one(m):
        nonlocal cur
        if m.group(0) == ESSAY:
            ch = re.fullmatch(re.escape(book) + r'-ch(\d+)', cur)
            if not ch:
                raise ValueError(f'{book}: essay sentinel outside a chapter ({cur})')
            prev, cur = cur, f'{book}-essay{int(ch.group(1)) + 1}'
            return section_split(prev, cur)
        if not m.group(1):
            raise ValueError(f'{book}: chapter sentinel without a {{{{Chapter|N|…}}}} after it')
        prev, cur = cur, f'{book}-ch{m.group(1)}'
        return section_split(prev, cur)

    out = _SENTINEL_AT.sub(one, body)
    if CHSEC in out or ESSAY in out:
        raise ValueError(f'{book}: chapter sentinel without a {{{{Chapter|N|…}}}} after it')
    if out == body:
        return body, cur
    out = '<section begin="' + first + '" />' + out + '<section end="' + cur + '" />'
    # a chapter that opens the page: no empty section for the chapter before
    return re.sub(r'^<section begin="([^"]+)" /><section end="\1" />', '', out), cur


def chapter_shared_page(body: str, cur: str, book: str, nxt: str) -> tuple:
    """A chapter_pages book's last page, where the next book (its Argument or its opening) begins: the labels
    before the sentinel follow the chapters as usual; our part is closed with the chapter open at its top.
    When the next book merely begins its Argument, its part is labelled with its key; when it opens a chapter
    here (2 Peter 1 on 1 Peter's last page), its part carries that book's own chapter labels instead, so its
    chapter 1 keeps its text and its book page keeps what precedes it (the title)."""
    before, after = body.split(SEC, 1)
    before, cur = chapter_sections(before, cur, book)
    if not before.startswith('<section begin="'):
        before = f'<section begin="{cur}" />' + before
    if not before.endswith(f'<section end="{cur}" />'):
        before += f'<section end="{cur}" />'
    labelled, _ = chapter_sections(after, f'{nxt}-intro', nxt)
    if labelled != after:
        return f'{before}{labelled}', cur
    return f'{before}<section begin="{nxt}" />{after}<section end="{nxt}" />', cur


def chapter_word(book: str) -> str:
    """The print's word for a chapter in its headings: PSALME I. in the Psalms, CHAP. I. elsewhere."""
    return 'Psalme' if book == 'psalms' else 'Chap.'


# one-chapter books the print sets with no chapter heading
UNHEADED_BOOKS = {'prayer-of-manasses'}


def chapter_head(ch: int, book: str = '') -> str:
    """A body chapter heading with its {{Chapter}} anchor (#chapter_N, WS:BIBLE); the annotation heading has none."""
    if book in UNHEADED_BOOKS:  # the anchor and the chapter label only
        return '{{Chapter|' + str(ch) + '|}}'
    return '{{c|{{larger|{{sc|{{Chapter|' + str(ch) + '|' + chapter_word(book) + ' ' + to_roman(ch) + '.}}}}}}}}'


def to_roman(n: int) -> str:
    """16th/17th-century print Roman numerals (IIII for 4, XL for 40, up to 399 for Psalms/OT)."""
    if 0 <= n < len(ROMAN):
        return ROMAN[n]
    if n <= 0:
        return ''
    out = []
    for val, sym in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IIII'), (1, 'I')):
        while n >= val:
            out.append(sym)
            n -= val
    return ''.join(out)


SENT = text.SENT
DROPI = text.DROPI
# Woodcut initials, headpieces and tailpieces on Commons, from ornaments.py commons:
# initial 'book/ch' -> file, letter, imgsize; headpiece/tailpiece book -> file, width.
# Off unless books.json sets "ornaments": true for the book or --ornaments is given (owner: off for now).
ORN_JSON = str(paths.WS_REL / 'ornaments.json')
ORNAMENTS = {}


norm = text.wiki_word_key


def margin(side, text):
    return f'{{{{MarginNote|margin={side}|margin-width=65|text={text}}}}}'


# The sidenotes format (the default; books.json "sidenotes": false or [first, last] narrows it), after the validated 1610 Douai
# Old Testament pages (Page:1610_Douai_Old_Testament.pdf/336, /337): {{sidenotes begin}} …
# {{sidenotes end}} around the page, {{verse|chapter=ch|verse=v|align=float}}† at each verse with the
# print's dagger (the number floats in the left margin, as {{verseline}} sets it on the 1610 pages, but
# without {{verseline}}'s white background, which shows in dark mode; a chapter's first verse stays in
# its drop initial's fl=), and each note in {{outside L|…}} (left margin) or {{outside R|…}} (right,
# on the Page: and in the main namespace; the owner chose this over {{outside RL}}) right after its
# anchor in the text ("the * {{outside L|''Luc. 3, 31.''}} generation"). A note the print sets
# without an anchor (lectionary notes, headings, glosses like "Virginitie preferred") has none.
_NOTE_SENT = r'\{\{M(?:INNER|OUTER)\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\}'
RIGHT_NOTE = 'outside R'  # right on the Page: and in the main namespace (Template:Outside R)


def _positional(tpl_open, body, i):
    """Add 1= to the {{outside …|…}} opening at i when its text has a top-level '=' (it would
    otherwise be read as a named parameter)."""
    return text.template_has_top_eq(body, i + len(tpl_open))


def sidenotes_body(body, side_inner, side_outer, book=None, notes_after_word=False):
    """The page body in the sidenotes format (see above); the MINNER/MOUTER sentinels resolved.
    notes_after_word (a chapter_pages book): an unanchored note follows its word (_note_after_word).
    A verse in UNMARKED_VERSES keeps its anchor but gets no †, as the print has none."""
    # the anchor (* or ∷) goes before its note, as the 1610 pages set it; ∷ is raised like ‖
    body = re.sub(rf'((?:{_NOTE_SENT} ?)+)([*∷]) ?',
                  lambda m: ('{{sup|∷}}' if m.group(2) == '∷' else m.group(2)) + ' ' + m.group(1).rstrip() + ' ', body)
    body = re.sub(r' +(?=\n|$)', '', body)  # a note that ends a paragraph leaves no trailing space
    # the print's verse-start †; a chapter's first verse sits in its drop initial's fl= and has none
    def _dagger(m):
        c, v = (int(x) for x in re.findall(r'\d+', m.group(1)))
        return '{{verse|' + m.group(1) + '|align=float}}' + ('' if (book, c, v) in UNMARKED_VERSES else '† ')
    body = re.sub(r'\{\{verse\|(chapter=\d+\|verse=\d+)\}\}(?!\}) ?', _dagger, body)
    # a verse whose text opens with a stop: the print sets "†." (2 Par 7:5, 14:3; Prov 27:12)
    body = re.sub(r'(\{\{verse\|chapter=\d+\|verse=\d+\|align=float\}\}†) (?=[.,;:])', r'\1', body)
    tpl = {'left': '{{outside L|', 'right': '{{' + RIGHT_NOTE + '|'}
    body = body.replace('{{MINNER|', tpl[side_inner]).replace('{{MOUTER|', tpl[side_outer])
    for t in ('{{outside L|', '{{' + RIGHT_NOTE + '|'):
        for i in reversed([m.start() for m in re.finditer(re.escape(t), body)]):
            if _positional(t, body, i):
                body = body[:i + len(t)] + '1=' + body[i + len(t):]
    body = _drop_opening(body)
    body = _merge_close_verses(body, book)
    if notes_after_word:
        body = _note_after_word(body)
    # a line opening with * or # would become a list
    return re.sub(r'(?m)^([*#])', r'<nowiki/>\1', body)


_NOTE_RUN = re.compile(r"((?:\{\{outside (?:R?L|R)\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\})+)"
                       r"((?:[^\W_]|\{\{ls\}\})(?:[^\s{}<\[\]|']|\{\{ls\}\})*+)(?!['{<\[])")  # not into or out of an italic run
_ANCHOR_BEFORE = re.compile(r"(?:[*∷‖]|\{\{sup\|[^{}]*\}\}) ?$")


def _note_after_word(body):
    """A note with no anchor, set before the word it is beside ("Gospel. {{outside R|2.}}Secondly"),
    moves after that word ("Secondly{{outside R|2.}}"): a float before a line break stays on the line
    above, so in the reader's column it sat a line too high whenever the word wrapped (owner 2026-11-30).
    After the word it always floats on the word's line. A note after its anchor (*, ∷, ‖, a margin
    letter) stays where it is."""
    def one(m):
        if _ANCHOR_BEFORE.search(body[max(0, m.start() - 12):m.start()]):
            return m.group(0)
        return m.group(2) + m.group(1)
    return _NOTE_RUN.sub(one, body)


_DROP = re.compile(r'\{\{dropinitial\|([^{}|]+)\|fl=\{\{verse\|(chapter=\d+\|verse=\d+)\}\}\}\}')
_LEFT_NOTE = re.compile(r"\{\{outside L\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\} ?")
_ANY_OUTSIDE = re.compile(r"\{\{outside (?:R?L|R)\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\}")
_FLOAT_VERSE = re.compile(r'\{\{verse\|chapter=(\d+)\|verse=(\d+)\|align=float\}\}')
DROP_SPAN = 160  # print characters beside a drop initial (about its two lines in the reader's column)
MERGE_DROP_CHARS = 48   # verse 1 beside a drop initial sharing line 1 with verse 2 (e.g. Num 28:1–2 -> "1, 2")
MERGE_VERSE_CHARS = 50  # short verse sharing a line with the next verse (e.g. Num 27:15–16 -> "15, 16")
MERGE_CHAIN_CHARS = 55  # max cumulative chars for 3+ short verses on one line (e.g. 1 Thess 5:16–18)


def _visible_len(seg):
    s = _ANY_OUTSIDE.sub('', seg)
    s = re.sub(r'\{\{dropinitial\|([^{}|]+)(?:\|[^{}]*)?\}\}', r'\1', s)
    s = re.sub(r'\{\{sup\|[^{}]*\}\}', '', s)
    s = re.sub(r'\{\{sc\|([^{}]*)\}\}', r'\1', s)
    s = s.replace('{{ls}}', 's').replace(SC0, '').replace(SC1, '')
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r"''+", '', s)
    return len(' '.join(s.split()))


def _merge_close_verses(body, book=None):
    """Combine consecutive float verse numbers in the same paragraph that would overlap on the
    same rendered line (e.g. '1, 2' beside a drop initial or '15, 16' on a short verse). Every
    verse keeps its {{verse}} anchor; absorbed verses pass notext= so only the combined label prints."""
    def merge_para(para):
        ms = list(_FLOAT_VERSE.finditer(para))
        if len(ms) < 2:
            return para
        repls = {}
        i = 0
        while i < len(ms):
            ch = ms[i].group(1)
            vs = [ms[i].group(2)]
            cum = 0
            j = i
            while j + 1 < len(ms) and ms[j + 1].group(1) == ch:
                seg = para[ms[j].end():ms[j + 1].start()]
                seg_len = _visible_len(seg)
                if (book, int(ch), int(ms[j].group(2))) in FORCE_MERGE:  # found overlapping on the rendered page
                    cum += seg_len
                elif j == i:
                    limit = MERGE_DROP_CHARS if '{{dropinitial|' in seg else MERGE_VERSE_CHARS
                    if seg_len > limit:
                        break
                    cum = seg_len
                else:
                    if seg_len > 36 or cum + seg_len > MERGE_CHAIN_CHARS:
                        break
                    cum += seg_len
                j += 1
                vs.append(ms[j].group(2))
            if j > i:
                label = ', '.join(vs)
                repls[i] = f'{{{{verse|chapter={ch}|verse={vs[0]}|align=float|notext={label}}}}}'
                for k in range(i + 1, j + 1):
                    repls[k] = f'{{{{verse|chapter={ch}|verse={ms[k].group(2)}|align=float|notext=}}}}'
            i = j + 1
        if not repls:
            return para
        out, pos = [], 0
        for idx, m in enumerate(ms):
            if idx in repls:
                out.append(para[pos:m.start()] + repls[idx])
                pos = m.end()
        return ''.join(out) + para[pos:]
    return '\n\n'.join(merge_para(p) for p in body.split('\n\n'))


def _drop_opening(body):
    """A chapter's opening: the verse number comes out of the drop initial's fl= into the margin
    ({{verse|…|align=float}} before the initial), and a left note anchored in the lines beside the
    initial is set before it, since a float after the initial is pushed right by its width."""
    def rep(m):
        rest = body[m.end():]
        end = rest.find('\n')
        para = rest if end < 0 else rest[:end]
        notes = []
        for n in _LEFT_NOTE.finditer(para):
            # the drop word's N{{sc|d}} (drop_word_sc) is measured as one word, not 'N d'
            head = re.sub('^([A-ZÆŒ])(?:\\{\\{sc\\|([^{}]*)\\}\\}|' + SC0 + '([^' + SC1 + ']*)' + SC1 + ')',
                          lambda mm: mm.group(1) + (mm.group(2) or mm.group(3) or ''), para[:n.start()])
            if len(' '.join(text.wiki_to_plain(head).split())) > DROP_SPAN:
                break
            notes.append(n)
        # two or more such notes go in one {{outside L}}, one under the other: the second float would clear
        # below the first, and the initial, a later float, cannot rise above it (Genesis 1, owner 2026-12-05)
        kept = ''.join(n.group(0).rstrip() for n in notes)
        if len(notes) > 1:
            kept = '{{outside L|' + '{{br}}'.join(n.group(0).rstrip()[len('{{outside L|'):-2] for n in notes) + '}}'
        for n in reversed(notes):
            para = para[:n.start()] + para[n.end():]
        return (f'{{{{verse|{m.group(2)}|align=float}}}}{kept}{{{{dropinitial|{m.group(1)}}}}}', para, len(rest[:end]) if end >= 0 else len(rest))
    out, i = [], 0
    for m in _DROP.finditer(body):
        if m.start() < i:
            continue
        head, para, consumed = rep(m)
        out.append(body[i:m.start()] + head + para)
        i = m.end() + consumed
    return ''.join(out) + body[i:]


def sidenotes_page(wiki, run=None):
    cfg = run.cfg if run is not None else CFG
    s = cfg.sidenotes
    if isinstance(s, tuple):
        return s[0] <= wiki <= s[1]
    return bool(s)


# Small caps. The data writes <sc>IESVS</sc>; the print sets a full capital and small
# capitals ("Iesvs", "Marie"; "This is Iesvs the king of the iewes"; "For this is my
# blovd"). Each word is wrapped in two private-use sentinels, which norm() drops, so
# alignment and page splitting see plain words; sc_wiki() turns them into {{sc|...}}
# per page, merging neighbours. The word after a verse-1 drop cap stays in full capitals (owner 2026-11-26):
# no {{sc|…}}, including for sacred names at the opening. Later small caps are unchanged.
SC0, SC1 = '', ''
# Superscript margin letters (a, b, c, d): private-use sentinels dropped by norm(), so alignment
# and lemma indices see plain letters; emitted as {{sup|…}} per page.
SUP0, SUP1 = '\ue002', '\ue003'
_ML_NOTE = re.compile(r'^(?:<i>)?([a-d])(?:</i>)?\s+')
SC_NAMES = {'iesvs', 'iesv', 'iesu', 'marie', 'christ'}


def sc_marks(s, dropcap=False):
    # Collapse any accidental nested <sc><sc>…</sc></sc> tags before emitting small-cap sentinels.
    while '<sc><sc>' in s:
        s = re.sub(r'<sc><sc>(.*?)</sc></sc>', r'<sc>\1</sc>', s)
    def span(m):
        prefix = SENT.sub('', re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', '', s[:m.start()]))
        drop = dropcap and not re.search(r'[A-Za-zſ]', prefix)
        parts = re.split(r'(\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|⟦[^⟧]*⟧)', m.group(1))
        i = 0  # word index in the span, margin notes and sentinels skipped
        for k in range(0, len(parts), 2):
            out = []
            for w in parts[k].split(' '):
                mm = re.match(r'^([^\wſ]*)([\wſ]+)(.*)$', w)
                if not mm:
                    out.append(w)
                    continue
                core = mm.group(2)
                if (drop and i == 0) or not (core.isupper() or core.islower()):
                    out.append(w)  # the drop-cap word, or a mixed-case word ("For"): not small caps
                else:
                    low = core.lower()
                    if core.isupper() and (i == 0 or low in SC_NAMES):
                        low = low[0].upper() + low[1:]
                    out.append(mm.group(1) + SC0 + low + SC1 + mm.group(3))
                i += 1
            parts[k] = ' '.join(out)
        return ''.join(parts)
    return re.sub(r'<sc>(.*?)</sc>', span, s)


RH = re.compile(r'\{\{rh\|((?:[^{}]|\{\{[^{}]*\}\})*)\}\}')
_CAPS = re.compile(r"[A-Z]{2,}[.,:;]?")
_ROMAN = re.compile(r"[IVXLC]+[.,:;]?")


def _rh_side(cell):
    """Runs of capital words become capitalized small caps; Roman numerals inside a run stay capitals."""
    toks, out, run = cell.split(' '), [], []
    for tok in toks + [None]:
        if tok is not None and (_CAPS.fullmatch(tok) and not (run and _ROMAN.fullmatch(tok)) or run and _ROMAN.fullmatch(tok)):
            run.append(tok if run and _ROMAN.fullmatch(tok) else tok[0] + tok[1:].lower())
            continue
        if run:
            out.append('{{sc|' + ' '.join(run) + '}}')
            run = []
        if tok is not None:
            out.append(tok)
    return ' '.join(out)


def rh_small_caps(text, title_cap=False):
    """Running heads in small caps (owner 2026-11-21): the title in the middle all lowercase
    (1582 NT) or capitalized when title_cap=True (1609 OT, e.g. {{sc|Nvmeri.}}), the side
    words (CHA., HOLY) capitalized, Roman numerals kept as capitals."""
    def one(m):
        parts = re.split(r'\|(?![^{]*\}\})', m.group(1))
        if len(parts) != 3:
            return m.group(0)
        a, b, c = parts
        if re.search(r'[A-Z]{2}', b) and '{{' not in b:
            b = _rh_side(b) if title_cap else ('{{sc|' + b.lower() + '}}')
        side = lambda x: x if '{{' in x else _rh_side(x)
        return '{{rh|' + side(a) + '|' + b + '|' + side(c) + '}}'
    return RH.sub(one, text)


def sc_wiki(s):
    s = re.sub(SC1 + r'([^\w{}<>\n' + SC0 + SC1 + ']*)' + SC0, r'\1', s)
    return s.replace(SC0, '{{sc|').replace(SC1, '}}')


def drop_initial(s, ch=None, run=None):
    """The first letter of a chapter's verse 1 is a drop cap: {{dropinitial|T}}HE. The verse
    number goes inside the float (fl=), or the floated cap lands before it: "T1AKE". With
    the chapter's woodcut on Commons, the cap is that image and the letter its alt text."""
    book_name = run.book if run is not None else BOOK
    ornaments = run.ornaments if run is not None else ORNAMENTS
    orn = ornaments.get('initial', {}).get(f'{book_name}/{ch}')
    parts = re.split(r'(\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|⟦[^⟧]*⟧|<[^>]*>|' + SUP0 + r'[a-d]' + SUP1 + r')', s)
    for k in range(0, len(parts), 2):
        m = re.search(r'[A-Za-zæœ]', parts[k])
        if m:
            fl = ''
            for j in range(1, k, 2):
                if parts[j].startswith('{{verse|'):
                    fl, parts[j] = '|fl=' + parts[j], ''
            img = ''
            if orn:
                if orn['letter'] != m.group(0).upper():
                    print(f'warning: {book_name} {ch}: woodcut {orn["letter"]}, data starts {m.group(0)}')
                img = f"|image={orn['file']}|imgsize={orn['imgsize']}"
            parts[k] = parts[k][:m.start()] + '{{dropinitial|' + m.group(0) + img + fl + '}}' + parts[k][m.end():]
            break
    out = ''.join(parts)
    if run is not None and run.vol.drop_word_sc:
        out = drop_word_sc(out)
    return out


_DROP_WORD = re.compile(r'(\{\{dropinitial\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\})'
                        r'(?:([A-ZÆŒ])([A-ZÆŒ]+)|( ?)' + SC0 + r'([A-ZÆŒ])([^' + SC1 + r']+)' + SC1 + ')')


def drop_word_sc(s):
    """The opening word after a drop initial: its next letter a capital, the rest small caps, as the
    1609 print sets it (owner 2026-11-29): {{dropinitial|A}}N{{sc|d}}, {{dropinitial|A}}L{{sc|beit}}. When
    the initial is a word of its own ('I HAVE'), the next word takes that form: {{dropinitial|I}} H{{sc|ave}}."""
    def one(m):
        if m.group(2):
            return m.group(1) + m.group(2) + SC0 + m.group(3).lower() + SC1
        return m.group(1) + m.group(4) + m.group(5) + SC0 + m.group(6).lower() + SC1
    return _DROP_WORD.sub(one, s, count=1)


to_ls = text.ls_to_wiki


# A run of all-caps words (2+ letters each) in running text or a margin note: the print's
# small capitals. Not a template name ({{MINNER|), a roman numeral or a heading word.
CAPS_RUN = re.compile(r"(?<![\w{])(?<!\{\{)([A-ZÆŒ]{2,}(?:[ ][A-ZÆŒ]{2,})*)(?![\wſ|])")
CAPS_SKIP = re.compile(r'^(?:[IVXLC]+|CHAP|CHA|ANNOT|ANNOTATIONS|SS)$')  # SS. (Saints): an abbreviation in capitals
GREEK = re.compile(r'[\u0370-\u03ff\u1f00-\u1fff](?:[^A-Za-z{}|\n\']*[\u0370-\u03ff\u1f00-\u1fff])?')
HEBREW = re.compile(r'[\u0590-\u05ff](?:[^A-Za-z<>{}|\n\']*[\u0590-\u05ff])?')
ARAMAIC_RUNS = {'מרן אתה', 'אתא מרן'}


def caps_to_sc(s):
    """Wraps all-caps words in <sc>…</sc> for sc_marks (IESVS -> {{sc|Iesvs}}); <sc> spans and
    template names are left alone. No long-s is added inside: capitals have none (owner 2026-11-21)."""
    def run(m):
        words = m.group(1).split(' ')
        out, cur = [], []
        for w in words + [None]:
            if w is None or CAPS_SKIP.match(w):
                if cur:
                    out.append('<sc>' + ' '.join(cur) + '</sc>')
                    cur = []
                if w is not None:
                    out.append(w)
            else:
                cur.append(w)
        return ' '.join(out)
    parts = re.split(r'(<sc>.*?</sc>)', s)
    return ''.join(p if p.startswith('<sc>') else CAPS_RUN.sub(run, p) for p in parts)


def greek_lang(s):
    """Greek runs (first to last Greek letter) in {{lang|grc|…}}; italics and punctuation stay put."""
    return GREEK.sub(lambda m: '{{lang|grc|' + m.group(0) + '}}', s)


def hebrew_lang(s):
    """Hebrew/Aramaic runs in {{lang|he|…}} (or {{lang|arc|…}} for Aramaic); italics and punctuation stay put."""
    return HEBREW.sub(
        lambda m: '{{lang|' + ('arc' if m.group(0) in ARAMAIC_RUNS else 'he') + '|' + m.group(0) + '}}',
        s,
    )


def tidy_space(s):
    """No space before ) , . ; : and none after ( (lint W-space); line breaks are kept."""
    return re.sub(r'  +', ' ', re.sub(r'\( +', '(', re.sub(r' +([),.;:])', r'\1', s)))


def finish(s, dropcap=False, ch=None, caps=True, run=None):
    s = s.replace('⊢', '⊣')
    s = sc_marks(caps_to_sc(s) if caps else s, dropcap)
    if dropcap:
        # The word after a drop initial stays in plain capitals (owner 2026-11-26):
        # {{dropinitial|T}}HE, {{dropinitial|A}}ND — no {{sc|…}}, no exceptions.
        s = drop_initial(s, ch, run=run)
    s = greek_lang(s)
    s = hebrew_lang(s)
    s = re.sub(r'</?i>', "''", s)
    s = re.sub(r'</?alt>', '', s)  # variant readings: the print's ` ' marks stay in the text
    return s.replace('<br>', '<br/>')


def tokens_of(txt, **meta):
    """Splits rendered wikitext into word tokens; templates stick to the next word."""
    toks, cur = [], ''
    i, n = 0, len(txt)
    while i < n:
        if txt.startswith('{{', i):
            j = text.scan_template(txt, i)
            cur += txt[i:j]
            i = j
            continue
        c = txt[i]
        if c == ' ':
            if cur and norm(cur):
                toks.append(cur); cur = ''
            elif cur:
                cur += ' '
        else:
            cur += c
        i += 1
    if cur.strip():
        if toks and not norm(cur):
            # trailing template or mark sticks to the word; a trailing number keeps its space ("c. 3")
            toks[-1] += (' ' if re.match(r"\s*(?:'')?\d", cur) else '') + cur
        else:
            toks.append(cur)
    return [dict(text=t, norm=norm(t), **meta) for t in toks]


def render_argument_paras(intro, roman, mark_fn, run=None):
    """Render an Argument intro's paragraphs, interleaving margin notes outside italic runs."""
    paras = []
    for k, ptext in enumerate(re.split(r'\n\n|<br/?>', intro['text'])):
        ptext = re.sub(r'\s*<mn>([^<]*)</mn>\s*', lambda m: ' ⟦mn' + m.group(1) + '⟧', ptext.strip())
        out = ''
        for j, seg in enumerate(re.split(r'</?i>', ptext)):
            lead, core, trail = re.match(r'^((?:\s|⟦[^⟧]*⟧)*)(.*?)((?:\s|⟦[^⟧]*⟧)*)$', seg, re.S).groups()
            if core:
                core = core if (j % 2) != roman else f"''{core}''"
            out += lead + core + trail
        parts = re.split(r'(⟦mn[^⟧]*⟧ ?)', out)
        for q in range(1, len(parts), 2):
            m = re.match(r'⟦mn([^⟧]*)⟧', parts[q])
            ital = len(re.findall(r"(?<!')''(?!')", ''.join(parts[:q]))) % 2
            parts[q] = ("''" if ital else '') + mark_fn(m) + ("''" if ital else '')
        out = re.sub(r"(?<!')''''(?!')", '', ''.join(parts))
        out = re.sub(r"^''(\{\{dropinitial\|[^{}]*\}\})", r"\1''", finish(out, dropcap=(k == 0), run=run))
        out = re.sub(r'\s+([),.;:])', r'\1', re.sub(r'\(\s+', '(', out))
        paras.append(re.sub(r'[ \t]*\n[ \t]*|  +', ' ', out).strip())
    return paras


def trailing_argument(prev_book, data_dir, run=None):
    """The two halves of a TRAILING_ARGUMENTS Argument: (head, intro before the cut, intro after the cut,
    the carried end of the split margin note or '')."""
    ta = TRAILING_ARGUMENTS[prev_book]
    b2 = json.loads((data_dir / f"{ta['next']}.json").read_text())
    src = b2['intros'][ta.get('intro', 0)]
    cut = len(src['text']) if ta['cut'] is None else src['text'].index(ta['cut'])  # None: the whole Argument
    notes = src.get('notes', [])
    head_txt, tail_txt = src['text'][:cut].rstrip(), src['text'][cut:]
    if head_txt.count('<i>') > head_txt.count('</i>'):  # the cut falls inside an italic run: close and reopen it
        head_txt, tail_txt = head_txt + '</i>', '<i>' + tail_txt
    n_first = len(notes) if ta['cut'] is None else ta['notes']
    first = {'text': head_txt, 'notes': notes[:n_first]}
    rest = {'text': tail_txt, 'notes': notes[n_first:]}
    carried = ''
    if ta.get('split_note'):
        before, (pfx, sfx, full) = ta['split_note']
        nt = notes[ta['notes'] - 1]['text']
        i = nt.index(before + full) + len(before) + len(full)
        clean = full.replace('ſ', 's')
        carried = f'{{{{hwe|{to_ls(sfx)}|{to_ls(full)}|title={clean}}}}}' + nt[i:]
    head = '{{rule|80%}}\n\n' + '\n'.join(f'{{{{c|{{{{{size}|{line}}}}}}}}}' if size else f'{{{{c|{line}}}}}' for size, line in ta['lines'])
    return head, first, rest, carried


def trailing_rest_paras(prev_book, data_dir, run=None):
    """The paragraphs of a TRAILING_ARGUMENTS Argument after the cut: above the next book's title, or
    on its own page when the next book has an argument_page (Job p. 1060, wiki 1080)."""
    _, _, rest, carried = trailing_argument(prev_book, data_dir, run=run)
    if not rest['text'].strip():  # the whole Argument stood on the previous book's last page (cut None)
        return []
    paras = render_argument_paras(rest, TRAILING_ARGUMENTS[prev_book].get('roman', 1), argument_mark(rest['notes'], run=run), run=run)
    paras[0] = re.sub(r"^\{\{dropinitial\|([^}]*)\}\}('')?", r"\2\1", paras[0])  # no drop initial mid-Argument
    if carried:
        paras[0] = '<noinclude>{{MOUTER|' + finish(carried, run=run) + '}}</noinclude>' + paras[0]  # joined on the page before
    for k in TRAILING_ARGUMENTS[prev_book].get('rule_paras', []):  # a ruled-off paragraph with its own initial
        paras[k] = '{{rule|80%}}\n\n' + re.sub(r"^('')?(\w)", lambda m: '{{dropinitial|' + m.group(2) + '}}' + (m.group(1) or ''), paras[k])
    return paras


def argument_mark(notes, run=None):
    """mark_fn for render_argument_paras: a citation note (italic or numbered) stands inside when the
    volume sets unstarred references there, else outside."""
    it = iter(notes)
    def mark(m):
        n = next(it)
        t = n['text']
        is_in = (run is not None and run.vol.unstarred_refs
                 and (t.startswith('<i>') or bool(re.match(r'^\d+\.', t))))
        if n.get('star'):  # the print's * in the text (Cant Argument, wiki 334)
            return ('{{MINNER|' if is_in else '{{MOUTER|') + finish(margin_star(t, run), run=run) + '}}* '
        return ('{{MINNER|' if is_in else '{{MOUTER|') + finish(t, run=run) + '}}'
    return mark


def opening_cut(T, cut, where=''):
    """Index in token list T just past the words of `cut` (matched by word key), which must occur once."""
    keys = [norm(w) for w in cut.split()]
    tk = [t['norm'] for t in T]
    hits = [j + len(keys) for j in range(len(tk) - len(keys) + 1) if tk[j:j + len(keys)] == keys]
    if not hits:  # the cut ends a token that is one template (a chapter summary): the token whose text ends with it
        hits = [j + 1 for j, t in enumerate(T) if re.sub(r"(?:''|\}\})+$", '', t['text'].rstrip()).endswith(cut)]
    if len(hits) != 1:
        raise ValueError(f'TRAILING_OPENINGS {where}: cut {cut!r} found {len(hits)} times in the stream')
    return hits[0]


def load_book(data_dir, name):
    """A book's data and its annotations by chapter, as main() reads them."""
    book = json.loads((data_dir / f'{name}.json').read_text())
    book['chapters'] = [c for c in book['chapters'] if c.get('chapter') != 0]
    ann = {}
    for f in sorted((data_dir / name / 'annotations').glob('*.json')):
        a = json.loads(f.read_text()); ann[a['chapter']] = a['annotations']
    return book, ann


def opening_split(prev_book, run):
    """TRAILING_OPENINGS: the next book's stream, cut where prev_book's last page ends: (the tokens printed on
    that page, opened by the section sentinel; the rest, which the next book's own pages carry)."""
    op = TRAILING_OPENINGS[prev_book]
    nxt = op['next']
    sub = replace(run, book=nxt, cfg=config.book(nxt, run.repo), markdiff=[], macron=[])
    book, ann = load_book(run.data, nxt)
    T = build_stream(book, ann, run=sub, openings=False)
    head, rest = split_opening(T, op['cut'], f'{prev_book} -> {nxt}')
    head[0]['text'] = SEC + head[0]['text']
    return head, rest


def split_opening(T, cut, where):
    """T cut after `cut` into (head, rest), copies. chapter_pages: when the title's chapter-1 sentinel falls on the
    head but the chapter heading does not, the sentinel moves to the heading, so chapter 1's label opens there
    (the title and an intro before it stay with the book page)."""
    i = opening_cut(T, cut, where)
    head, rest = [dict(t) for t in T[:i]], [dict(t) for t in T[i:]]
    if any(CHSEC in t['text'] for t in head) and not any('{{Chapter|' in t['text'] for t in head):
        for t in head:
            t['text'] = t['text'].replace(CHSEC, '')
        k = next(k for k, t in enumerate(rest) if '{{Chapter|' in t['text'])
        rest[k]['text'] = CHSEC + rest[k]['text']
    return head, rest


def build_stream(book, ann, run=None, openings=True):
    """openings=False: leave out the next book's opening (TRAILING_OPENINGS) at the end of the stream."""
    book_name = run.book if run is not None else BOOK
    ornaments = run.ornaments if run is not None else ORNAMENTS
    cfg = run.cfg if run is not None else CFG
    data_dir = run.data if run is not None else DATA
    S = []
    title_chsec = False  # chapter_pages: the book title took chapter 1's label sentinel
    for chap in book['chapters']:
        ch = chap['chapter']
        if ch == 1:
            hp = ornaments.get('headpiece', {}).get(book_name)
            if cfg.title_lines is not None:
                title_wiki = '\n'.join(f'{{{{c|{{{{{size}|{line}}}}}}}}}' if size else f'{{{{c|{line}}}}}' for size, line in cfg.title_lines)
            elif book_name == 'acts':
                ch_note = (chap.get('summary_notes') or [{}])[0].get('text', '')
                title_wiki = '{{MOUTER|' + finish(ch_note, run=run) + '}}\n{{c|{{xx-larger|THE ACTES OF THE}}}}\n{{c|{{x-larger|APOSTLES.}}}}'
            elif book_name == 'romans':
                ch_note = (chap.get('summary_notes') or [{}])[0].get('text', '')
                note_str = ('{{MOUTER|' + finish(ch_note, run=run) + '}}\n') if ch_note else ''
                title_wiki = note_str + '{{c|{{xx-larger|THE EPISTLE OF}}}}\n{{c|{{x-larger|PAVL THE APOSTLE}}}}\n{{c|{{larger|TO THE ROMANES.}}}}'
            elif book_name in ('1-corinthians', '1-thessalonians'):
                title_wiki = '{{c|{{xx-larger|THE FIRST EPISTLE}}}}\n{{c|{{x-larger|OF PAVL TO THE}}}}\n{{c|{{larger|' + cfg.title_end + '}}}}'
            elif book_name == '1-timothy':
                title_wiki = '{{c|{{xx-larger|THE FIRST}}}}\n{{c|{{x-larger|EPISTLE OF PAVL TO}}}}\n{{c|{{larger|' + cfg.title_end + '}}}}'
            elif book_name == '2-timothy':
                title_wiki = '{{c|{{xx-larger|THE SECOND}}}}\n{{c|{{x-larger|EPISTLE OF PAVL TO}}}}\n{{c|{{larger|' + cfg.title_end + '}}}}'
            elif book_name == 'philemon':
                title_wiki = ''
            elif book_name == 'titus':
                title_wiki = '{{c|{{xx-larger|THE EPISTLE}}}}\n{{c|{{larger|OF PAVL TO TITVS.}}}}'
            elif book_name == 'hebrews':
                title_wiki = '{{c|{{xx-larger|THE EPISTLE}}}}\n{{c|{{x-larger|OF PAVL THE APOSTLE}}}}\n{{c|{{larger|' + cfg.title_end + '}}}}'
            elif book_name == 'james':
                intro = book['intros'][1]
                ch_note, _, _ = intro['text'].partition('\n\n')
                note_str = ('{{MOUTER|' + finish(ch_note, run=run) + '}}\n') if ch_note else ''
                title_wiki = note_str + '{{c|{{xx-larger|THE CATHOLIKE}}}}\n{{c|{{x-larger|EPISTLE OF IAMES}}}}\n{{c|{{larger|' + cfg.title_end + '}}}}'
            elif book_name == '1-peter':
                title_wiki = '{{c|{{xx-larger|THE FIRST EPISTLE}}}}\n{{c|{{x-larger|OF PETER THE APOSTLE.}}}}'
            elif book_name == '1-john':
                title_wiki = '{{c|{{xx-larger|THE FIRST}}}}\n{{c|{{x-larger|EPISTLE OF IOHN}}}}\n{{c|{{larger|THE APOSTLE.}}}}'
            elif book_name == 'jude':
                title_wiki = '{{c|{{xx-larger|THE CATHOLIKE}}}}\n{{c|{{x-larger|EPISTLE OF IVDE}}}}\n{{c|{{larger|THE APOSTLE.}}}}'
            elif book_name == 'apocalypse':
                title_note = 'The Church readeth this booke at Mattins frō the 3. Sonday after Eaſter vnto the 4.'
                note_str = '{{MOUTER|' + finish(title_note, run=run) + '}}\n'
                title_wiki = note_str + '{{c|{{xx-larger|THE APOCALYPSE}}}}\n{{c|{{x-larger|OF IOHN THE APOSTLE.}}}}'
            elif book_name in ('2-peter', '2-john', '3-john'):
                title_wiki = ''
            elif book_name == '2-corinthians':
                title_wiki = '{{c|{{xx-larger|THE SECOND}}}}\n{{c|{{x-larger|EPISTLE OF PAVL TO THE}}}}\n{{c|{{larger|' + cfg.title_end + '}}}}'
            elif book_name == '2-thessalonians':
                title_wiki = '{{c|{{xx-larger|THE SECOND}}}}\n{{c|{{x-larger|EPISTLE OF PAVL TO}}}}\n{{c|{{larger|THE ' + cfg.title_end + '}}}}'
            elif book_name in ('galatians', 'ephesians', 'philippians', 'colossians'):
                title_wiki = '{{c|{{xx-larger|THE EPISTLE}}}}\n{{c|{{x-larger|OF PAVL TO THE}}}}\n{{c|{{larger|' + cfg.title_end + '}}}}'
            elif book_name == 'matthew':
                title_wiki = '{{c|{{xxx-larger|THE HOLY GOSPEL}}}}\n{{c|{{larger|OF IESVS CHRIST ACCOR-}}}}\n{{c|' + cfg.title_end + '}}'
            else:
                title_wiki = '{{c|{{xx-larger|THE HOLY GOSPEL}}}}\n{{c|{{x-larger|OF IESVS CHRIST ACCOR-}}}}\n{{c|{{larger|' + cfg.title_end + '}}}}'
            if title_wiki:
                prev = next((k for k, v in TRAILING_ARGUMENTS.items() if v['next'] == book_name), None)
                if prev and cfg.argument_page is None:  # the rest of an Argument begun on the previous book's last page
                    for p_ in trailing_rest_paras(prev, data_dir, run=run):
                        tt_p = tokens_of(p_, ch=ch, kind='intro')
                        tt_p[0]['block'] = True
                        S += tt_p
                if book_name == '4-kings' and book.get('intros'):
                    intro4 = book['intros'][0]
                    head4 = "{{c|{{x-larger|THE ARGVMENT OF THE}}}}\n{{c|{{larger|FOVRTH BOOKE OF KINGES.}}}}"
                    notes4 = iter(n['text'] for n in intro4.get('notes', []))
                    paras4 = render_argument_paras(intro4, 0, lambda m: '{{MOUTER|' + finish(next(notes4), run=run) + '}}', run=run)
                    tt_arg4 = tokens_of(head4 + '\n\n' + paras4[0], ch=ch, kind='intro')
                    tt_arg4[0]['block'] = True
                    S += tt_arg4
                    for p4 in paras4[1:]:
                        tt_p4 = tokens_of(p4, ch=ch, kind='intro')
                        tt_p4[0]['block'] = True
                        S += tt_p4
                # chapter_pages: the book title opens chapter 1's subpage, so its chapter label begins here
                # (a one-chapter book keeps its title unlabelled: it has no chapter subpage, and its title
                # stands in for the chapter heading, so there is no {{Chapter|N}} for the label to follow)
                title_chsec = run is not None and run.cfg.chapter_pages and len(book['chapters']) > 1
                tt = tokens_of((CHSEC if title_chsec else '') + title_wiki, block=True, ch=ch, kind='title')
                if hp:  # the woodcut band above the book title, riding on the title's first word
                    tt[0]['text'] = f"{{{{c|[[File:{hp['file']}|{hp['width']}]]}}}}\n" + tt[0]['text']
                S += tt
                for ii in TITLE_INTROS.get(book_name, ()):  # an intro printed under the title, before chapter 1
                    t_intro = book['intros'][ii]
                    for p_ in render_argument_paras(t_intro, 1, argument_mark(t_intro.get('notes', []), run=run), run=run):
                        tt_p = tokens_of(p_, ch=ch, kind='intro')
                        tt_p[0]['block'] = True
                        S += tt_p
                if book_name == 'hebrews':
                    intro = book['intros'][1]
                    notes = intro.get('notes', [])
                    note_tpls = {
                        1: '{{MOUTER|' + finish(notes[0]['text'], run=run) + '}}',
                        2: '{{MINNER|' + finish(notes[1]['text'], run=run) + '}}* ',
                        3: '{{MOUTER|' + finish(notes[2]['text'], run=run) + '}}',
                    }
                    ptext = intro['text']
                    for m_num, tpl in note_tpls.items():
                        ptext = re.sub(rf'<mn>\[{m_num}\]</mn>\s*', tpl, ptext)
                    ptext = finish(ptext, run=run)
                    tt_intro = tokens_of(ptext, ch=ch, kind='intro')
                    tt_intro[0]['block'] = True
                    S += tt_intro
                if book_name == 'james':
                    intro = book['intros'][1]
                    _, _, ptext = intro['text'].partition('\n\n')
                    notes = intro.get('notes', [])
                    note_tpls = {
                        1: '{{MOUTER|' + finish(notes[0]['text'], run=run) + '}}',
                        2: '{{MOUTER|' + finish(notes[1]['text'], run=run) + '}}* ',
                    }
                    for m_num, tpl in note_tpls.items():
                        ptext = re.sub(rf'<mn>\[{m_num}\]</mn>\s*', tpl, ptext)
                    ptext = finish(ptext, run=run)
                    tt_intro = tokens_of(ptext, ch=ch, kind='intro')
                    tt_intro[0]['block'] = True
                    S += tt_intro
        def _emit_article(art, head_lines=None, essay=False):
            if head_lines:  # an end matter's title, line by line as printed (END_MATTERS)
                art_head = '\n'.join(f'{{{{c|{{{{{size}|{line}}}}}}}}}' if size else f'{{{{c|{line}}}}}'
                                     for size, line in head_lines)
            elif book_name == '3-kings' and ch == 7:
                art_head = (
                    "{{rule|80%}}\n\n"
                    "{{c|{{x-larger|THE CONTINVANCE OF THE CHVRCH}}}}\n"
                    "{{c|{{larger|AND RELIGION IN THE FOVRTH AGE: FROM}}}}\n"
                    "{{c|{{larger|the parting of Iſrael out of Ægypt, to the fundation}}}}\n"
                    "{{c|{{larger|of the Temple. The ſpace of 480. yeares.}}}}"
                )
            elif art.get('title'):
                art_head = '{{c|{{larger|' + finish(art['title'], run=run) + '}}}}'
            else:  # an untitled paragraph inside a chapter (Esther 10: S. Jerome's note before the Greek parts)
                art_head = ''
            # Group any unanchored '◦' margin notes with the immediately following numbered marker
            # so they are emitted at their place without shifting later numbered <mn>[N]</mn> notes.
            art_by_marker, pending_unanchored = {}, []
            for n in art.get('notes', []):
                mk = str(n.get('marker', ''))
                if mk in ('', '◦'):
                    pending_unanchored.append(n)
                else:
                    art_by_marker[mk] = pending_unanchored + [n]
                    pending_unanchored = []
            def _art_mark(m, _map=art_by_marker):
                mk = m.group(1).strip('[]')
                items = _map.get(mk, [])
                out = []
                for an in items:
                    t = an['text']
                    if not t:
                        continue
                    if an.get('star'):  # the print's * in the text, the starred citation inside (3 Kings 7, p. 734 '* Sauiours')
                        out.append('{{MINNER|' + finish(margin_star(t, run), run=run) + '}}* ')
                        continue
                    is_in = bool(ITALIC_REF.match(t)) or (
                        run is not None and run.vol.unstarred_refs
                        and (t.startswith('<i>') or bool(re.match(r'^\d+\.', t)))
                        and not re.fullmatch(r'\d+\.?', t.strip())  # a bare item number ('1.') sits outside (1 Par 2)
                    )
                    side = 'MINNER' if is_in else 'MOUTER'
                    out.append(f'{{{{{side}|' + finish(t, run=run) + '}}')
                return ''.join(out)
            art_paras = render_argument_paras(art, 0 if (book_name == '3-kings' and ch == 7) else 1, _art_mark, run=run)
            if essay and art_head:
                art_head = ESSAY + art_head
            if art_paras:
                tt0 = tokens_of((art_head + '\n\n' if art_head else '') + art_paras[0], ch=ch, kind='ann')
                tt0[0]['block'] = True
                S.extend(tt0)
                for ap in art_paras[1:]:
                    ttp = tokens_of(ap, ch=ch, kind='ann')
                    ttp[0]['block'] = True
                    S.extend(ttp)
        # an article stands before its chapter, or (after_verse) after that verse of it
        arts = chap.get('articles', []) if (run is not None and run.vol.render_articles) else []
        for art in arts:
            if art.get('after_verse') is None:
                _emit_article(art, essay=(run.cfg.chapter_pages and ch > 1 and bool(art.get('title'))
                                          and not art['title'].startswith('ANNOTATIONS')))
        if book_name != 'philemon' and not (book_name in ('2-peter', '2-john', '3-john', 'jude') and ch == 1):
            if (book_name == 'acts' or book_name == 'romans') and ch == 1:
                side = (chap.get('summary_notes') or [{}, {}])[1].get('text', '') if book_name == 'acts' else ''
            else:
                side = (chap.get('summary_notes') or [{}])[0].get('text', '')
            head = ''
            if side and not ITALIC_REF.match(side):
                # "THE THIRD part": both words in small caps; "THE fourth part": the lower-case word stays roman
                m = re.match(r'(\S+(?: [A-Z]{2,}\b)?)(.*)', finish(side, caps=False, run=run))  # the side head sets its own small caps (SIDE_SC)
                head = '{{MOUTER|{{sc|' + m.group(1).capitalize() + '}}' + SIDE_SC.get((book_name, ch), lambda x: x)(m.group(2)) + '}}'
            chsec = run is not None and run.cfg.chapter_pages and not title_chsec  # else the title began the label
            title_chsec = False
            S += tokens_of((CHSEC if chsec else '') + head + chapter_head(ch, book_name), block=True, ch=ch, kind='chap')
            s = re.sub(r'<na>(?:\[\d+\]|\([a-z]\)(?:\[\d+\])?)</na>\s*', '', chap.get('summary', '')).strip()
            for w in SUMMARY_STARS.get((book_name, ch), []):
                s = s.replace(w, '* ' + w, 1)
            refs = [n['text'] for n in chap.get('summary_notes', []) if ITALIC_REF.match(n['text'])]
            pre = ''.join('{{MINNER|' + f"''{finish(r, run=run)}''" + '}}' for r in refs)
            if s:
                sp = SPLIT_SUMMARIES.get((book_name, ch))
                if isinstance(sp, tuple):  # (text before the word, (first part, rest, whole word)): split inside a word
                    before, (pfx, sfx, full) = sp
                    k = s.index(before + full) + len(before)
                    title = full.replace('ſ', 's')
                    S += tokens_of(pre + SUMMARY_OPEN + "''" + finish(s[:k].rstrip(), run=run) + ' {{hws|' + to_ls(pfx) + '|' + to_ls(full)
                                   + '|title=' + title + "}}''}}", block=True, ch=ch, kind='summary')
                    S += tokens_of(SUMMARY_CONT_OPEN + "''{{hwe|" + to_ls(sfx) + '|' + to_ls(full) + '|title=' + title + '}}'
                                   + finish(s[k + len(full):], run=run) + "''}}", block=True, ch=ch, kind='summary_cont')
                elif sp and sp in s:
                    k = s.index(sp) + len(sp)
                    S += tokens_of(pre + SUMMARY_OPEN + "''" + finish(s[:k].rstrip(), run=run) + "''}}", block=True, ch=ch, kind='summary')
                    S += tokens_of(SUMMARY_CONT_OPEN + "''" + finish(s[k:].lstrip(), run=run) + "''}}", block=True, ch=ch, kind='summary_cont')
                else:
                    S += tokens_of(pre + SUMMARY_OPEN + "''" + finish(s, run=run) + "''}}", block=True, ch=ch, kind='summary')
        anns = ann.get(ch, [])
        anns_done = False

        def _emit_annotations():
            nonlocal S
            if book_name in ('philemon', '2-john', 'jude'):
                S += tokens_of('{{c|{{larger|ANNOT.}}|class=dro-annot-head}}', block=True, ch=ch, kind='annhead')
            else:
                S += tokens_of('{{c|{{larger|A N N O T A T I O N S}}}} {{c|class=dro-annot-head|{{sc|' + chapter_word(book_name) + ' ' + to_roman(ch) + '.}}}}', block=True, ch=ch, kind='annhead')
            for ai, a in enumerate(anns):
                at = tokens_of(finish(render_annotation(a, ch, ai, run=run), run=run), ch=ch, kind='ann', ann=ai)
                at[0]['block'] = True
                S += at

        block_next = False
        for art in arts:  # after_verse 0: after the summary, before verse 1 (Psalm 118's general annotations)
            if art.get('after_verse') == 0:
                _emit_article(art)
        first_line = psalter.first_line(ch, chap['verses']) if book_name == 'psalms' else None
        for v in chap['verses']:
            if book_name == '2-peter' and ch == 1:
                if v['verse'] in (1, 2, 3):
                    continue
                if v['verse'] == 4:
                    cut = 'that by theſe you may be'
                    idx = v['text'].index(cut) + len(cut)
                    rem = v['text'][idx:].strip()
                    vt = tokens_of(finish(rem, run=run), ch=ch, kind='verse', verse=4)
                    vt[0]['vstart'] = True
                    for k, t in enumerate(vt):
                        t['w'] = k
                    S += vt
                    continue
            if book_name == '2-john' and ch == 1:
                if v['verse'] in (1, 2, 3):
                    continue
            if book_name == '3-john' and ch == 1:
                if v['verse'] < 7:
                    continue
                if v['verse'] == 7:
                    cut = 'taking nothing'
                    idx = v['text'].index(cut) + len(cut)
                    rem = v['text'][idx:].strip()
                    vt = tokens_of(finish(rem, run=run), ch=ch, kind='verse', verse=7)
                    vt[0]['vstart'] = True
                    for k, t in enumerate(vt):
                        t['w'] = k
                    S += vt
                    continue
            if NOTE_PARAGRAPHS.get((book_name, ch, v['verse']), ('', [], 'after'))[2:3] == ('before',):
                tt_np = tokens_of(note_paragraph(v, ch, run=run), ch=ch, kind='summary')
                tt_np[0]['block'] = True
                S += tt_np
            if book_name == 'psalms':
                vt = psalm_verse_tokens(v, chap['verses'], ch, first_line, run=run)
            else:
                vt = tokens_of(finish(render_verse(v, ch, run=run), dropcap=v['verse'] == 1, ch=ch, run=run), ch=ch, kind='verse', verse=v['verse'])
            vt[0]['vstart'] = True
            if book_name == 'psalms':
                vt[0]['block'] = True  # the print starts every psalm verse on its own line
                ahead = commentary_paragraph(chap['verses'], ch, f"b{v['verse']}", run=run)
                if ahead:  # a gloss the print sets before the psalm starts
                    bt = tokens_of(ahead, ch=ch, kind='ann')
                    bt[0]['block'] = True
                    S += bt
            if block_next:
                vt[0]['block'] = True
                block_next = False
            for k, t in enumerate(vt):
                t['w'] = k
            # a verse-end citation printed beside an earlier line (it may be on another page)
            to = CREND_AT.get((book_name, ch, v['verse']))
            if to is not None:
                m = next(re.search(r'⟦crend:\d+⟧\{\{MINNER\|[^{}]*\}\}', t['text']) for t in vt if '⟦crend:' in t['text'])
                for t in vt:
                    t['text'] = t['text'].replace(m.group(0), '')
                vt[to]['text'] = m.group(0) + vt[to]['text']
            if v['verse'] == 1:
                for t in vt[:14]:
                    t['nopara'] = True
            cut = ANNOT_IN_VERSE.get((book_name, ch, v['verse']))
            if cut and anns:
                k = next((i for i, t in enumerate(vt) if t.get('psalm_start')), None)
                if k is None:  # the annotation is not at the psalm's first line
                    k = next(i for i, t in enumerate(vt) if cut in t["text"])
                S += vt[:k]
                _emit_annotations()
                anns_done = True
                vt[k]['block'] = True
                vt = vt[k:]
            S += vt
            np_text = note_paragraph(v, ch, run=run) if NOTE_PARAGRAPHS.get((book_name, ch, v['verse']), ('', [], 'after'))[2:3] != ('before',) else ''
            np_text = np_text or commentary_paragraph(chap['verses'], ch, v['verse'], run=run)
            if np_text:
                tt_np = tokens_of(np_text, ch=ch, kind='ann')
                tt_np[0]['block'] = True
                S += tt_np
                block_next = True  # the verse after the paragraph opens a new one
            for art in arts:
                if art.get('after_verse') == v['verse']:
                    _emit_article(art)
        if anns and not anns_done:
            _emit_annotations()
        if book_name in END_MATTERS and chap is book['chapters'][-1]:
            em_cfg = END_MATTERS[book_name]
            for em, lines in zip(book.get('endMatters') or [], em_cfg['heads']):
                # after the last chapter and its annotations (Job's Recapitulation); `essay`: its own subpage
                _emit_article(em, head_lines=lines,
                              essay=run is not None and run.cfg.chapter_pages and em_cfg.get('essay', False))
            if em_cfg.get('close'):
                S += tokens_of(em_cfg['close'], block=True, ch=ch, kind='ann')
    if book_name == 'acts':
        trailer = (
            "\n\n{{c|{{smaller|The end of the Actes of the Apoſtles.}}}}\n"
            "{{c|{{smaller|Vvherevnto we ioyne for the readers behalfe, tvvo Tables of the tvvo cheefe Apoſtles, and a note of the reſt, as an abridgement of the ſaid booke, and a ſupply of ſome things not there mentioned.}}}}"
        )
        S[-1]['text'] += trailer
    elif book_name == 'deuteronomy':
        S[-1]['text'] += "\n\n{{c|''The end of the fiue bookes of Moyſes,''}}\n{{c|''conteining the Law.''}}"
    elif book_name in ('1-corinthians', '1-thessalonians', '1-timothy', '2-timothy', 'titus', 'philemon', 'judges', 'ruth', '1-kings', '2-kings', '4-kings', '1-paralipomenon'):
        next_book = {'1-corinthians': '2-corinthians', '1-thessalonians': '2-thessalonians', '1-timothy': '2-timothy', '2-timothy': 'titus', 'titus': 'philemon', 'philemon': 'hebrews', 'judges': 'ruth', 'ruth': '1-kings', '1-kings': '2-kings', '2-kings': '3-kings', '4-kings': '1-paralipomenon', '1-paralipomenon': '2-paralipomenon'}[book_name]
        ch_num = {'1-corinthians': 16, '1-thessalonians': 5, '1-timothy': 6, '2-timothy': 4, 'titus': 3, 'philemon': 1, 'judges': 21, 'ruth': 4, '1-kings': 31, '2-kings': 24, '4-kings': 25, '1-paralipomenon': 29}[book_name]
        b2 = json.loads((data_dir / f'{next_book}.json').read_text())
        if book_name == 'titus':
            intro = {'text': b2['chapters'][0]['summary'], 'notes': []}
            lines = [('larger', 'THE EPISTLE OF PAVL TO PHILEMON.'), ('larger', 'THE ARGVMENT.')]
        elif book_name == 'philemon':
            intro = b2['intros'][0]
            lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'EPISTLE OF S. PAVL TO THE'), ('larger', 'HEBREVVES.')]
        elif book_name == 'judges':
            intro = b2['intros'][0]
            lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'BOOKE OF RVTH.')]
        elif book_name == 'ruth':
            src_intro = b2['intros'][1]
            cut = src_intro['text'].index('with tranſlation of') + len('with tranſlation of')
            intro = {'text': src_intro['text'][:cut], 'notes': src_intro.get('notes', [])[:4]}
            lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'BOOKES OF KINGES AND PARA-'), ('larger', 'LIPPOMENON IN GENERAL.')]
        elif book_name == '1-kings':
            intro = b2['intros'][0]
            lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'SECOND BOOKE OF KINGES.')]
        elif book_name == '2-kings':
            intro = b2['intros'][0]
            lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'THIRD BOOKE OF KINGES.')]
        elif book_name == '4-kings':
            intro = b2['intros'][0]
            lines = [('x-larger', 'THE ARGVMENT OF'), ('larger', 'PARALIPOMENON.')]
        elif book_name == '1-paralipomenon':
            intro = b2['intros'][0]
            lines = [('x-larger', 'THE ARGVMENT OF'), ('larger', 'SECOND BOOKE OF'), ('larger', 'PARALIPOMENON.')]
        else:
            intro = b2['intros'][0]
            if book_name == '1-corinthians':
                lines = [('x-larger', '❧ THE ARGVMENT OF THE'), ('larger', 'SECOND EPISTLE TO THE'), ('larger', 'CORINTHIANS.')]
            elif book_name == '1-thessalonians':
                lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'SECOND EPISTLE OF S. PAVL'), ('larger', 'TO THE THESSALONIANS.')]
            elif book_name == '1-timothy':
                lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'SECOND EPISTLE OF S. PAVL'), ('larger', 'TO TIMOTHEE.')]
            else:
                lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'EPISTLE OF S. PAVL'), ('larger', 'TO TITVS.')]
        head = ('{{rule|80%}}\n\n' if book_name in ('judges', 'ruth', '1-kings', '2-kings') else '') + '\n'.join(f'{{{{c|{{{{{size}|{line}}}}}}}}}' if size else f'{{{{c|{line}}}}}' for size, line in lines)
        notes = iter(n['text'] for n in intro.get('notes', []))
        def mark(m):
            t = next(notes)
            is_in = (run is not None and run.vol.unstarred_refs
                     and (t.startswith('<i>') or bool(re.match(r'^\d+\.', t))))
            tag = '{{MINNER|' if is_in else '{{MOUTER|'
            return tag + finish(t, run=run) + '}}' + ('* ' if t.startswith('*') else '')
        arg_ital = (book_name in ('1-corinthians', 'judges', 'ruth', '1-kings', '2-kings', '4-kings', '1-paralipomenon'))  # italic trailing Arguments
        paras = render_argument_paras(intro, 0 if arg_ital else 1, mark, run=run)
        p0 = SEC + head + '\n\n' + paras[0]
        tt0 = tokens_of(p0, ch=ch_num, kind='ann')
        tt0[0]['block'] = True
        S += tt0
        for p in paras[1:]:
            tt_p = tokens_of(p, ch=ch_num, kind='ann')
            tt_p[0]['block'] = True
            S += tt_p
    elif book_name in TRAILING_ARGUMENTS:
        head, first, _, _ = trailing_argument(book_name, data_dir, run=run)
        ch_num = book['chapters'][-1]['chapter']
        paras = render_argument_paras(first, TRAILING_ARGUMENTS[book_name].get('roman', 1), argument_mark(first['notes'], run=run), run=run)
        for k, p_ in enumerate(paras):
            tt_p = tokens_of((SEC + head + '\n\n' if k == 0 else '') + p_, ch=ch_num, kind='ann')
            tt_p[0]['block'] = True
            S += tt_p
    elif book_name == '1-peter':
        b2 = json.loads((data_dir / '2-peter.json').read_text())
        ch1 = b2['chapters'][0]
        summary = ch1.get('summary', '')
        head = SEC + '{{c|{{xx-larger|THE SECOND}}}}\n{{c|{{x-larger|EPISTLE OF PETER}}}}\n{{c|{{larger|THE APOSTLE.}}}}\n\n' + \
            (CHSEC if run is not None and run.cfg.chapter_pages else '') + chapter_head(1)
        if summary:
            head += "\n\n" + SUMMARY_OPEN + "''" + finish(summary, run=run) + "''}}"
        tt_head = tokens_of(head, ch=5, kind='ann')
        tt_head[0]['block'] = True
        S += tt_head
        for v in ch1['verses'][:4]:
            raw_v = render_verse(v, 1, run=run)
            if v['verse'] == 4:
                cut_idx = raw_v.index('that by theſe you may be') + len('that by theſe you may be')
                raw_v = raw_v[:cut_idx]
            vt = tokens_of(finish(raw_v, dropcap=(v['verse'] == 1), ch=1, run=run), ch=5, kind='verse', verse=v['verse'])
            vt[0]['vstart'] = True
            for k, t in enumerate(vt):
                t['w'] = k
            if v['verse'] == 1:
                for t in vt[:14]:
                    t['nopara'] = True
            S += vt
    elif book_name == '1-john':
        b2 = json.loads((data_dir / '2-john.json').read_text())
        ch1 = b2['chapters'][0]
        summary = ch1.get('summary', '')
        head = SEC + '{{c|{{xx-larger|THE SECOND EPISTLE OF}}}}\n{{c|{{x-larger|IOHN THE APOSTLE.}}}}'
        if summary:
            head += "\n\n" + SUMMARY_OPEN + "''" + finish(summary, run=run) + "''}}"
        tt_head = tokens_of(head, ch=5, kind='ann')
        tt_head[0]['block'] = True
        S += tt_head
        for v in ch1['verses'][:3]:
            raw_v = render_verse(v, 1, run=run)
            vt = tokens_of(finish(raw_v, dropcap=(v['verse'] == 1), ch=1, run=run), ch=5, kind='verse', verse=v['verse'])
            vt[0]['vstart'] = True
            for k, t in enumerate(vt):
                t['w'] = k
            if v['verse'] == 1:
                for t in vt[:14]:
                    t['nopara'] = True
            S += vt
    elif book_name == '2-john':
        b3 = json.loads((data_dir / '3-john.json').read_text())
        ch1 = b3['chapters'][0]
        summary = ch1.get('summary', '')
        head = SEC + '{{c|{{xx-larger|THE THIRD EPISTLE}}}}\n{{c|{{x-larger|OF IOHN THE APOSTLE.}}}}'
        if summary:
            head += "\n\n" + SUMMARY_OPEN + "''" + finish(summary, run=run) + "''}}"
        tt_head = tokens_of(head, ch=1, kind='ann')
        tt_head[0]['block'] = True
        S += tt_head
        for v in ch1['verses']:
            if v['verse'] > 7:
                break
            raw_v = render_verse(v, 1, run=run)
            if v['verse'] == 7:
                cut_idx = raw_v.index('taking nothing') + len('taking nothing')
                raw_v = raw_v[:cut_idx]
            vt = tokens_of(finish(raw_v, dropcap=(v['verse'] == 1), ch=1, run=run), ch=1, kind='verse', verse=v['verse'])
            vt[0]['vstart'] = True
            for k, t in enumerate(vt):
                t['w'] = k
            if v['verse'] == 1:
                for t in vt[:14]:
                    t['nopara'] = True
            S += vt
    tp = ornaments.get('tailpiece', {}).get(book_name)
    if tp:  # the fleuron closing the book, after its last annotation
        S[-1]['text'] += f"\n\n{{{{c|[[File:{tp['file']}|{tp['width']}]]}}}}"
    if openings and run is not None and book_name in TRAILING_OPENINGS:
        S += opening_split(book_name, run)[0]
    return S


# Notes and citations of a verse that its text never anchors: (book, ch, verse, kind, label) -> text.
# render_verse fills it; main lists it in the QA warnings, so a note is never dropped silently.
UNRENDERED = {}


def unrendered_marks(v, raw, refs, notes, skip=()):
    """(kind, label, text) for each note or citation of v whose <na>/<cr> is missing from raw."""
    na_used = {g for m in re.finditer(r'<na>((?:[\[(][^\])]+[\])])+)</na>', raw)
               for g in re.findall(r'[\[(]([^\])]+)[\])]', m.group(1))}
    cr_used = {int(g) for g in re.findall(r'<cr>\[(\d+)\]</cr>', raw)}
    out = [('note', lbl, n.get('text', '')) for lbl, n in notes.items() if lbl not in na_used and lbl not in skip]
    out += [('cross_ref', str(i + 1), r.get('text', '')) for i, r in enumerate(refs)
            if i + 1 not in cr_used and r.get('text', '').strip()]
    return out


def render_verse(v, ch, run=None):
    book_name = run.book if run is not None else BOOK
    unstarred = run.vol.unstarred_refs if run is not None else False
    raw = v['text']
    lemma_starts = sorted({l[0] for l in v.get('lemmas', [])}, reverse=True)
    for w in SC_MIXED.get((book_name, ch, v.get('verse')), []):  # set as small caps though mixed case (sc_marks)
        i = raw.find(f'<sc>{w}</sc>')
        if i < 0:
            continue
        raw = raw[:i] + SC0 + w + SC1 + raw[i + len(f'<sc>{w}</sc>'):]
        lemma_starts = [s - (len('<sc></sc>') - 2) if s > i else s for s in lemma_starts]
    for start in lemma_starts:
        if 0 < start < len(raw) and raw[start - 1].isalpha() and raw[start].isalpha() and not os.environ.get('WS_OLD_LEMMAS'):
            raise ValueError(f'ch {ch} v {v.get("verse")}: lemma at {start} starts inside a word: {raw[max(0, start - 10):start + 10]!r}')
        if start == 0 and v.get('verse') == 1 and run is not None and run.vol.drop_word_sc:
            # the 1609 print marks a lemma that opens the chapter after the drop-initial word: "IN ‖ The beginning"
            w = re.match(r'[^\W\d_]+\s*', raw)
            if w:
                start = w.end()
        raw = raw[:start] + '‖ ' + raw[start:]
    refs = [r for r in v.get('cross_refs', []) if r.get('source') != 'sancta']
    notes = {n['label']: n for n in v.get('notes', [])}
    # One note, a second printed mark: `marks_after` lists words of the verse after which the print sets
    # the note's mark again, with no second margin note (Prov 30:16 'but ∷ the fyre', Isaias 46:1 'BEL ∷ is broken,').
    for n in v.get('notes', []):
        for snip in n.get('marks_after', ()):
            hits = [m.end() for m in re.finditer(r'(?<![^\W\d_])' + re.escape(snip) + r'(?![^\W\d_])', raw)]
            if len(hits) != 1:
                raise ValueError(f'ch {ch} v {v.get("verse")}: marks_after {snip!r} found {len(hits)} times (needs 1)')
            mark = '* ' if n.get('star') else '{{sup|∷}} '
            j = hits[0] + len(raw[hits[0]:]) - len(raw[hits[0]:].lstrip())
            raw = raw[:j] + mark + raw[j:]
    variants = set(re.findall(r'<na>\[(\d+)\]</na>\s*(?:<i>)?<alt>', raw))

    # Notes keyed by a margin letter (a, b, c, d) never take ∷ (the letter replaces ∷).
    lettered = {lbl for lbl, n in notes.items() if _ML_NOTE.match(n.get('text', ''))}
    a_letter_runs = set()
    for rm in re.finditer(r'(?:^|[\s(>])([a-d])\s*((?:<na>\[\d+\]</na>\s*)+)', raw):
        ltr = rm.group(1)
        lbls = re.findall(r'<na>\[(\d+)\]</na>', rm.group(2))
        if ltr == 'a':
            if any((_ML_NOTE.match(notes.get(l, {}).get('text', '')) or [None])[0] and _ML_NOTE.match(notes[l]['text']).group(1) == 'a' for l in lbls if l in notes):
                a_letter_runs.add(rm.start(1))
            continue
        if len(lbls) == 1:
            lettered.add(lbls[0])
            continue
        has_word_ml = any(notes.get(l, {}).get('kind') == 'word' and _ML_NOTE.match(notes.get(l, {}).get('text', '')) for l in lbls)
        has_ml = any(_ML_NOTE.match(notes.get(l, {}).get('text', '')) for l in lbls)
        for idx, l in enumerate(lbls):
            n = notes.get(l, {})
            nt = n.get('text', '')
            if n.get('kind') == 'word':
                lettered.add(l)
            elif has_word_ml and idx == 0:
                lettered.add(l)
            elif has_ml and not re.search(r'[A-Za-zſ]', re.sub(r'<[^>]+>', '', nt)):
                lettered.add(l)

    # Wrap margin letters in verse text with SUP0/SUP1 (never the English article 'a').
    if a_letter_runs:
        for pos in sorted(a_letter_runs, reverse=True):
            raw = raw[:pos] + SUP0 + 'a' + SUP1 + raw[pos + 1:]
    parts = re.split(r'(<[^>]+>)', raw)
    for k in range(0, len(parts), 2):
        # Use Unicode letter/combining boundaries so macron words (cōmaunded, hād, foūd) and OT <na>(b)</na> are never split.
        parts[k] = re.sub(r'(?<!\()(?<![^\W\d_\u0300-\u036f' + SUP0 + r'])([b-d])(?!\))(?![^\W\d_\u0300-\u036f.' + SUP1 + r'])',
                          lambda m: SUP0 + m.group(1) + SUP1, parts[k])
    raw = ''.join(parts)

    def cr(m):
        i = int(m.group(1)) - 1
        # A blank citation is a bare * in the print with no margin note (Mark 12:38, 13:34): the star alone.
        star = '' if unstarred and not (i < len(refs) and refs[i].get('star')) else '* '
        if i < len(refs) and refs[i].get('star') is False:  # the print sets the citation with no * (Heb 10:16, p. 654)
            star = ''
        return f'⟦cr:{m.group(1)}⟧' + ('{{MINNER|' + f"''{refs[i]['text']}''" + '}}' if i < len(refs) and refs[i]['text'].strip() else '') + star

    np_ = NOTE_PARAGRAPHS.get((book_name, ch, v['verse']))
    np_labels = {np_[0], *(e[0] for e in np_[1])} if np_ else set()
    under = run.commentary.get((ch, v['verse']), ()) if run is not None else ()
    np_labels.update(under)
    for kind, lbl, ntext in unrendered_marks(v, raw, refs, notes, skip=np_labels):
        UNRENDERED[(book_name, ch, v['verse'], kind, lbl)] = ntext

    def _one_na(lbl):
        n = notes.get(lbl)
        if n and lbl in under:  # the mark stays; the gloss follows the verse (commentary_paragraph)
            return '{{sup|∷}} '
        if not n or lbl in np_labels:  # set in the paragraph after the verse (note_paragraph)
            return ''
        tag = f'⟦na:{lbl}⟧'
        # A table_only note comes from the lectionary table, not the margin: nothing on the page
        # (print margins empty at 1 Cor 12:27 p. 484, 2 Cor 10:17 p. 516, 2 Tim 2:8 p. 616, 3:10 p. 619)
        if n.get('table_only'):
            return tag
        # A variant reading (the note anchored to an <alt> span) is set in the inner
        # margin with no mark: the print's ` ' around the words are the mark
        # (checked on the scans: 14:3, 19:4, 23:25).
        if lbl in variants:
            return tag + '{{MINNER|' + n['text'] + '}}'
        # OT compound <na>(c)[1]</na> often pairs an outer gloss (c) with a numeric Scripture citation ([1])
        if unstarred and lbl.isdigit() and ITALIC_REF.match(n.get('text', '')):
            return tag + '{{MINNER|' + f"''{n['text']}''" + '}}'
        if n.get('star') and n.get('unmarked'):  # the * only at the note's head, none in the text, note outside (3 Kings 10:12, p. 748)
            return tag + '{{MOUTER|' + margin_star(n['text'], run) + '}}'
        if (book_name, ch, v['verse'], lbl) in STAR_NOTES or n.get('star'):  # the print's * in the text, note in the inner margin
            return tag + '{{MINNER|' + margin_star(n['text'], run) + '}}* '
        side = 'MINNER' if n.get('kind') == 'word' or (book_name, ch, v['verse'], lbl) in INNER_NOTES else 'MOUTER'
        if n.get('kind') in ('lectionary', 'head') or n.get('unmarked'):
            return tag + '{{' + side + '|' + n['text'] + '}}'
        nmode = NOTE_MARKS.get((book_name, ch))
        if nmode == 'letters' and lbl.isalpha():
            return '{{sup|' + lbl + '}} ' + tag + '{{' + side + '|' + f"''{lbl}'' " + n['text'] + '}} '
        if nmode == 'bare' and (book_name, ch, v['verse'], lbl) not in NOTE_MARK_KEEP:
            return tag + '{{' + side + '|' + n['text'] + '}} '
        if lbl in lettered:
            return tag + '{{' + side + '|' + n['text'] + '}} '
        nt = n['text'] if n['text'].lstrip().startswith('∷') else '∷ ' + n['text']
        return tag + '{{' + side + '|' + nt + '}}∷ '

    def na(m):
        lbls = [g for g in m.groups() if g]
        return ''.join(_one_na(l) for l in lbls)

    # Citations at the very end of the verse are printed in the margin with no * in the text
    # (Matt 15:4 has two).
    def crend(m):
        return ' ' + ''.join(cr(c).replace('* ', '').replace('⟦cr:', '⟦crend:')
                             for c in re.finditer(r'<cr>\[(\d+)\]</cr>', m.group(0)))
    raw = re.sub(r'(?:\s*<cr>\[\d+\]</cr>)+\s*$', crend, raw)
    raw = re.sub(r'<cr>\[(\d+)\]</cr>\s*', cr, raw)
    raw = re.sub(r'<na>(?:\[(\d+)\]|\(([a-z])\)(?:\[(\d+)\])?)</na>\s*', na, raw)
    lead = f'{{{{verse|chapter={ch}|verse={v["verse"]}}}}} '
    return lead + raw






def psalm_verse_tokens(v, chap_verses, ch, first_line, run=None):
    """A psalm verse's tokens. The drop initial goes to the psalm's first line (psalter.first_line),
    not to the title; a verse that holds both is split there, and the glosses the print runs under
    the title come between them."""
    def toks(s, drop=False):
        return tokens_of(finish(s, dropcap=drop, ch=ch, run=run), ch=ch, kind='verse', verse=v['verse'])
    rendered = render_verse(v, ch, run=run)
    if not first_line or first_line[0] != v['verse']:
        return toks(rendered)
    title, psalm = psalter.split_title(rendered, first_line[1])
    if not title:
        return toks(psalm, drop=True)
    out = toks(title)
    cm = commentary_paragraph(chap_verses, ch, f"t{v['verse']}", run=run)
    if cm:
        ct = tokens_of(cm, ch=ch, kind='ann')
        ct[0]['block'] = True
        out += ct
    tail = toks(psalm, drop=True)
    tail[0]['block'] = tail[0]['psalm_start'] = True
    return out + tail


def commentary_paragraph(chap_verses, ch, anchor, run=None):
    """The glosses the print sets in the column after the line `anchor` (a verse number, "t" + the number
    of the verse whose title it is, or "b" + the verse they stand before), as one paragraph in the order of the verses and their marks,
    each with the ∷ of its mark. '' if there are none. commentary.json: {(ch, verse): {label: anchor}}."""
    if run is None or not run.commentary:
        return ''
    out = []
    for v in chap_verses:
        under = run.commentary.get((ch, v['verse'])) or {}
        labels = [l for l, a in under.items() if a == anchor]
        if not labels:
            continue
        notes = {n['label']: n['text'] for n in v.get('notes', [])}
        order = re.findall(r'\[(\w+)\]|\((\w+)\)', ' '.join(re.findall(r'<na>(.*?)</na>', v['text'])))
        marks = [a or b for a, b in order]
        labels.sort(key=lambda l: marks.index(l) if l in marks else len(marks))
        out += ['{{sup|∷}} ' + re.sub(r'^\s*∷\s*', '', notes[l]).replace('<i>', "''").replace('</i>', "''")
                for l in labels]
    return finish(' '.join(out), run=run) if out else ''


def star_text(t):
    """A starred note's margin text: the print repeats the * at its head ('* a peece of braſſe.',
    '* A wonderful thing', '* Sandalia.'; owner 2026-12-05; OT only, see margin_star). Text that already has it is left alone."""
    return t if re.match(r'\s*(?:<i>)?\s*\*', t) else '* ' + t


def margin_star(t, run=None):
    """A starred note's margin text by volume: the 1609/1610 OT repeats the * at its head (star_text);
    the 1582 NT does not (39 of 40 notes checked on the scans, 2026-12-18: pp. 32-160 margin strips,
    and pp. 49, 68, 71, 74). A note whose own text begins with a printed * keeps it."""
    return star_text(t) if run is not None and run.vol.unstarred_refs else t


def note_paragraph(v, ch, run=None):
    """The NOTE_PARAGRAPHS paragraph after verse v ('' if none): the note's text in italic, with the
    verse's other notes set at their marks inside it."""
    book_name = run.book if run is not None else BOOK
    spec = NOTE_PARAGRAPHS.get((book_name, ch, v['verse']))
    if not spec:
        return ''
    notes = {n.get('label'): n for n in v.get('notes', [])}
    txt = notes[spec[0]]['text']
    out, pos = '', 0
    for lbl, mark, after, *side in spec[1]:
        i = txt.index(after, pos) + len(after)
        nt = notes[lbl]['text']
        tag = ({'in': 'MINNER', 'out': 'MOUTER'}[side[0]] if side and side[0]
               else 'MINNER' if ITALIC_REF.match(nt) or nt.startswith('<i>') else 'MOUTER')
        if mark == '∷' and not nt.lstrip().startswith('∷'):
            nt = '∷ ' + nt
        out += txt[pos:i] + '⟦np⟧{{' + tag + '|' + nt + '}}' + (mark + ' ' if mark else '')
        pos = i
    out += txt[pos:]
    # the paragraph's own <i>…</i> runs become '' runs, closed around each margin note
    segs, ital, res = re.split(r'(</?i>|⟦np⟧\{\{M(?:INNER|OUTER)\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}[*∷]? ?)', out), False, ''
    after_note = False
    for sg in segs:
        if sg == '<i>':
            ital = True; res += "''"
        elif sg == '</i>':
            ital = False; res += "''"
        elif sg.startswith('⟦np⟧'):
            res += ("'' " if ital else ' ') + sg[4:].rstrip() + ' ' + ("''" if ital else '')
            after_note = True
            continue
        else:
            res += sg.lstrip() if after_note else sg
        after_note = after_note and not sg.strip()
    res = re.sub(r"''\s*''", ' ', res)
    return finish(re.sub(r'  +', ' ', res).strip(), run=run)


def render_annotation(a, ch=None, ai=None, run=None):
    book_name = run.book if run is not None else BOOK
    text = a['text'].strip()
    # a note with "place": "before" is a margin heading beside the annotation's title (Matt 16:18 "PETER.")
    before = ''.join('{{MOUTER|' + n['text'] + '}}' for n in a.get('notes', []) if n.get('place') == 'before')
    mns = [(k, n) for k, n in enumerate(a.get('notes', [])) if n.get('place') != 'before']

    def mn(m):
        k, n = mns.pop(0) if mns else (None, None)
        if not n:
            return ''
        # citations are set in italic, some behind the print's margin star ("* <i>Act. 15</i>."),
        # a letter keyed to the text ("a <i>Aug. Ser. de tēp. 251</i>", 15:9 on page 71),
        # or upright leading numerals ("1. <i>Cor.</i> 7.", "18, 1. 21, 36.")
        if (re.match(r'\s*(?:\* |[a-z] )?(?:\(?\d+[.,:;]?\s*)*<i>', n['text'])
                or re.fullmatch(r'\s*(?:\* )?\d+,\s*\d[\d.,:;\s]*', n['text'])) and (book_name, ch, ai, k) not in OUTER_NOTES:
            return f'⟦mn:{k}⟧' + '{{MINNER|' + (margin_star(n['text'], run) if n.get('star') else n['text']) + '}}' + ('* ' if n.get('star') else '')
        return f'⟦mn:{k}⟧' + '{{MOUTER|' + n['text'] + '}}'

    # the margin marker sits outside the text line: no space before it ahead of punctuation ("ground</i> <mn>[3]</mn>.")
    text = re.sub(r'\s+(<mn>[^<]*</mn>)(?=\s*[,.;:?!)])', r'\1', text)
    # superscript margin letters keyed to annotation notes ("a <mn>[4]</mn>" with note "a <i>Aug.…")
    def mn_with_letter(m):
        pre, ltr = m.group(1) or '', m.group(2) or ''
        note = mns[0][1] if mns else None
        ml = _ML_NOTE.match(note['text']) if note else None
        if ltr and ml and ml.group(1) == ltr:
            return pre + SUP0 + ltr + SUP1 + ' ' + mn(m)
        return (pre + ltr + ' ' if ltr else pre) + mn(m)
    text = re.sub(r'(?:(^|[\s(>])([a-d])\s+)?(<mn>[^<]*</mn>)\s*', mn_with_letter, text)
    close = ')' if (book_name, ch, ai) in PAREN_TITLES else ']'
    num = ANN_NUMBERS.get((book_name, ch, ai), a['verse'])
    return f"{before}''{num}. {a['title']}''{close} {text}"


MARKDIFF = alignmod.MARKDIFF
MACRON = alignmod.MACRON
align = alignmod.align
snap_para = alignmod.snap_para


def move_bars(S, run=None):
    return alignmod.move_bars(S, book_name=run.book if run is not None else BOOK)


def footer(catch, ital_carry=False):
    """The page foot: the catchword in {{continues}} (Template:Continues); printer's signature
    marks are left out (owner's editorial decision, Help:Formatting conventions)."""
    if not catch:
        return ''
    if len(re.findall(r"(?<!')''(?!')", catch)) % 2:
        if ital_carry or re.search(r"(?<!')''(?!')[^\w]*$", catch):
            catch = "''" + catch  # closes an italic run carried from the previous page
        else:
            catch += "''"  # the catchword is cut from the next page's start, which may open an italic
    return '{{continues|' + text.unitalic_digits(catch) + '}}'


# A chapter summary: a {{c}} block the Index stylesheets set justified with the print's hanging indent
# (.dro-summary; .dro-summary-cont for its rest on the next page). The ANNOTATIONS heading's last line carries
# .dro-annot-head, so the first annotation after it keeps its paragraph indent.
SUMMARY_OPEN = '{{c|class=dro-summary|1='
SUMMARY_CONT_OPEN = '{{c|class=dro-summary dro-summary-cont|1='


def opens_para(S, i, paras):
    """Token i starts a new paragraph (a block, or a verse the print indents)."""
    t = S[i]
    return bool(t.get('block') or (i in paras and t['kind'] == 'verse' and not t.get('nopara'))
                or re.sub(r'^(?:⟦[^⟧]*⟧|\{\{M(?:INNER|OUTER)\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}|\s)*', '', t['text'])
                .startswith('{{dropinitial'))  # a chapter's first verse, after any margin notes


def end_body(body, next_opens):
    """A paragraph that ends at the page foot gets {{nop}} on its own line (Help:Page breaks)."""
    return body + '\n{{nop}}' if next_opens else body


def render_two_cols(page_body):
    """Render <col-left>…</col-left><col-right>…</col-right> parallel comparisons (Romans 9 p. 434)
    as a dark-mode-safe borderless 2-column wikitext table (RULES §5.12)."""
    if '<col-left>' not in page_body:
        return page_body

    def _tbl(m):
        left_raw, right_raw = m.group(1).strip(), m.group(2).strip()
        if not left_raw.endswith('.'):
            left_raw += '.'
        if not right_raw.endswith('.'):
            right_raw += '.'
        l_items = [s.strip() for s in re.split(r'(?=(?:^|\s)[1-9]\s+)', left_raw) if s.strip()]
        r_items = [s.strip() for s in re.split(r'(?=(?:^|\s)[1-9]\s+)', right_raw) if s.strip()]
        if len(l_items) != len(r_items):
            l_items, r_items = [left_raw], [right_raw]
        rows = ["{| style='border-collapse: collapse; border: none; width: 100%;'"]
        for li, ri in zip(l_items, r_items):
            rows.append("|- style='vertical-align: top;'")
            rows.append(f"| style='width: 50%; padding-right: 1em;' | {li}")
            rows.append(f"| style='width: 50%; padding-left: 1em;' | {ri}")
        rows.append('|}')
        return '\n'.join(rows) + '\n\n'

    return re.sub(r'<col-left>(.*?)</col-left>\.?\s*<col-right>(.*?)</col-right>\.?\s*', _tbl, page_body, flags=re.S)


_PAGE_PARTS = re.compile(r'^(<noinclude>.*?</noinclude>)(.*)(<noinclude>(?:(?!<noinclude>).)*?</noinclude>\n?)$', re.S)
_NOTE = re.compile(r'\{\{outside (R?L|R)\|((?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*)\}\}')


def join_carried_note(out, wiki, tail):
    """CARRIED_NOTES: page `wiki` opens with the rest of a note that the data keeps as a note of its own
    (1582 NT). The note on page wiki-1 ending in `tail` gets that rest in <includeonly>, and the carried
    note is wrapped in <noinclude>: each Page: is unchanged to the eye, the transclusion shows one note."""
    f0, f1 = out / f'{wiki - 1}.wiki', out / f'{wiki}.wiki'
    h0, b0, t0 = _PAGE_PARTS.match(f0.read_text()).groups()
    h1, b1, t1 = _PAGE_PARTS.match(f1.read_text()).groups()
    if '<noinclude>{{outside' in b1[:40]:
        return  # already joined
    m1 = _NOTE.search(b1)
    assert m1 and m1.start() < 200, f'CARRIED_NOTES {wiki}: no margin note at the head of the page'
    part2 = re.sub(r'^1=', '', m1.group(2))
    ends = [m for m in _NOTE.finditer(b0) if m.group(2).endswith(tail)]
    assert len(ends) == 1, f'CARRIED_NOTES {wiki}: expected 1 note on {wiki - 1} ending {tail!r}, found {len(ends)}'
    m0 = ends[0]
    part1 = re.sub(r'^1=', '', m0.group(2))
    joined = f'{{{{outside {m0.group(1)}|{text.note_param(part1 + part2)}{text.join_tail(part1, part2)}}}}}'
    f0.write_text(h0 + b0[:m0.start()] + joined + b0[m0.end():] + t0)
    f1.write_text(h1 + b1[:m1.start()] + '<noinclude>' + m1.group(0) + '</noinclude>' + b1[m1.end():] + t1)


_PAGE_FLOAT = re.compile(r'\{\{verse\|chapter=(\d+)\|verse=(\d+)\|align=float(?:\|notext=([^{}]*))?\}\}')


def cross_page_merge(out, wikis, ch, v):
    """Verse v ends one page and v+1 opens the next, and their float numbers share a line once the pages are
    transcluded together (CROSS_PAGE_MERGE). Each Page: keeps its own number; transcluded, v's is empty and
    v+1's reads "v, v+1" (<includeonly>, as a carried note's rest)."""
    for n in wikis:
        a, b = Path(out) / f'{n}.wiki', Path(out) / f'{n + 1}.wiki'
        if not (a.exists() and b.exists()):
            continue
        ta, tb = a.read_text(), b.read_text()
        last = list(_PAGE_FLOAT.finditer(ta))
        if not last or (last[-1].group(1), last[-1].group(2)) != (str(ch), str(v)):
            continue
        first = _PAGE_FLOAT.search(tb)
        if not first or (first.group(1), first.group(2)) != (str(ch), str(v + 1)) or last[-1].group(3) is not None:
            raise ValueError(f'CROSS_PAGE_MERGE {ch}:{v}: p. {n} must end with a plain float {ch}:{v} and p. {n + 1} '
                             f'open with {ch}:{v + 1}')
        m = last[-1]
        ta = ta[:m.start()] + f'{{{{verse|chapter={ch}|verse={v}|align=float<includeonly>|notext=</includeonly>}}}}' + ta[m.end():]
        label = first.group(3) if first.group(3) is not None else str(v + 1)
        tb = (tb[:first.start()] + f'{{{{verse|chapter={ch}|verse={v + 1}|align=float|notext=<includeonly>{v}, </includeonly>{label}}}}}'
              + tb[first.end():])
        a.write_text(ta)
        b.write_text(tb)
        return
    raise ValueError(f'CROSS_PAGE_MERGE {ch}:{v}: no page ends with that verse')


def split_margin_note(page_body, spec):
    """Split a margin note that overflows onto page N+1 in the 1582 print (SPLIT_NOTES).
    Returns (updated_page_body, carried_remainder)."""
    pat = re.compile(r'\{\{outside (R?L|R)\|((?:[^{}]|\{\{[^{}]*\}\})*)\}\}')
    matches = []
    for m in pat.finditer(page_body):
        content = m.group(2)
        body_txt = content[2:] if content.startswith('1=') else content
        if isinstance(spec, str):
            if spec in body_txt:
                matches.append((m, body_txt))
        else:
            before, (_, _, full) = spec
            if before + to_ls(full) in body_txt:
                matches.append((m, body_txt))
    assert len(matches) == 1, f'SPLIT_NOTES {spec!r}: expected 1 matching note, found {len(matches)}'
    m, body_txt = matches[0]
    side_code = m.group(1)
    if isinstance(spec, str):
        idx = body_txt.index(spec) + len(spec)
        part1 = body_txt[:idx].rstrip()
        part2 = body_txt[idx:].lstrip()
    else:
        before, (pfx, sfx, full) = spec
        full_w, pfx_w, sfx_w = to_ls(full), to_ls(pfx), to_ls(sfx)
        clean_title = full.replace('ſ', 's').replace('{{ls}}', 's')
        idx = body_txt.index(before + full_w)
        part1 = body_txt[:idx + len(before)] + f'{{{{hws|{pfx_w}|{full_w}|title={clean_title}}}}}'
        part2 = f'{{{{hwe|{sfx_w}|{full_w}|title={clean_title}}}}}' + body_txt[idx + len(before) + len(full_w):]
    if len(re.findall(r"(?<!')''(?!')", part1)) % 2:
        part1 += "''"
        part2 = "''" + part2
    assert part1 and part2, f'SPLIT_NOTES {spec!r}: empty split half'
    # the rest rides along in <includeonly>, so the transcluded chapter shows one note
    new_tpl = f'{{{{outside {side_code}|{text.note_param(part1 + part2)}{text.join_tail(part1, part2)}}}}}'
    return page_body[:m.start()] + new_tpl + page_body[m.end():], part2






def _auto_split(sp, S, k):
    """A split pagebreaks.refine() found, while the page it names still opens with that word
    (an override may have moved the start): (first part, rest, whole word) or None."""
    if not sp or k >= len(S):
        return None
    plain = re.sub(r"\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|''|[‖∷*†]", '', S[k]['text'].replace('{{ls}}', 'ſ')).strip()
    return sp if plain.startswith(sp[2]) else None


def carry_chapter_sentinels(S, starts):
    """A page that breaks between a book title and its CHAP. I (Osee p. 810): the chapter sentinel moves to the
    {{Chapter|…}} that opens the next page, so the title stays in the section open above it."""
    bounds = list(starts) + [len(S)]
    for n in range(len(starts)):
        a, b = bounds[n], bounds[n + 1]
        b = min(b, len(S))
        ks = [k for k in range(a, b) if CHSEC in S[k]['text']]
        if not ks:
            continue
        k = ks[-1]
        if '{{Chapter|' in S[k]['text'].split(CHSEC)[-1] or any('{{Chapter|' in S[j]['text'] for j in range(k + 1, b)):
            continue
        nxt = next((j for j in range(b, bounds[n + 2] if n + 2 < len(bounds) else len(S)) if '{{Chapter|' in S[j]['text']), None)
        if nxt is None:
            continue
        S[k]['text'] = S[k]['text'].replace(CHSEC, '')
        S[nxt]['text'] = CHSEC + S[nxt]['text']


def apply_page_starts(S, starts, run=None):
    return alignmod.apply_page_starts(S, starts, book_name=run.book if run is not None else BOOK,
                                      first=run.first if run is not None else FIRST)


def export_paragraphs(S, paras, run=None):
    return alignmod.export_paragraphs(S, paras, out_dir=run.out if run is not None else OUT,
                                      book_name=run.book if run is not None else BOOK)


def write_argument(book, wiki, run=None, inline=False):
    """The Argument page before chapter 1 (mark 114), from the book's first intro. The print
    sets it in italic, with quotations in roman: the data's <i> spans are the roman ones.
    Its margin notes stand in the outer margin; a note starting with '*' prints a '*' in the text.
    inline: the Argument shares its page with the book's title (ARGUMENT_ON_TITLE_PAGE): return its text."""
    cfg = run.cfg if run is not None else CFG
    book_name = run.book if run is not None else BOOK
    roman = cfg.argument_roman
    body = ''
    if book_name == '1-kings':
        # p. 572 opens with the continuation of the General Argument of Kings (started on Ruth p. 571),
        # followed by a rule and the Argument of 1 Kings.
        gen = book['intros'][1]
        cut = gen['text'].index('Prieſthood to Samuel')
        cont = {'text': gen['text'][cut:], 'notes': gen.get('notes', [])[4:]}
        cont_notes = iter(n['text'] for n in cont['notes'])
        def cont_mark(m):
            t = next(cont_notes)
            is_in = (run is not None and run.vol.unstarred_refs
                     and (t.startswith('<i>') or bool(re.match(r'^\d+\.', t))))
            return margin('\x02' if is_in else '\x01', finish(t, run=run))
        cont_paras = render_argument_paras(cont, 0, cont_mark, run=run)
        # No drop initial on the continuation paragraph: strip {{dropinitial|P}} -> P
        cont_paras[0] = re.sub(r'^\{\{dropinitial\|([^}]*)\}\}\'\'', r"''\1", cont_paras[0])
        body = '\n\n'.join(cont_paras) + '\n\n{{rule|80%}}\n\n' + argument_body(book['intros'][0], 0, roman, run=run)
    elif (prev := next((k for k, v in TRAILING_ARGUMENTS.items() if v['next'] == book_name), None)):
        body = '\n\n'.join(trailing_rest_paras(prev, run.data if run is not None else DATA, run=run))
        for ii in cfg.argument_intros:  # a further intro on the Argument page (1610 p. 373: Ecclesiasticus's Prologue)
            if ii != TRAILING_ARGUMENTS[prev].get('intro', 0):
                r = (ii in roman) if isinstance(roman, tuple) else roman
                body += '\n\n' + argument_body(book['intros'][ii], ii, r, run=run)
    else:
        for ii in cfg.argument_intros:
            r = (ii in roman) if isinstance(roman, tuple) else roman
            body += ('\n\n' if body else '') + argument_body(book['intros'][ii], ii, r, run=run)
    return write_argument_pages(body, wiki, run=run, inline=inline)


def argument_letters(intro, places):
    """ARGUMENT_LETTERS: each place's letter as a superscript in the text; a note with several
    letters on a line per letter ("Hier. in Catal.{{br}}a Io. 21, 20.{{br}}b Mat. 4, 21.")."""
    txt = intro['text']
    for p in places:
        pat = r'(?<![\wſ])' + re.escape(p[0]) + r'(?= ' + re.escape(p[2:]) + ')'
        assert len(re.findall(pat, txt)) == 1, ('ARGUMENT_LETTERS', p)
        txt = re.sub(pat, f'<sup>{p[0]}</sup>', txt)
    notes = [dict(n, text=re.sub(r' (?=[a-d] [A-Z])', '{{br}}', n['text'])) for n in intro.get('notes', [])]
    return dict(intro, text=txt, notes=notes)


def argument_body(intro, ii, roman, run=None):
    book_name = run.book if run is not None else BOOK
    if (book_name, ii) in ARGUMENT_LETTERS:
        intro = argument_letters(intro, ARGUMENT_LETTERS[book_name, ii])
    notes = iter(intro.get('notes', []))  # in the order their markers appear in the text

    def mark(m):
        n = next(notes)
        t = n['text']
        is_in = t in INNER_ARGUMENT_NOTES or (
            run is not None and run.vol.unstarred_refs
            and (t.startswith('<i>') or bool(re.match(r'^\d+\.', t)))
        )
        s = '\x02' if is_in else '\x01'  # outer / inner: the page's parity decides
        if n.get('star'):  # the print's * in the text (Cant Argument wiki 334, 1 Mach Argument)
            return margin(s, finish(margin_star(t, run), run=run)) + '* '
        return margin(s, finish(t, run=run)) + ('* ' if t.startswith('*') and not re.match(r'\*\s*\d', t) else '')

    lines = ARGUMENT_TITLES.get((book_name, ii))
    if lines and intro['text'].startswith(lines[-1][1] + '\n\n'):  # a subtitle the data also keeps in its text
        intro = dict(intro, text=intro['text'][len(lines[-1][1]) + 2:])
    paras = render_argument_paras(intro, roman, mark, run=run)
    if not lines:
        t1, t2 = re.match(r'(.* OF) (.*)', intro['title']).groups()
        lines = [('x-larger', t1), ('larger', t2)]
    # a line with no size is set at the text size (1 Esdras 954: the essay's subtitle)
    head = '\n'.join(f'{{{{c|{{{{{size}|{line}}}}}}}}}' if size else f'{{{{c|{line}}}}}' for size, line in lines)
    return re.sub(r'<sup>([^<]*)</sup>', r'{{sup|\1}}', head + '\n\n' + '\n\n'.join(paras))


def write_argument_pages(body, wiki, run=None, inline=False):
    book_name = run.book if run is not None else BOOK
    out_dir = run.out if run is not None else OUT
    vol = run.vol if run is not None else volume.load()
    sp = ARGUMENT_SPLIT.get(book_name)
    pages = [body]
    if sp:  # the Argument runs over two scan pages, the second word broken across them
        cut, after = sp
        m = re.search(r'(\S+) ' + re.escape(after), body)
        full, i = m.group(1), m.start()
        first, cont = full[:cut], full[cut:]
        clean_title = full.replace('ſ', 's')
        pages = [body[:i] + '{{hws|' + to_ls(first) + '|' + to_ls(full) + '|title=' + clean_title + '}}',
                 '{{hwe|' + to_ls(cont) + '|' + to_ls(full) + '|title=' + clean_title + '}}' + body[i + len(full):]]
    for snippet in ARGUMENT_BREAKS.get(book_name, []):
        if isinstance(snippet, tuple):  # the break falls inside a word (1 Esdras command-/mentes)
            snip, word, cut = snippet
            i = pages[-1].index(snip) + snip.index(word)
            clean_title = word.replace('ſ', 's')
            left_page = pages[-1][:i] + '{{hws|' + to_ls(word[:cut]) + '|' + to_ls(word) + '|title=' + clean_title + '}}'
            right_page = '{{hwe|' + to_ls(word[cut:]) + '|' + to_ls(word) + '|title=' + clean_title + '}}' + pages[-1][i + len(word):]
        else:
            i = pages[-1].index(snippet)
            left_page = pages[-1][:i].rstrip(' ')
            right_page = pages[-1][i:]
        # a break between paragraphs: ProofreadPage trims the page's trailing blank line, so the paragraph
        # end is a {{nop}} (none before a heading, which is its own block: p. 1009, Tobias's Argument)
        para_end = left_page.endswith('\n')
        left_page = left_page.rstrip('\n')
        if left_page.count("''") % 2 != 0:
            left_page += "''"
            right_page = "''" + right_page
        if para_end and not right_page.lstrip().startswith('{{c|'):
            left_page += '\n{{nop}}'
        pages[-1:] = [left_page, right_page]
    for k, arg_text in enumerate(pages):
        pg = wiki + k
        outer = 'left' if pg % 2 == 0 else 'right'
        inner = 'right' if outer == 'left' else 'left'
        side = sidenotes_page(pg, run=run)
        if side:  # \x01 outer, \x02 inner: the sentinels sidenotes_body() resolves
            arg_text = sidenotes_body(arg_text.replace(margin('\x01', '')[:-2], '{{MOUTER|').replace(margin('\x02', '')[:-2], '{{MINNER|'), inner, outer,
                                     notes_after_word=run is not None and run.cfg.chapter_pages)
            arg_text = re.sub(r' (\{\{outside (?:R?L|R)\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}[,.;:?!\)])', r'\1', arg_text)
        arg_text = arg_text.replace('\x01', outer).replace('\x02', inner)
        nxt = pages[k + 1].split()[0] if book_name in ARGUMENT_BREAKS and k + 1 < len(pages) else ''
        foot = footer(CATCHWORDS.get((book_name, pg), nxt))
        if side:
            head_open, foot = '{{sidenotes begin}}', (foot + '\n' if foot else '') + '{{sidenotes end}}'
        else:
            head_open = ''
        if k == len(pages) - 1 and book_name in ARGUMENT_BREAKS:
            arg_text += '\n{{nop}}'  # the next page opens a book
        left = pg % 2 == 0 or (k == 0 and book_name in ('mark', 'luke'))  # Mark's and Luke's published first page
        head = f'{{{{rh|{vol.printed(pg)}||}}}}' if left else f'{{{{rh|||{vol.printed(pg)}}}}}'
        ov = run.vol.render_running(pg, printed=vol.printed(pg), verso='', recto='', cha='') if run is not None else None
        if ov is not None:  # the Argument pages' own running heads (1 Esdras 955-963: "Continuance of the")
            head = ov
        arg_text = re.sub(r'(?m)^(Who[sſ]e excellencie [^\n]*)$', r'{{c|{{larger|\1}}}}', arg_text)  # John: the print's centred heading
        arg_body = text.unitalic_digits(to_ls(sc_wiki(arg_text)))
        if inline:  # the body page that follows on the same page carries the head, the foot and {{sidenotes …}}
            return arg_body
        title_cap = run.vol.rh_title_cap if run is not None else False
        (out_dir / f'{pg}.wiki').write_text(unicodedata.normalize('NFC', '<noinclude><pagequality level="1" user="" />' + head_open + to_ls(rh_small_caps(head, title_cap=title_cap)) +
                                            '</noinclude>' + arg_body +
                                            '<noinclude>' + text.unitalic_digits(to_ls(foot)) + '</noinclude>\n'))


def page_guard(run, pages, bodies, cfg_raw, maxp):
    """Errors that mean a page's body is not that page's text: too few scans for the books.json range
    (one was dropped: page 953 never generated), or bodies matching a neighbouring scan (all of
    2 Paralipomenon 899-952 posted one page off, Nov 2026). Exempt pages: overrides.SHIFT_OK."""
    errs = []
    want = cfg_raw['last'] - run.first + 1 if 'last' in cfg_raw and maxp is None else None
    if want is not None and not run.cfg.scripture_pages and len(pages) < want:
        errs.append(f'books.json {run.book} runs {run.first}-{cfg_raw["last"]} ({want} pages) but the OCR has only '
                    f'{len(pages)} scans: a scan is missing or was dropped by the ordering, and the bodies after it shift')
    for n, own, d, other in alignmod.page_shifts(bodies, [p.get('text', '') for p in pages]):
        wiki = run.first + n
        if (run.book, wiki) in SHIFT_OK:
            continue
        errs.append(f'p.{wiki}: body matches scan {pages[n + d]["src"]} ({other:.0%}) better than its own '
                    f'{pages[n]["src"]} ({own:.0%}): pages shifted by {d:+d}')
    texts = [p.get('text', '') for p in pages]
    for n, d, k in alignmod.page_number_shifts(texts, [run.vol.printed(run.first + i) for i in range(len(pages))]):
        wiki = run.first + n
        if (run.book, wiki) in SHIFT_OK:
            continue
        errs.append(f'p.{wiki}: from scan {pages[n]["src"]}, {k} running heads in a row read the printed number '
                    f'{d:+d} from the page they are placed on: the scan list is shifted (a scan dropped or doubled before it)')
    return errs


def main(argv):
    orn_flag = '--ornaments' in argv
    argv = [a for a in argv if a != '--ornaments']
    repo, book_name, first, out_dir = Path(argv[0]), argv[1], int(argv[2]), Path(argv[3])
    data_dir = repo / 'static/data/odr-original'
    vol = volume.load(repo / paths.WS_REL)
    cfg_raw = load_books(repo).get(book_name, {})
    cfg = config.from_dict(book_name, cfg_raw or {'first': first, 'last': 0})  # a book not in books.json: defaults
    maxp = int(argv[4]) if len(argv) > 4 else None  # None: stop at books.json "last"
    orn = repo / ORN_JSON
    ornaments = json.loads(orn.read_text()) if orn.exists() and (orn_flag or cfg_raw.get('ornaments')) else {}
    run = BookRun(repo=repo, book=book_name, first=first, out=out_dir, maxp=maxp or 10 ** 6,
                  cfg=cfg, vol=vol, data=data_dir, ornaments=ornaments)
    under = repo / paths.WS_REL / 'commentary.json'  # commentary.py
    if under.exists():
        run.commentary = {tuple(int(x) for x in k.split(':')): v
                          for k, v in json.loads(under.read_text()).get(book_name, {}).items()}
    book = json.loads((run.data / f'{run.book}.json').read_text())
    UNRENDERED.clear()
    # A chapter 0 is not printed text: in Tobias it is a stray modern copy of the Argument (the print has
    # the Argument once, in intros). verify-ebooks.ts skips it the same way.
    book['chapters'] = [c for c in book['chapters'] if c.get('chapter') != 0]
    arg_inline = ''  # an Argument set above the book's title on the same page (ARGUMENT_ON_TITLE_PAGE)
    if run.cfg.argument_page == run.first:
        run.out.mkdir(parents=True, exist_ok=True)
        if run.book in ARGUMENT_ON_TITLE_PAGE:
            arg_inline = write_argument(book, run.first, run=run, inline=True)
        else:
            write_argument(book, run.first, run=run)
        run.first += config.argument_pages(run.book, run.repo)
    if run.cfg.running is None:  # the Argument needs none; the scripture pages do
        sys.exit(f"books.json {run.book}: no 'running' ([verso, recto] running heads); add it before generating the scripture pages (PLAYBOOK 'Start a new book')")
    if maxp is None:
        run.maxp = cfg_raw['last'] - run.first + 1 if 'last' in cfg_raw else 10 ** 6
    ann = {}
    for f in sorted((run.data / run.book / 'annotations').glob('*.json')):
        a = json.loads(f.read_text()); ann[a['chapter']] = a['annotations']
    S = build_stream(book, ann, run=run)
    opened_by = next((k for k, v in TRAILING_OPENINGS.items() if v['next'] == run.book), None)
    open_label = None
    if opened_by:  # the previous book's last page printed our opening: our pages start after its cut
        head, S = split_opening(S, TRAILING_OPENINGS[opened_by]['cut'], f'{opened_by} -> {run.book}')
        chs = re.findall(r'\{\{Chapter\|(\d+)\|', ''.join(t['text'] for t in head))
        open_label = f'{run.book}-ch{chs[-1]}' if chs and run.cfg.chapter_pages else None
    max_p = min(run.maxp, run.cfg.scripture_pages or 10 ** 6)
    pages = book_pages(run.book, os.environ.get('WS_OCR') or run.cfg.ocr)[:max_p]
    run.out.mkdir(parents=True, exist_ok=True)
    starts, paras, quality = align(pages, S, run=run)
    auto_split, break_log, vis_edges = {}, [], []
    if run.vol.vision_breaks and not (sources._tk_dir() / run.book / 'manifest.json').exists():
        # the printed catchword fixes each break (PAGE_STARTS / SPLIT_WORDS / CATCHWORDS still win)
        starts, auto = pagebreaks.refine(S, starts, pages, sources._tk_dir(), log=break_log, first=run.first)
        vis_edges = [pagebreaks.edges(pagebreaks.vision_tsv(p['src'], sources._tk_dir())) for p in pages]
        auto_split = {run.first + k: v for k, v in auto.items()}
    apply_page_starts(S, starts, run=run)
    if run.cfg.chapter_pages:
        carry_chapter_sentinels(S, starts)
    (run.out / 'tokens.json').write_text(json.dumps(
        [dict(ch=t.get('ch'), verse=t.get('verse'), w=t.get('w'), ann=t.get('ann'), kind=t['kind'], text=SENT.sub('', t['text']),
              tags=re.findall(r'⟦([^⟧]*)⟧', t['text']), ocr=t.get('ocr'), box=t.get('box'))
         for t in S if t['kind'] in ('verse', 'ann')], ensure_ascii=False))
    move_bars(S, run=run)
    export_paragraphs(S, paras, run=run)
    run.out.mkdir(parents=True, exist_ok=True)
    report = []
    qa_warnings = []
    shift_bodies = []
    verso_t, recto_t = run.cfg.running
    ital_carry = False
    carried_note = ''
    chapter_label = open_label or f'{run.book}-intro'  # chapter_pages: the section label open at the top of the next page
    for n, p in enumerate(pages):
        wiki = run.first + n
        a, b = starts[n], (starts[n + 1] if n + 1 < len(starts) else len(S))
        printed = run.vol.printed(wiki)
        side_inner, side_outer = ('left', 'right') if wiki % 2 else ('right', 'left')
        chs = [t['ch'] for t in S[a:b] if t['kind'] == 'verse'] or [S[a]['ch'] if a < len(S) else 0]
        if run.cfg.running_topics is not None:
            raw_lbl = next((lbl for a_, b_, lbl in run.cfg.running_topics if a_ <= wiki <= b_), '')
            cha = raw_lbl[wiki % 2] if isinstance(raw_lbl, (list, tuple)) else raw_lbl
        else:
            cha = f'CHA. {to_roman(max(chs))}.'
        hw = run.cfg.holy_week
        num = printed
        if hw and hw[0] <= wiki <= hw[1] and wiki not in hw[2]:
            num = f'{printed} HOLY weeke.' if wiki % 2 else f'HOLY weeke. {printed}'
        header = (f'{{{{rh|{cha}|{recto_t}|{num}}}}}' if wiki % 2 else f'{{{{rh|{num}|{verso_t}|{cha}}}}}')
        ov_head = run.vol.render_running(wiki, printed=printed, verso=verso_t, recto=recto_t, cha=cha)
        if ov_head is not None:
            header = ov_head
        elif n == 0 and run.book not in ('2-peter', '2-john', '3-john', 'jude', 'apocalypse') and not opened_by:
            fc = (cha if (run.book == 'mark' or run.cfg.running_topics is not None) else cha.replace('CHA.', 'CHAP.')) if run.cfg.first_head_cha else ''
            header = f'{{{{rh|{fc}||{printed}}}}}' if wiki % 2 else f'{{{{rh|{printed}||{fc}}}}}'
        body = ''
        for i in range(a, min(b, len(S))):  # a mis-aligned book can run out of text: the page guard reports it
            t = S[i]
            sep = '' if i == a else ('\n\n' if opens_para(S, i, paras) else ' ')
            if t.get('block') and t['kind'] in ('title', 'annhead') and i > a and S[i - 1]['kind'] == t['kind']:
                sep = '\n'
            body += sep + t['text']
        body = tidy_space(SENT.sub('', body))
        sp = SPLIT_WORDS.get((run.book, wiki)) or _auto_split(auto_split.get(wiki), S, b)
        if sp:
            clean_title = sp[2].replace('ſ', 's')
            hws = '{{hws|' + to_ls(sp[0].rstrip('-')) + '|' + to_ls(sp[2]) + '|title=' + clean_title + '}}'
            if b < len(S) and ("''" + sp[2] in S[b]['text'] or "''" + to_ls(sp[2]) in S[b]['text']):
                hws = "''" + hws + "''"  # an italic word stays italic on both pages
            body += ' ' + hws
        sp = SPLIT_WORDS.get((run.book, wiki - 1)) or _auto_split(auto_split.get(wiki - 1), S, a)
        if sp:
            m = re.match(r"^((?:\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[*∷†‖] ?|''|\s)*)" + re.escape(to_ls(sp[2])), body) \
                or re.match(r"^((?:\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[*∷†‖] ?|''|\s)*)" + re.escape(sp[2]), body)
            assert m, (wiki, body[:80])
            clean_title = sp[2].replace('ſ', 's')
            body = body[:m.start() + len(m.group(1))] + '{{hwe|' + to_ls(sp[1]) + '|' + to_ls(sp[2]) + '|title=' + clean_title + '}}' + body[m.end():]
        # italics are balanced per page (an unclosed '' breaks the page view): close at the page end, reopen on the next
        if ital_carry:
            body = "''" + body
        if len(re.findall(r"(?<!')''(?!')", body)) % 2:
            body += "''"
            ital_carry = True
        else:
            ital_carry = False
        body = end_body(body, (b < len(S) and (opens_para(S, b, paras) or S[b]['text'].startswith('<col-left>'))) or (wiki in run.vol.nop_pages))
        sidenotes = sidenotes_page(wiki, run=run)
        if sidenotes:
            body = sidenotes_body(body, side_inner, side_outer, book=run.book, notes_after_word=run.cfg.chapter_pages)
        body = body.replace('{{MINNER|', '{{MarginNote|margin=' + side_inner + '|margin-width=65|text=')
        body = body.replace('{{MOUTER|', '{{MarginNote|margin=' + side_outer + '|margin-width=65|text=')
        def _catch(k):
            t = DROPI.sub(r'\1', SENT.sub('', S[k]['text'].replace(ESSAY, '')))
            # a chapter's opening word (A + N{{sc|d}}): the print's catchword is plain capitals, AND
            t = re.sub('([A-ZÆŒ])' + SC0 + '([^' + SC1 + ']+)' + SC1, lambda m: m.group(1) + m.group(2).upper(), t)
            return re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[‖∷*†' + SUP0 + SUP1 + ']', '', t).strip()
        bc = b
        while bc + 1 < len(S) and re.fullmatch(r'[a-d]', _catch(bc)):
            bc += 1  # a margin letter before the first word is not the printer's catchword
        catch = _catch(bc) if b < len(S) else CATCHWORDS.get((run.book, wiki), '')
        if b < len(S) and S[b]['kind'] in ('annhead', 'chap', 'title'):
            # the next page opens with a heading: take the print's catchword ("Annot-", "Chap.") from the OCR
            tail = [l for l in p['text'].splitlines() if l.strip()]
            catch = CATCHWORDS.get((run.book, wiki)) or (tail[-1].split()[-1] if tail else '')
        if run.vol.vision_breaks and b < len(S) and n < len(vis_edges) and vis_edges[n]:
            catch = pagebreaks.print_catch(vis_edges[n]['catch'], S, bc, _catch, catch,
                                           heading=S[b]['kind'] in ('annhead', 'chap', 'title'))
        if (run.book, wiki) not in SPLIT_WORDS and _auto_split(auto_split.get(wiki), S, b):
            catch = to_ls(auto_split[wiki][1])  # the print's catchword is the rest of the split word
        catch = CATCHWORDS.get((run.book, wiki), catch)
        foot = footer(catch, ital_carry=ital_carry)
        if sidenotes:
            header = '{{sidenotes begin}}' + header
            foot = (foot + '\n' if foot else '') + '{{sidenotes end}}'
        page_body = render_two_cols(text.unitalic_digits(to_ls(sc_wiki(body).replace('‖', '{{sup|‖}}').replace(SUP0, '{{sup|').replace(SUP1, '}}'))))
        if carried_note:
            side_code = 'R' if side_outer == 'right' else 'L'
            cn_prefix = '1=' if '=' in re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', '', carried_note) else ''
            page_body = f'<noinclude>{{{{outside {side_code}|{cn_prefix}{carried_note}}}}}</noinclude>' + page_body
            carried_note = ''
        sn = SPLIT_NOTES.get((run.book, wiki))
        if sn:
            page_body, carried_note = split_margin_note(page_body, sn)
        if SEC in page_body:
            nxt = next_in_stream(run.book)
            if run.cfg.chapter_pages:
                page_body, chapter_label = chapter_shared_page(page_body, chapter_label, run.book, nxt)
            else:
                page_body = wrap_sections(page_body.replace(SEC, section_split(run.book, nxt), 1))
        elif run.cfg.chapter_pages:
            page_body, chapter_label = chapter_sections(page_body, chapter_label, run.book)
        page_foot = text.unitalic_digits(to_ls(sc_wiki(foot)))
        if arg_inline and n == 0:
            label = f'{run.book}-intro'
            page_body = (f'<section begin="{label}" />{arg_inline}<section end="{label}" />\n\n' if run.cfg.chapter_pages
                         else arg_inline + '\n\n') + page_body
        (run.out / f'{wiki}.wiki').write_text(unicodedata.normalize('NFC', '<noinclude><pagequality level="1" user="" />' + to_ls(rh_small_caps(header, title_cap=run.vol.rh_title_cap)) +
                                              # the print's ‖, ∷ and margin letters (a–d) are raised marks in the body text
                                              '</noinclude>' + page_body + '<noinclude>' + page_foot + '</noinclude>\n'))
        report.append(f'{wiki} {p["src"]} ch{p["chapters"]} tokens {a}-{b} match {quality[n]:.0%}')
        shift_bodies.append(page_body)
        # Structural QA checks for new books: flag shifted page breaks, missing Arguments, orphans, & split-note candidates
        ocr_w = len(re.findall(r'[A-Za-zſ]{2,}', p.get('text', '')))
        wiki_plain = re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', ' ', page_body)
        wiki_w = len(re.findall(r'[A-Za-zſ]{2,}', wiki_plain))
        if ocr_w >= 40:
            ratio = wiki_w / ocr_w
            if ratio < 0.78 or ratio > 1.28:
                qa_warnings.append(f'  p.{wiki}: word-count ratio {ratio:.2f} (wiki={wiki_w}, ocr={ocr_w}) — check PAGE_STARTS or missing Argument')
        orphan = text.orphan_foot_kind(page_body)
        if orphan:
            if orphan[0] == 'heading':
                qa_warnings.append(f'  p.{wiki}: trailing heading at page foot — check PAGE_STARTS')
            else:
                qa_warnings.append(f'  p.{wiki}: short drop-initial tail at page foot — check PAGE_STARTS')
        if not sn and page_body:
            for nm in re.finditer(r'\{\{outside (?:R?L|R)\|((?:[^{}]|\{\{[^{}]*\}\})*)\}\}', page_body):
                if nm.start() >= len(page_body) * 0.82 and len(nm.group(1)) >= 140:
                    qa_warnings.append(f'  p.{wiki}: long foot margin note ({len(nm.group(1))} chars) — check SPLIT_NOTES')
    for (bk, wiki), tail in CARRIED_NOTES.items():
        if bk == run.book and run.first < wiki < run.first + len(pages):
            join_carried_note(run.out, wiki, tail)
    for bk, ch, v in sorted(CROSS_PAGE_MERGE):
        if bk == run.book:
            cross_page_merge(run.out, range(run.first, run.first + len(pages)), ch, v)
    guard = page_guard(run, pages, shift_bodies, cfg_raw, maxp)
    for (_, uch, uv, kind, lbl), utext in sorted(UNRENDERED.items(), key=lambda kv: kv[0][1:]):
        qa_warnings.append(f'  {uch}:{uv}: unrendered {kind} [{lbl}] (no marker in the verse text): {utext[:80]!r}')
    if qa_warnings:
        report.append('\nQA warnings (check before proofing):')
        report.extend(qa_warnings)
    report.append('\nMark differences (wiki page, ch:v, our token, OCR mark, our mark):')
    for d in run.markdiff:
        report.append(f'  {run.first + d["page"]} {d["ch"]}:{d["verse"]} …{d["token"]!r} ocr={d["ocr"] or "-"} ours={d["ours"] or "-"}')
    (run.out / 'markdiff.json').write_text(json.dumps(run.markdiff, ensure_ascii=False, indent=0))
    report.append('\nMacron candidates (page, OCR, ours):')
    for i, raw, ours in run.macron:
        report.append(f'  {run.first + i} ocr {raw!r}  ours …{ours!r}')
    if break_log:
        report.append('\nPAGE BREAKS moved to the printed catchword (pagebreaks.refine; check with rh.py page-breaks --sheet):')
        report += break_log
        report.append('  split words: ' + ', '.join(f"{n}: {v[0]}-|{v[1]}" for n, v in sorted(auto_split.items())) if auto_split else '  split words: none')
    if guard:
        report.append('\nPAGE GUARD ERRORS (bodies are not their own pages; fix the scan order or PAGE_STARTS):')
        report.extend('  ' + e for e in guard)
    (run.out / 'report.txt').write_text('\n'.join(report) + '\n')
    print('\n'.join(report[:40]))
    if qa_warnings:
        print('\nQA warnings (check before proofing):')
        print('\n'.join(qa_warnings))
    if guard:
        sys.stderr.write('PAGE GUARD (bodies are not their own pages; do not post):\n' + '\n'.join('  ' + e for e in guard) + '\n')
        if os.environ.get('RHEMES_GUARD') != 'warn':
            sys.exit(2)
