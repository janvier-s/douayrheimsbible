"""Wikisource page generator v2: page breaks and paragraphs from the OCR.

python3 -I scripts/wikisource/rh.py generate <repo> <book> <first-wiki-page> <outdir> [max-pages]

Builds one token stream for the book from odr-original (headings, verses,
annotations), aligns the sancta-scan OCR of each page to it, cuts the stream
at the page starts and opens a paragraph wherever the print indents a line.
Also writes report.txt: alignment quality per page and macron candidates.
"""
import unicodedata
from dataclasses import dataclass, field
import json, os, re, sys, difflib
from pathlib import Path

from .sources import book_pages
from . import config, paths, sources, text
from .overrides import (ARGUMENT_TITLES, ARGUMENT_BREAKS, ARGUMENT_SPLIT, INNER_ARGUMENT_NOTES, SUMMARY_STARS,
                        SIDE_SC, PAREN_TITLES, OUTER_NOTES, INNER_NOTES, CREND_AT, BARS, PAGE_STARTS, CATCHWORDS, SPLIT_WORDS,
                        SPLIT_NOTES, MANUAL_PARAS, NO_PARAS)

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
    data: Path = paths.REPO / 'static/data/odr-original'
    ornaments: dict = field(default_factory=dict)
    markdiff: list = field(default_factory=list)
    macron: list = field(default_factory=list)


load_books = sources.load_books
ITALIC_REF = re.compile(r'^\s*(<i>)?\s*[0-9]?\.?\s*[A-Z][a-zæ]*\.\s*[0-9]')
ROMAN = ['', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIIII', 'XV',
         'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI', 'XXII', 'XXIII', 'XXIIII', 'XXV', 'XXVI', 'XXVII', 'XXVIII']


SENT = text.SENT
DROPI = text.DROPI
# Woodcut initials, headpieces and tailpieces on Commons, from ornaments.py commons:
# initial 'book/ch' -> file, letter, imgsize; headpiece/tailpiece book -> file, width.
# Off unless books.json sets "ornaments": true for the book or --ornaments is given (owner: off for now).
ORN_JSON = 'wikisource/1582-rhemes-nt/ornaments.json'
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
    depth, j = 1, i + len(tpl_open)
    while j < len(body) and depth:
        if body.startswith('{{', j):
            depth, j = depth + 1, j + 2
        elif body.startswith('}}', j):
            depth, j = depth - 1, j + 2
        else:
            if depth == 1 and body[j] == '=':
                return True
            j += 1
    return False


def sidenotes_body(body, side_inner, side_outer):
    """The page body in the sidenotes format (see above); the MINNER/MOUTER sentinels resolved."""
    # the anchor (* or ∷) goes before its note, as the 1610 pages set it; ∷ is raised like ‖
    body = re.sub(rf'((?:{_NOTE_SENT} ?)+)([*∷]) ?',
                  lambda m: ('{{sup|∷}}' if m.group(2) == '∷' else m.group(2)) + ' ' + m.group(1).rstrip() + ' ', body)
    # the print's verse-start †; a chapter's first verse sits in its drop initial's fl= and has none
    body = re.sub(r'\{\{verse\|(chapter=\d+\|verse=\d+)\}\}(?!\}) ?', r'{{verse|\1|align=float}}† ', body)
    tpl = {'left': '{{outside L|', 'right': '{{' + RIGHT_NOTE + '|'}
    body = body.replace('{{MINNER|', tpl[side_inner]).replace('{{MOUTER|', tpl[side_outer])
    for t in ('{{outside L|', '{{' + RIGHT_NOTE + '|'):
        for i in reversed([m.start() for m in re.finditer(re.escape(t), body)]):
            if _positional(t, body, i):
                body = body[:i + len(t)] + '1=' + body[i + len(t):]
    body = _drop_opening(body)
    # a line opening with * or # would become a list
    return re.sub(r'(?m)^([*#])', r'<nowiki/>\1', body)


_DROP = re.compile(r'\{\{dropinitial\|([^{}|]+)\|fl=\{\{verse\|(chapter=\d+\|verse=\d+)\}\}\}\}')
_LEFT_NOTE = re.compile(r"\{\{outside L\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\} ?")
DROP_SPAN = 160  # print characters beside a drop initial (about its two lines in the reader's column)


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
            if len(' '.join(text.wiki_to_plain(para[:n.start()]).split())) > DROP_SPAN:
                break
            notes.append(n)
        kept = ''.join(n.group(0).rstrip() for n in notes)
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


def rh_small_caps(text):
    """Running heads in small caps (owner 2026-11-21): the title in the middle all lowercase,
    the side words (CHA., HOLY) capitalized, Roman numerals kept as capitals."""
    def one(m):
        parts = re.split(r'\|(?![^{]*\}\})', m.group(1))
        if len(parts) != 3:
            return m.group(0)
        a, b, c = parts
        if re.search(r'[A-Z]{2}', b) and '{{' not in b:
            b = '{{sc|' + b.lower() + '}}'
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
    return ''.join(parts)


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


def tokens_of(text, **meta):
    """Splits rendered wikitext into word tokens; templates stick to the next word."""
    toks, depth, cur = [], 0, ''
    i = 0
    while i < len(text):
        if text.startswith('{{', i):
            depth += 1; cur += '{{'; i += 2; continue
        if text.startswith('}}', i) and depth:
            depth -= 1; cur += '}}'; i += 2; continue
        c = text[i]
        if c == ' ' and depth == 0:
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


