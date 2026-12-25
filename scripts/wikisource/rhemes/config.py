"""Per-book settings from books.json (spec §8): starting a book is data, not code.
Patches the print needs at a page or verse (code-shaped) are in overrides.py.

Keys of a book in books.json (only `first` and `last` are required):
  first, last       first and last wiki page of the book
  ornaments         emit woodcut initials, headpieces, tailpieces (owner: off for now)
  golden            generate.py reproduces the committed pages byte for byte (tests/test_golden.py)
  ocr               OCR the alignment reads: "tesseract" (default) or "transkribus"; WS_OCR overrides.
                    Matthew was done with Tesseract and its pages stay as they are; Transkribus reads
                    the print better from Mark on.
  title_end         last line of the book title on its first page
                    ("THE HOLY GOSPEL / OF IESVS CHRIST ACCOR- / DING TO ...")
  argument_page     wiki page of the book's Argument, printed before chapter 1
                    (generated when it is the first page asked for)
  argument_intros   intros printed as the Argument, in print order (default [0]; Romans: [1, 0],
                    the General Argument of the Epistles, then its own)
  argument_roman    the Argument is set in roman with italic quotations (the data's <i> is italic);
                    Mark's, Luke's and John's are italic. A list names the intros set in roman
                    (1 Esdras [1]: the fifth-age Continuance essay is roman, its Argument italic)
  first_head_cha    the first page's head prints the chapter beside the page number
                    (mark 115: "CHA. I." … "87")
  scripture_pages   number of scripture pages (excluding end-matter tables/creed) for book alignment
  running           [verso, recto] running heads. Matthew's recto heads (pages 33-113) and title
                    (page 31) print a single W sort, not vv. Luke read on pdf 163, 164; John on
                    pdf 245, 246; Mark on 1/2, 5/1, 16/1.
  holy_week         {"first", "last", "skip"}: "HOLY" beside the page number, "weeke." under it,
                    top outer corner, from wiki page first to last except the skip pages (checked on
                    the scans; Luke and John read on the head corners of every page, Mark on every page)
  sidenotes         the sidenotes format ({{sidenotes begin}}, {{verse|…|align=float}}† and
                    {{outside L}}/{{outside R}}, after Page:1610_Douai_Old_Testament.pdf/336) is the default for
                    every page; false keeps a book on {{MarginNote}} and {{verse}}, [first, last] limits it
                    to those wiki pages
  chapter_pages     the main namespace gives the book one subpage per chapter (…/Genesis/Chapter 1): the
                    pages label each chapter "<book>-ch<N>", one label after the other, chapter 1 from the
                    book title on (owner, 2026-11-30); what comes before the title (the Argument) stays on
                    the book page (a book too large for one transclusion: 2 MB post-expand limit)
"""
from typing import NamedTuple

from . import sources


class Book(NamedTuple):
    name: str
    first: int
    last: int
    ornaments: bool = False
    golden: bool = False
    ocr: str = 'tesseract'
    title_end: str | None = None
    title_lines: tuple | None = None  # optional ((size, text), ...) overriding hardcoded NT title patterns
    argument_page: int | None = None
    argument_intros: tuple = (0,)
    argument_roman: bool | tuple = False  # True, False, or the intro indexes set in roman
    first_head_cha: bool = False
    scripture_pages: int | None = None
    running: tuple | None = None
    running_topics: tuple | None = None  # optional ((first_wiki, last_wiki, label), ...) for OT topical heads
    holy_week: tuple | None = None  # (first, last, frozenset of skipped pages)
    sidenotes: bool | tuple = True  # True (the whole book), False, or (first, last) wiki pages
    chapter_pages: bool = False  # one main-namespace subpage per chapter; chapter section labels on the pages
    ocr_insert: tuple = ()  # extra wiki pages inserted into ocrdiff's scan stream (e.g. shared opening pages)
    ocr_intro_order: tuple | None = None  # optional intro order override for ocrdiff alignment


KEYS = set(Book._fields) - {'name'}


def from_dict(name, d):
    """A Book from its books.json entry; an unknown key is an error, not ignored."""
    unknown = set(d) - KEYS
    if unknown:
        raise ValueError(f'books.json {name}: unknown key(s) {sorted(unknown)}; known: {sorted(KEYS)}')
    d = dict(d)
    if 'argument_intros' in d:
        d['argument_intros'] = tuple(d['argument_intros'])
    if 'ocr_insert' in d:
        d['ocr_insert'] = tuple(d['ocr_insert'])
    if 'ocr_intro_order' in d and d['ocr_intro_order'] is not None:
        d['ocr_intro_order'] = tuple(d['ocr_intro_order'])
    if isinstance(d.get('argument_roman'), list):
        d['argument_roman'] = tuple(d['argument_roman'])
    if isinstance(d.get('sidenotes'), list):
        d['sidenotes'] = tuple(d['sidenotes'])
    if 'running' in d:
        d['running'] = tuple(d['running'])
    if 'running_topics' in d:
        d['running_topics'] = tuple(
            (int(a), int(b), tuple(str(x) for x in lbl) if isinstance(lbl, list) else str(lbl))
            for a, b, lbl in d['running_topics']
        )
    if 'title_lines' in d:
        d['title_lines'] = tuple(tuple(pair) for pair in d['title_lines'])
    if 'holy_week' in d:
        hw = d['holy_week']
        d['holy_week'] = (hw['first'], hw['last'], frozenset(hw.get('skip', [])))
    return Book(name, **d)


def books(repo=None):
    return {name: from_dict(name, d) for name, d in sources.load_books(repo).items()}


def book(name, repo=None):
    return from_dict(name, sources.load_books(repo)[name])


def argument_pages(name, repo=None):
    """Wiki pages the book's Argument takes before chapter 1: 0 without one, 2 when one word is split
    across its two pages (John), else one per page break in the print (Acts 3, Romans 5) or 1; 0 when the
    Argument shares its page with the book's title (ARGUMENT_ON_TITLE_PAGE)."""
    from .overrides import ARGUMENT_BREAKS, ARGUMENT_SPLIT, ARGUMENT_ON_TITLE_PAGE
    if book(name, repo).argument_page is None or name in ARGUMENT_ON_TITLE_PAGE:
        return 0
    return 2 if name in ARGUMENT_SPLIT else len(ARGUMENT_BREAKS.get(name, [])) + 1