def build_stream(book, ann, run=None):
    book_name = run.book if run is not None else BOOK
    ornaments = run.ornaments if run is not None else ORNAMENTS
    cfg = run.cfg if run is not None else CFG
    data_dir = run.data if run is not None else DATA
    S = []
    for chap in book['chapters']:
        ch = chap['chapter']
        if ch == 1:
            hp = ornaments.get('headpiece', {}).get(book_name)
            if book_name == 'acts':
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
                tt = tokens_of(title_wiki, block=True, ch=ch, kind='title')
                if hp:  # the woodcut band above the book title, riding on the title's first word
                    tt[0]['text'] = f"{{{{c|[[File:{hp['file']}|{hp['width']}]]}}}}\n" + tt[0]['text']
                S += tt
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
            S += tokens_of(head + '{{c|{{larger|{{sc|Chap. ' + ROMAN[ch] + '.}}}}}}', block=True, ch=ch, kind='chap')
            s = re.sub(r'<na>\[\d+\]</na>\s*', '', chap.get('summary', '')).strip()
            for w in SUMMARY_STARS.get((book_name, ch), []):
                s = s.replace(w, '* ' + w, 1)
            refs = [n['text'] for n in chap.get('summary_notes', []) if ITALIC_REF.match(n['text'])]
            pre = ''.join('{{MINNER|' + f"''{finish(r, run=run)}''" + '}}' for r in refs)
            if s:
                S += tokens_of(pre + "{{c|''" + finish(s, run=run) + "''}}", block=True, ch=ch, kind='summary')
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
            vt = tokens_of(finish(render_verse(v, ch, run=run), dropcap=v['verse'] == 1, ch=ch, run=run), ch=ch, kind='verse', verse=v['verse'])
            vt[0]['vstart'] = True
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
            S += vt
        anns = ann.get(ch, [])
        if anns:
            if book_name in ('philemon', '2-john', 'jude'):
                S += tokens_of('{{c|{{larger|ANNOT.}}}}', block=True, ch=ch, kind='annhead')
            else:
                S += tokens_of('{{c|{{larger|A N N O T A T I O N S}}}} {{c|{{sc|Chap. ' + ROMAN[ch] + '.}}}}', block=True, ch=ch, kind='annhead')
            for ai, a in enumerate(anns):
                at = tokens_of(finish(render_annotation(a, ch, ai, run=run), run=run), ch=ch, kind='ann', ann=ai)
                at[0]['block'] = True
                S += at
    if book_name == 'acts':
        trailer = (
            "\n\n{{c|{{smaller|The end of the Actes of the Apoſtles.}}}}\n"
            "{{c|{{smaller|Vvherevnto we ioyne for the readers behalfe, tvvo Tables of the tvvo cheefe Apoſtles, and a note of the reſt, as an abridgement of the ſaid booke, and a ſupply of ſome things not there mentioned.}}}}"
        )
        S[-1]['text'] += trailer
    elif book_name in ('1-corinthians', '1-thessalonians', '1-timothy', '2-timothy', 'titus', 'philemon'):
        next_book = {'1-corinthians': '2-corinthians', '1-thessalonians': '2-thessalonians', '1-timothy': '2-timothy', '2-timothy': 'titus', 'titus': 'philemon', 'philemon': 'hebrews'}[book_name]
        ch_num = {'1-corinthians': 16, '1-thessalonians': 5, '1-timothy': 6, '2-timothy': 4, 'titus': 3, 'philemon': 1}[book_name]
        b2 = json.loads((data_dir / f'{next_book}.json').read_text())
        if book_name == 'titus':
            intro = {'text': b2['chapters'][0]['summary'], 'notes': []}
            lines = [('larger', 'THE EPISTLE OF PAVL TO PHILEMON.'), ('larger', 'THE ARGVMENT.')]
        elif book_name == 'philemon':
            intro = b2['intros'][0]
            lines = [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'EPISTLE OF S. PAVL TO THE'), ('larger', 'HEBREVVES.')]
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
        head = '\n'.join(f'{{{{c|{{{{{size}|{line}}}}}}}}}' for size, line in lines)
        notes = iter(n['text'] for n in intro.get('notes', []))
        def mark(m):
            t = next(notes)
            return '{{MOUTER|' + finish(t, run=run) + '}}' + ('* ' if t.startswith('*') else '')
        arg_ital = (book_name == '1-corinthians')  # 2 Corinthians Argument is set in italic on p. 496 (pdf496.jpg)
        paras = []
        for k, ptext in enumerate(re.split(r'\n\n|<br/?>', intro['text'])):
            ptext = re.sub(r'\s*<mn>([^<]*)</mn>\s*', lambda m: ' ⟦mn' + m.group(1) + '⟧', ptext.strip())
            out = ''
            for j, seg in enumerate(re.split(r'</?i>', ptext)):
                lead, core, trail = re.match(r'^((?:\s|⟦[^⟧]*⟧)*)(.*?)((?:\s|⟦[^⟧]*⟧)*)$', seg, re.S).groups()
                if core:
                    core = core if (j % 2) != (0 if arg_ital else 1) else f"''{core}''"
                out += lead + core + trail
            parts = re.split(r'(⟦mn[^⟧]*⟧ ?)', out)
            for q in range(1, len(parts), 2):
                m = re.match(r'⟦mn([^⟧]*)⟧', parts[q])
                ital = len(re.findall(r"(?<!')''(?!')", ''.join(parts[:q]))) % 2
                parts[q] = ("''" if ital else '') + mark(m) + ("''" if ital else '')
            out = re.sub(r"(?<!')''''(?!')", '', ''.join(parts))
            out = re.sub(r"^''(\{\{dropinitial\|[^{}]*\}\})", r"\1''", finish(out, dropcap=(k == 0), run=run))
            out = re.sub(r'\s+([),.;:])', r'\1', re.sub(r'\(\s+', '(', out))
            paras.append(re.sub(r'  +', ' ', out).strip())
        p0 = head + '\n\n' + paras[0]
        tt0 = tokens_of(p0, ch=ch_num, kind='ann')
        tt0[0]['block'] = True
        S += tt0
        for p in paras[1:]:
            tt_p = tokens_of(p, ch=ch_num, kind='ann')
            tt_p[0]['block'] = True
            S += tt_p
    elif book_name == '1-peter':
        b2 = json.loads((data_dir / '2-peter.json').read_text())
        ch1 = b2['chapters'][0]
        summary = ch1.get('summary', '')
        head = '{{c|{{xx-larger|THE SECOND}}}}\n{{c|{{x-larger|EPISTLE OF PETER}}}}\n{{c|{{larger|THE APOSTLE.}}}}\n\n{{c|{{larger|{{sc|Chap. I.}}}}}}'
        if summary:
            head += "\n\n{{c|''" + finish(summary, run=run) + "''}}"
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
        head = '{{c|{{xx-larger|THE SECOND EPISTLE OF}}}}\n{{c|{{x-larger|IOHN THE APOSTLE.}}}}'
        if summary:
            head += "\n\n{{c|''" + finish(summary, run=run) + "''}}"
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
        head = '{{c|{{xx-larger|THE THIRD EPISTLE}}}}\n{{c|{{x-larger|OF IOHN THE APOSTLE.}}}}'
        if summary:
            head += "\n\n{{c|''" + finish(summary, run=run) + "''}}"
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
    return S


def render_verse(v, ch, run=None):
    book_name = run.book if run is not None else BOOK
    raw = v['text']
    for start in sorted({l[0] for l in v.get('lemmas', [])}, reverse=True):
        if 0 < start < len(raw) and raw[start - 1].isalpha() and raw[start].isalpha() and not os.environ.get('WS_OLD_LEMMAS'):
            raise ValueError(f'ch {ch} v {v.get("verse")}: lemma at {start} starts inside a word: {raw[max(0, start - 10):start + 10]!r}')
        raw = raw[:start] + '‖ ' + raw[start:]
    refs = [r for r in v.get('cross_refs', []) if r.get('source') != 'sancta']
    notes = {n['label']: n for n in v.get('notes', [])}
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
        # Use Unicode letter/combining boundaries so macron words (cōmaunded, hād, foūd) are never split.
        parts[k] = re.sub(r'(?<![^\W\d_\u0300-\u036f' + SUP0 + r'])([b-d])(?![^\W\d_\u0300-\u036f.' + SUP1 + r'])',
                          lambda m: SUP0 + m.group(1) + SUP1, parts[k])
    raw = ''.join(parts)

    def cr(m):
        i = int(m.group(1)) - 1
        # A blank citation is a bare * in the print with no margin note (Mark 12:38, 13:34): the star alone.
        return f'⟦cr:{m.group(1)}⟧' + ('{{MINNER|' + f"''{refs[i]['text']}''" + '}}' if i < len(refs) and refs[i]['text'].strip() else '') + '* '

    def na(m):
        lbl = m.group(1)
        n = notes.get(lbl)
        if not n:
            return ''
        tag = f'⟦na:{lbl}⟧'
        # A variant reading (the note anchored to an <alt> span) is set in the inner
        # margin with no mark: the print's ` ' around the words are the mark
        # (checked on the scans: 14:3, 19:4, 23:25).
        if lbl in variants:
            return tag + '{{MINNER|' + n['text'] + '}}'
        side = 'MINNER' if n.get('kind') == 'word' or (book_name, ch, v['verse'], lbl) in INNER_NOTES else 'MOUTER'
        if n.get('kind') in ('lectionary', 'head') or n.get('unmarked') or n.get('table_only'):
            return tag + '{{' + side + '|' + n['text'] + '}}'
        if lbl in lettered:
            return tag + '{{' + side + '|' + n['text'] + '}} '
        nt = n['text'] if n['text'].lstrip().startswith('∷') else '∷ ' + n['text']
        return tag + '{{' + side + '|' + nt + '}}∷ '

    # Citations at the very end of the verse are printed in the margin with no * in the text
    # (Matt 15:4 has two).
    def crend(m):
        return ' ' + ''.join(cr(c).replace('* ', '').replace('⟦cr:', '⟦crend:')
                             for c in re.finditer(r'<cr>\[(\d+)\]</cr>', m.group(0)))
    raw = re.sub(r'(?:\s*<cr>\[\d+\]</cr>)+\s*$', crend, raw)
    raw = re.sub(r'<cr>\[(\d+)\]</cr>\s*', cr, raw)
    raw = re.sub(r'<na>\[(\d+)\]</na>\s*', na, raw)
    lead = f'{{{{verse|chapter={ch}|verse={v["verse"]}}}}} '
    return lead + raw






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
            return f'⟦mn:{k}⟧' + '{{MINNER|' + n['text'] + '}}' + ('* ' if n.get('star') else '')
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
    return f"{before}''{a['verse']}. {a['title']}''{close} {text}"


MARKDIFF = []
MACRON = []


def align(pages, S, run=None):
    """Returns the stream index where each page starts, plus paragraph starts."""
    if run is not None:
        markdiff, macron = run.markdiff, run.macron
    else:
        MARKDIFF.clear()
        MACRON.clear()
        markdiff, macron = MARKDIFF, MACRON
    idx = [i for i, t in enumerate(S) if t['norm']]
    words = [S[i]['norm'] for i in idx]
    starts, paras, quality = [], set(), []
    cur = 0
    prev_tail = None
    prev_catch = ''
    for p in pages:
        W, Windent, Wmark, Wraw, Wline, Wbox = [], [], [], [], [], []
        for li, line in enumerate(p['body']):
            first, pending = True, ''
            for w, box in zip(line['words'], line['boxes']):
                n = norm(w)
                lead = re.match(r'^[^A-Za-zſ]*', w).group(0)
                if len(n) < 2:
                    pending += w
                    continue
                # A mark glued to the end of the previous word ("And*") belongs to this one.
                if W and re.search(r'[*"“”]$', Wraw[-1]) and not pending:
                    pending = re.search(r'[*"“”]+$', Wraw[-1]).group(0)
                marks = pending + lead
                flag = ('*' if '*' in marks else '') + ('‖' if re.search(r'["“”\'‘’]', marks) else '')
                W.append(n); Windent.append(line.get('indent') and first); Wmark.append(flag); Wraw.append(w)
                Wbox.append((p['src'], box))
                Wline.append(li)
                first, pending = False, ''
        hi = min(len(words), cur + len(W) * 2 + 150)
        lo = max(0, cur - 40)
        sm = difflib.SequenceMatcher(None, W, words[lo:hi], autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size >= 3]
        # A short match far ahead of the last one is a stray phrase (often from a
        # page's chapter summary, which is not in the stream); it would drag the
        # cursor and every later page with it.
        kept = []
        for b in blocks:
            if kept and b.size < 5:
                k = kept[-1]
                if b.b - (k.b + k.size) > 3 * (b.a - (k.a + k.size)) + 60:
                    continue
            kept.append(b)
        blocks = kept
        if not blocks:
            starts.append(cur); quality.append(0.0); continue
        b0 = blocks[0]
        # Walk back from the first solid match over OCR words that still
        # resemble the stream (garbled but real), to find the page's first word.
        a, bb = b0.a, lo + b0.b
        while a > 0 and bb > (starts[-1] if starts else 0) and \
                difflib.SequenceMatcher(None, W[a - 1], words[bb - 1]).ratio() >= 0.6:
            a -= 1; bb -= 1
        # The previous page ends where its last solid match ends plus the OCR
        # words left after it; together with the walk-back that brackets the
        # start. Pick the position whose text best matches this page's first
        # OCR line (often badly read, but rarely unrecognisable as a whole).
        if starts and prev_tail is not None:
            # Compare letters only: the OCR glues words ("tAndvvhen") and drops
            # short ones, so word-by-word comparison misjudges the first line.
            first_raw = next((l['words'] for l in p['body'] if l['words']), [])
            fl = norm(''.join(first_raw))[:60]
            fl = re.sub(r'^[t]+(?=[a-z])', '', fl) if fl[:1] == 't' and not fl.startswith('th') else fl
            lo_c, hi_c = min(prev_tail, bb) - 6, max(prev_tail, bb) + 3
            best, best_r = bb, -1
            for pos in range(max(starts[-1] + 1, lo_c), min(len(words), hi_c + 1)):
                cand = ''.join(words[pos:pos + 25])[:len(fl)]
                r = difflib.SequenceMatcher(None, fl, cand, autojunk=False).ratio()
                # The previous page's catchword is this page's first word.
                if prev_catch and len(prev_catch) >= 2:
                    wd = words[pos]
                    if difflib.SequenceMatcher(None, prev_catch, wd).ratio() >= 0.75 or \
                            (len(prev_catch) >= 3 and (wd.endswith(prev_catch) or wd.startswith(prev_catch))):
                        r += 0.15
                if r > best_r + 0.02 or (abs(r - best_r) <= 0.02 and abs(pos - bb) < abs(best - bb)):
                    best, best_r = pos, r
            if best_r >= 0.5:
                bb = best
        starts.append(bb)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'replace' and i2 - i1 == j2 - j1:
                for k in range(i2 - i1):
                    o, u = Wraw[i1 + k], words[lo + j1 + k]
                    on = norm(o.replace('6', 'o'))
                    for q in range(1, len(u)):
                        if u[q] in 'nm' and u[q - 1] in 'aeiov' and u[:q] + u[q + 1:] == on:
                            macron.append((len(starts) - 1, o, S[idx[lo + j1 + k]]['text'][-30:]))
        matched = sum(b.size for b in blocks)
        quality.append(matched / max(1, len(W)))
        seen_lines = set()
        if os.environ.get('WS_DEBUG') == p['src']:
            for b in blocks:
                print('block', b.a, b.size, 'lines', sorted({Wline[b.a + k] for k in range(b.size)}), W[b.a:b.a + b.size][:6])
        for b in blocks:
            for k in range(b.size):
                ti = idx[lo + b.b + k]
                # The first word matched on an indented line opens the paragraph,
                # even when the OCR garbled the line's first word (often the †).
                ai = b.a + k
                li = Wline[ai]
                if li not in seen_lines:
                    seen_lines.add(li)
                    if p['body'][li].get('indent'):
                        # estimate the line's first word: back off over the OCR
                        # words before this match on the same line
                        lead = sum(1 for x in range(ai) if Wline[x] == li)
                        est = idx[max(0, lo + b.b + k - lead)]
                        sp = snap_para(S, est, ti)
                        if os.environ.get('WS_DEBUG'):
                            print('indent', p['src'], ' '.join(p['body'][li]['words'])[:40], '| est', S[est].get('ch'), S[est].get('verse'), S[est].get('w'), '| ti', S[ti].get('verse'), S[ti].get('w'), '->', sp if sp < 0 else (S[sp].get('verse'), S[sp].get('w')))
                        if sp >= 0:
                            paras.add(sp)
                t = S[ti]
                pre = re.sub(r'\{\{[^{}]*(\{\{[^{}]*\}\}[^{}]*)*\}\}', '', SENT.sub('', t['text']))
                pre = re.match(r'^[^A-Za-zſ]*', pre).group(0)
                ours = ('*' if ('*' in pre or '∷' in pre) else '') + ('‖' if '‖' in pre else '')
                t['ocr'] = Wmark[b.a + k]
                t['box'] = Wbox[b.a + k]
                if ours != Wmark[b.a + k]:
                    markdiff.append(dict(page=len(starts) - 1, box=Wbox[b.a + k], ch=t.get('ch'), verse=t.get('verse'), w=t.get('w'),
                                         ann=t.get('ann'), tags=re.findall(r'⟦([^⟧]*)⟧', t['text']),
                                         token=SENT.sub('', t['text'])[-40:], ocr=Wmark[b.a + k], ours=ours))
        # An indented line with no solid match (glued or garbled OCR words):
        # place it from the next matched block and accept only a nearby verse start.
        for li, line in enumerate(p['body']):
            if not line.get('indent') or li in seen_lines:
                continue
            first = next((x for x in range(len(W)) if Wline[x] == li), None)
            nxt = next((b for b in blocks if b.a > first), None) if first is not None else None
            if nxt is None:
                continue
            est_w = lo + nxt.b - (nxt.a - first)
            if not (0 <= est_w < len(idx)):
                continue
            est = idx[est_w]
            # Glued OCR words make the line look shorter than it is, so the
            # estimate runs late: look back further than forward.
            for d in (0, -1, -2, 1, -3, -4, 2, -5, -6, -7, -8):
                j = est + d
                if 0 <= j < len(S) and S[j]['kind'] == 'verse' and S[j].get('w') == 0:
                    paras.add(j)
                    seen_lines.add(li)
                    break
        if os.environ.get('WS_DEBUG'):
            for li, line in enumerate(p['body']):
                if line.get('indent') and li not in seen_lines:
                    ws_ = [W[x] for x in range(len(W)) if Wline[x] == li]
                    print('UNMATCHED indent', p['src'], li, ws_[:10])
        last = blocks[-1]
        cur = lo + last.b + last.size
        prev_tail = cur + (len(W) - (last.a + last.size))
        prev_catch = norm(p.get('catch') or '')
    # map word positions back to stream token indices
    starts = [idx[s] if s < len(idx) else len(S) for s in starts]
    if starts:
        starts[0] = 0  # the first page opens the book
    return starts, paras, quality


def snap_para(S, est, ti):
    """A print paragraph opens at a † (verse start) or, rarely, at a sentence
    start inside a verse. Look around the estimated line start for the nearest
    verse start (within three words), else a sentence start (within one word of
    the first matched word); otherwise drop it."""
    def plain(t):
        return SENT.sub('', re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', '', t['text'])).strip()
    for d in (0, 1, -1, 2, -2, 3, -3):
        j = est + d
        if 0 <= j < len(S) and S[j]['kind'] == 'verse' and S[j].get('w') == 0 and abs(j - ti) <= 10:
            return j
    for j in (est, ti):
        if S[j]['kind'] != 'verse':
            return j
        if j and re.search(r'[.:?!⊣]["’]*$', plain(S[j - 1])):
            return j
    return -1


def move_bars(S, run=None):
    """The print's ‖ is not always at the catchword: follow the OCR when it sees
    the ‖ within two words of ours, in the same verse."""
    book_name = run.book if run is not None else BOOK
    for i, t in enumerate(S):
        if t['kind'] != 'verse' or '‖' not in t['text'] or 'ocr' not in t or '‖' in t['ocr']:
            continue
        for d in (1, -1, 2, -2):
            j = i + d
            if 0 <= j < len(S) and S[j].get('verse') == t.get('verse') and S[j]['kind'] == 'verse' \
                    and '‖' in S[j].get('ocr', '') and '‖' not in S[j]['text']:
                t['text'] = t['text'].replace('‖ ', '', 1)
                m = re.match(r'^((?:⟦[^⟧]*⟧|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[*∷†] ?)*)', S[j]['text'])
                S[j]['text'] = S[j]['text'][:m.end()] + '‖ ' + S[j]['text'][m.end():]
                S[j]['ocr_bar_moved'] = True
                break
    # ‖ positions checked on the scan that neither the lemmas nor the OCR give
    for i, t in enumerate(S):
        if t['kind'] != 'verse':
            continue
        for frm, to in BARS.get((book_name, t['ch'], t['verse']), []):
            if t['w'] == frm:
                assert '‖ ' in t['text'], (t['ch'], t['verse'], t['text'])
                t['text'] = t['text'].replace('‖ ', '', 1)
            if t['w'] == to:
                m = re.match(r'^((?:⟦[^⟧]*⟧|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[*∷†] ?)*)', t['text'])
                t['text'] = t['text'][:m.end()] + '‖ ' + t['text'][m.end():]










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
    p1_prefix = '1=' if '=' in re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', '', part1) else ''
    new_tpl = f'{{{{outside {side_code}|{p1_prefix}{part1}}}}}'
    return page_body[:m.start()] + new_tpl + page_body[m.end():], part2






def apply_page_starts(S, starts, run=None):
    book_name = run.book if run is not None else BOOK
    first = run.first if run is not None else FIRST
    for n in range(1, len(starts)):
        want = PAGE_STARTS.get((book_name, first + n))
        if not want:
            continue
        lo, hi = max(0, starts[n] - 150), min(len(S), starts[n] + 150)
        if want.startswith('@'):  # the page opens with a heading block: '@annhead' or '@chap'
            heads = [i for i in range(lo, hi) if S[i]['kind'] == want[1:] and S[i - 1]['kind'] != want[1:]]
            if heads:
                starts[n] = min(heads, key=lambda i: abs(i - starts[n]))
                continue
            print(f'warning: page start override for {first + n} not found near the estimate')
            continue
        want = want.split()
        cands = [i for i in range(lo, hi) if S[i]['norm'] == want[0]]
        for i in sorted(cands, key=lambda i: abs(i - starts[n])):
            got, j = [], i
            while len(got) < len(want) and j < len(S):
                if S[j]['norm']:
                    got.append(S[j]['norm'])
                j += 1
            if got == want:
                starts[n] = i
                break
        else:
            print(f'warning: page start override for {first + n} not found near the estimate')





def export_paragraphs(S, paras, run=None):
    """The print's paragraphs: chapter -> [[verse, word], ...], word 0 = verse start."""
    book_name = run.book if run is not None else BOOK
    out_dir = run.out if run is not None else OUT
    out = {}
    for i, t in enumerate(S):
        if t['kind'] != 'verse':
            continue
        manual = [t.get('verse'), t.get('w')] in MANUAL_PARAS.get((book_name, t['ch']), [])
        if manual:
            paras.add(i)
        if [t.get('verse'), t.get('w')] in NO_PARAS.get((book_name, t['ch']), []):
            paras.discard(i)
        if (t.get('verse') == 1 and t.get('w') == 0) or manual or (i in paras and not t.get('nopara')):
            out.setdefault(str(t['ch']), []).append([t['verse'], t['w']])
    (out_dir / 'paragraphs.json').write_text(json.dumps(out))


def write_argument(book, wiki, run=None):
    """The Argument page before chapter 1 (mark 114), from the book's first intro. The print
    sets it in italic, with quotations in roman: the data's <i> spans are the roman ones.
    Its margin notes stand in the outer margin; a note starting with '*' prints a '*' in the text."""
    cfg = run.cfg if run is not None else CFG
    roman = cfg.argument_roman
    body = ''
    for ii in cfg.argument_intros:
        body += ('\n\n' if body else '') + argument_body(book['intros'][ii], ii, roman, run=run)
    write_argument_pages(body, wiki, run=run)


def argument_body(intro, ii, roman, run=None):
    book_name = run.book if run is not None else BOOK
    notes = iter(n['text'] for n in intro.get('notes', []))  # in the order their markers appear in the text

    def mark(m):
        t = next(notes)
        s = '\x02' if t in INNER_ARGUMENT_NOTES else '\x01'  # outer / inner: the page's parity decides
        return margin(s, finish(t, run=run)) + ('* ' if t.startswith('*') and not re.match(r'\*\s*\d', t) else '')

    paras = []
    # the four parts each start a printed line: paragraphs here (the linter allows no <br/>)
    for k, ptext in enumerate(re.split(r'\n\n|<br/?>', intro['text'])):
        ptext = re.sub(r'\s*<mn>([^<]*)</mn>\s*', lambda m: ' ⟦mn' + m.group(1) + '⟧', ptext.strip())
        out = ''
        for j, seg in enumerate(re.split(r'</?i>', ptext)):  # odd segments were <i>: roman in the print
            # margin marks at a run's edge stay outside the italic
            lead, core, trail = re.match(r'^((?:\s|⟦[^⟧]*⟧)*)(.*?)((?:\s|⟦[^⟧]*⟧)*)$', seg, re.S).groups()
            if core:
                core = core if (j % 2) != roman else f"''{core}''"
            out += lead + core + trail
        # a margin note inside an italic run: close the run around it
        parts = re.split(r'(⟦mn[^⟧]*⟧ ?)', out)
        for q in range(1, len(parts), 2):
            m = re.match(r'⟦mn([^⟧]*)⟧', parts[q])
            ital = len(re.findall(r"(?<!')''(?!')", ''.join(parts[:q]))) % 2
            parts[q] = ("''" if ital else '') + mark(m) + ("''" if ital else '')
        out = re.sub(r"(?<!')''''(?!')", '', ''.join(parts))
        out = re.sub(r"^''(\{\{dropinitial\|[^{}]*\}\})", r"\1''", finish(out, dropcap=(k == 0), run=run))
        out = re.sub(r'\s+([),.;:])', r'\1', re.sub(r'\(\s+', '(', out))
        paras.append(re.sub(r'  +', ' ', out).strip())
    lines = ARGUMENT_TITLES.get((book_name, ii))
    if not lines:
        t1, t2 = re.match(r'(.* OF) (.*)', intro['title']).groups()
        lines = [('x-larger', t1), ('larger', t2)]
    head = '\n'.join(f'{{{{c|{{{{{size}|{line}}}}}}}}}' for size, line in lines)
    return re.sub(r'<sup>([^<]*)</sup>', r'{{sup|\1}}', head + '\n\n' + '\n\n'.join(paras))


def write_argument_pages(body, wiki, run=None):
    book_name = run.book if run is not None else BOOK
    out_dir = run.out if run is not None else OUT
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
        i = pages[-1].index(snippet)
        left_page = pages[-1][:i].rstrip(' ')
        right_page = pages[-1][i:]
        if left_page.count("''") % 2 != 0:
            left_page += "''"
            right_page = "''" + right_page
        pages[-1:] = [left_page, right_page]
    for k, arg_text in enumerate(pages):
        pg = wiki + k
        outer = 'left' if pg % 2 == 0 else 'right'
        inner = 'right' if outer == 'left' else 'left'
        side = sidenotes_page(pg, run=run)
        if side:  # \x01 outer, \x02 inner: the sentinels sidenotes_body() resolves
            arg_text = sidenotes_body(arg_text.replace(margin('\x01', '')[:-2], '{{MOUTER|').replace(margin('\x02', '')[:-2], '{{MINNER|'), inner, outer)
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
        head = f'{{{{rh|{pg - 28}||}}}}' if left else f'{{{{rh|||{pg - 28}}}}}'
        arg_text = re.sub(r'(?m)^(Who[sſ]e excellencie [^\n]*)$', r'{{c|{{larger|\1}}}}', arg_text)  # John: the print's centred heading
        arg_body = text.unitalic_digits(to_ls(sc_wiki(arg_text)))
        (out_dir / f'{pg}.wiki').write_text(unicodedata.normalize('NFC', '<noinclude><pagequality level="1" user="" />' + head_open + to_ls(rh_small_caps(head)) +
                                            '</noinclude>' + arg_body +
                                            '<noinclude>' + text.unitalic_digits(to_ls(foot)) + '</noinclude>\n'))


def main(argv):
    orn_flag = '--ornaments' in argv
    argv = [a for a in argv if a != '--ornaments']
    repo, book_name, first, out_dir = Path(argv[0]), argv[1], int(argv[2]), Path(argv[3])
    data_dir = repo / 'static/data/odr-original'
    cfg_raw = load_books(repo).get(book_name, {})
    cfg = config.from_dict(book_name, cfg_raw or {'first': first, 'last': 0})  # a book not in books.json: defaults
    maxp = int(argv[4]) if len(argv) > 4 else None  # None: stop at books.json "last"
    orn = repo / ORN_JSON
    ornaments = json.loads(orn.read_text()) if orn.exists() and (orn_flag or cfg_raw.get('ornaments')) else {}
    run = BookRun(repo=repo, book=book_name, first=first, out=out_dir, maxp=maxp or 10 ** 6,
                  cfg=cfg, data=data_dir, ornaments=ornaments)
    book = json.loads((run.data / f'{run.book}.json').read_text())
    if run.cfg.argument_page == run.first:
        run.out.mkdir(parents=True, exist_ok=True)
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
    max_p = min(run.maxp, run.cfg.scripture_pages or 10 ** 6)
    pages = book_pages(run.book, os.environ.get('WS_OCR') or run.cfg.ocr)[:max_p]
    run.out.mkdir(parents=True, exist_ok=True)
    starts, paras, quality = align(pages, S, run=run)
    apply_page_starts(S, starts, run=run)
    (run.out / 'tokens.json').write_text(json.dumps(
        [dict(ch=t.get('ch'), verse=t.get('verse'), w=t.get('w'), ann=t.get('ann'), kind=t['kind'], text=SENT.sub('', t['text']),
              tags=re.findall(r'⟦([^⟧]*)⟧', t['text']), ocr=t.get('ocr'), box=t.get('box'))
         for t in S if t['kind'] in ('verse', 'ann')], ensure_ascii=False))
    move_bars(S, run=run)
    export_paragraphs(S, paras, run=run)
    run.out.mkdir(parents=True, exist_ok=True)
    report = []
    qa_warnings = []
    verso_t, recto_t = run.cfg.running
    ital_carry = False
    carried_note = ''
    for n, p in enumerate(pages):
        wiki = run.first + n
        a, b = starts[n], (starts[n + 1] if n + 1 < len(starts) else len(S))
        printed = wiki - 28
        side_inner, side_outer = ('left', 'right') if wiki % 2 else ('right', 'left')
        chs = [t['ch'] for t in S[a:b] if t['kind'] == 'verse'] or [S[a]['ch'] if a < len(S) else 0]
        cha = f'CHA. {ROMAN[max(chs)]}.'
        hw = run.cfg.holy_week
        num = printed
        if hw and hw[0] <= wiki <= hw[1] and wiki not in hw[2]:
            num = f'{printed} HOLY weeke.' if wiki % 2 else f'HOLY weeke. {printed}'
        header = (f'{{{{rh|{cha}|{recto_t}|{num}}}}}' if wiki % 2 else f'{{{{rh|{num}|{verso_t}|{cha}}}}}')
        if run.book == 'philemon':
            if wiki == 628:
                header = f'{{{{rh|{printed}|{verso_t}|}}}}'
            elif wiki == 629:
                header = f'{{{{rh||{recto_t}|{printed}}}}}'
            else:
                header = f'{{{{rh|{printed}||}}}}'
        elif run.book == '1-peter' and wiki == 694:
            header = f'{{{{rh|{printed}|{{{{sc|the second epistle.}}}}|{cha}}}}}'
        elif run.book == '1-john' and wiki == 716:
            header = f'{{{{rh|{printed}|{{{{sc|the second epistle}}}}|}}}}'
        elif run.book == '2-john':
            if wiki == 717:
                header = f'{{{{rh||{recto_t}|{printed}}}}}'
            elif wiki == 718:
                header = f'{{{{rh|{printed}|THE THIRD EPISTLE|}}}}'
        elif run.book == '3-john' and wiki == 719:
            header = f'{{{{rh||{recto_t}|{printed}}}}}'
        elif run.book == 'jude':
            if wiki == 721:
                header = f'{{{{rh|||{printed}}}}}'
            elif wiki == 722:
                header = f'{{{{rh|{printed}|{verso_t}|}}}}'
            elif wiki == 723:
                header = f'{{{{rh||{recto_t}|{printed}}}}}'
        elif run.book == 'apocalypse':
            if wiki == 726:
                header = f'{{{{rh|{printed}||}}}}'
        elif n == 0 and run.book not in ('2-peter', '2-john', '3-john', 'jude', 'apocalypse'):
            fc = (cha if run.book == 'mark' else cha.replace('CHA.', 'CHAP.')) if run.cfg.first_head_cha else ''
            header = f'{{{{rh|{fc}||{printed}}}}}' if wiki % 2 else f'{{{{rh|{printed}||{fc}}}}}'
        body = ''
        for i in range(a, b):
            t = S[i]
            sep = '' if i == a else ('\n\n' if opens_para(S, i, paras) else ' ')
            if t.get('block') and t['kind'] in ('title', 'annhead') and i > a and S[i - 1]['kind'] == t['kind']:
                sep = '\n'
            body += sep + t['text']
        body = tidy_space(SENT.sub('', body))
        sp = SPLIT_WORDS.get((run.book, wiki))
        if sp:
            clean_title = sp[2].replace('ſ', 's')
            body += ' {{hws|' + to_ls(sp[0].rstrip('-')) + '|' + to_ls(sp[2]) + '|title=' + clean_title + '}}'
        sp = SPLIT_WORDS.get((run.book, wiki - 1))
        if sp:
            m = re.match(r'^((?:\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[*∷†‖] ?)*)' + re.escape(sp[2]), body)
            assert m, (wiki, body[:80])
            clean_title = sp[2].replace('ſ', 's')
            body = body[:m.end() - len(sp[2])] + '{{hwe|' + to_ls(sp[1]) + '|' + to_ls(sp[2]) + '|title=' + clean_title + '}}' + body[m.end():]
        # italics are balanced per page (an unclosed '' breaks the page view): close at the page end, reopen on the next
        if ital_carry:
            body = "''" + body
        if len(re.findall(r"(?<!')''(?!')", body)) % 2:
            body += "''"
            ital_carry = True
        else:
            ital_carry = False
        body = end_body(body, (b < len(S) and (opens_para(S, b, paras) or S[b]['text'].startswith('<col-left>'))) or (run.book == 'titus' and wiki == 627))
        sidenotes = sidenotes_page(wiki, run=run)
        if sidenotes:
            body = sidenotes_body(body, side_inner, side_outer)
        body = body.replace('{{MINNER|', '{{MarginNote|margin=' + side_inner + '|margin-width=65|text=')
        body = body.replace('{{MOUTER|', '{{MarginNote|margin=' + side_outer + '|margin-width=65|text=')
        def _catch(k):
            return re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}|[‖∷*†' + SUP0 + SUP1 + ']', '', DROPI.sub(r'\1', SENT.sub('', S[k]['text']))).strip()
        bc = b
        while bc + 1 < len(S) and re.fullmatch(r'[a-d]', _catch(bc)):
            bc += 1  # a margin letter before the first word is not the printer's catchword
        catch = _catch(bc) if b < len(S) else CATCHWORDS.get((run.book, wiki), '')
        if b < len(S) and S[b]['kind'] in ('annhead', 'chap', 'title'):
            # the next page opens with a heading: take the print's catchword ("Annot-", "Chap.") from the OCR
            tail = [l for l in p['text'].splitlines() if l.strip()]
            catch = CATCHWORDS.get((run.book, wiki)) or (tail[-1].split()[-1] if tail else '')
        catch = CATCHWORDS.get((run.book, wiki), catch)
        foot = footer(catch, ital_carry=ital_carry)
        if sidenotes:
            header = '{{sidenotes begin}}' + header
            foot = (foot + '\n' if foot else '') + '{{sidenotes end}}'
        page_body = render_two_cols(text.unitalic_digits(to_ls(sc_wiki(body).replace('‖', '{{sup|‖}}').replace(SUP0, '{{sup|').replace(SUP1, '}}'))))
        if carried_note:
            side_code = 'R' if side_outer == 'right' else 'L'
            cn_prefix = '1=' if '=' in re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', '', carried_note) else ''
            page_body = f'{{{{outside {side_code}|{cn_prefix}{carried_note}}}}}' + page_body
            carried_note = ''
        sn = SPLIT_NOTES.get((run.book, wiki))
        if sn:
            page_body, carried_note = split_margin_note(page_body, sn)
        page_foot = text.unitalic_digits(to_ls(sc_wiki(foot)))
        (run.out / f'{wiki}.wiki').write_text(unicodedata.normalize('NFC', '<noinclude><pagequality level="1" user="" />' + to_ls(rh_small_caps(header)) +
                                              # the print's ‖, ∷ and margin letters (a–d) are raised marks in the body text
                                              '</noinclude>' + page_body + '<noinclude>' + page_foot + '</noinclude>\n'))
        report.append(f'{wiki} {p["src"]} ch{p["chapters"]} tokens {a}-{b} match {quality[n]:.0%}')
        # Structural QA checks for new books: flag shifted page breaks, missing Arguments, orphans, & split-note candidates
        ocr_w = len(re.findall(r'[A-Za-zſ]{2,}', p.get('text', '')))
        wiki_plain = re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', ' ', page_body)
        wiki_w = len(re.findall(r'[A-Za-zſ]{2,}', wiki_plain))
        if ocr_w >= 40:
            ratio = wiki_w / ocr_w
            if ratio < 0.78 or ratio > 1.28:
                qa_warnings.append(f'  p.{wiki}: word-count ratio {ratio:.2f} (wiki={wiki_w}, ocr={ocr_w}) — check PAGE_STARTS or missing Argument')
        end_clean = re.sub(r'\n?\{\{nop\}\}\s*$', '', page_body.rstrip())
        paras_q = [pp.strip() for pp in end_clean.split('\n\n') if pp.strip()]
        if len(paras_q) >= 2:
            lp = paras_q[-1]
            if (re.fullmatch(r'(?:\{\{c\|\{\{(?:larger|x-larger|xx-larger|sc)\|[^\n]+\}\}\}\}\s*)+', lp)
                    and not re.search(r'\b(?:LAVS DEO|FINIS|AMEN)\b', lp, re.I)):
                qa_warnings.append(f'  p.{wiki}: trailing heading at page foot — check PAGE_STARTS')
            elif '{{dropinitial|' in lp:
                after_di = re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', ' ', lp.split('{{dropinitial|', 1)[1])
                if len(re.findall(r'[A-Za-z]+', after_di)) < 10:
                    qa_warnings.append(f'  p.{wiki}: short drop-initial tail at page foot — check PAGE_STARTS')
        if not sn and page_body:
            for nm in re.finditer(r'\{\{outside (?:R?L|R)\|((?:[^{}]|\{\{[^{}]*\}\})*)\}\}', page_body):
                if nm.start() >= len(page_body) * 0.82 and len(nm.group(1)) >= 140:
                    qa_warnings.append(f'  p.{wiki}: long foot margin note ({len(nm.group(1))} chars) — check SPLIT_NOTES')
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
    (run.out / 'report.txt').write_text('\n'.join(report) + '\n')
    print('\n'.join(report[:40]))
    if qa_warnings:
        print('\nQA warnings (check before proofing):')
        print('\n'.join(qa_warnings))

