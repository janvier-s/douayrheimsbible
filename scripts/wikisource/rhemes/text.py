"""Folding, tokenising and wiki-text helpers shared by the tools (spec §4.3).

The folding functions differ on purpose: each comparison needs its own key, so they stay separate.
"""
import hashlib
import re
import unicodedata

# sentinels the generator puts in its token stream
SENT = re.compile(r'⟦[^⟧]*⟧')
# {{dropinitial|T|image=...|imgsize=...|fl={{verse|...}}}}: fl puts the verse number inside
# the floated cap; image is the print's woodcut (on Commons), T its alt text
DROPI = re.compile(r'\{\{dropinitial\|([^{}|]*)(?:\|(?:image|imgsize)=[^{}|]*)*(?:\|fl=\{\{[^{}]*\}\})?\}\}')

_FILE = re.compile(r'\[\[(?:File|Image):[^\]]*\]\]', re.I)
_ATTR = re.compile(r"""\b[\w-]+=(?:"[^"]*"|'[^']*')""")
_TAG = re.compile(r'<[^>]*>')
_KEY = re.compile(r'\|\s*[A-Za-z][\w-]*\s*=')
_BARE_TEMPLATE = re.compile(r'\{\{[^|{}]*\}\}')
_TEMPLATE_NAME = re.compile(r'\{\{[^|{}]*\|')


def nfc(s):
    return unicodedata.normalize('NFC', s)


def ls_to_wiki(s):
    """Literal ſ (data, XML) to the page's {{ls}}."""
    return s.replace('ſ', '{{ls}}')


def wiki_to_ls(s):
    """The page's {{ls}} back to a literal ſ."""
    return s.replace('{{ls}}', 'ſ')


def fold_word(w):
    """Comparison key: no marks or punctuation, lower case, ſ→s, vv→w, v→u, j→i."""
    w = ''.join(ch for ch in unicodedata.normalize('NFD', w) if not unicodedata.combining(ch))
    w = w.lower().replace('ſ', 's').replace('vv', 'w').replace('v', 'u').replace('j', 'i')
    return re.sub(r'[^a-zæœ]', '', w)


def core(w):
    """The word without surrounding punctuation."""
    return re.sub(r'^[^\wſ]+|[^\wſ]+$', '', w or '')


def fold_chars(s):
    return s.replace('ſ', 's').replace('æ', 'ae').replace('œ', 'oe').replace('vv', 'w')


def fold_key(w):
    return re.sub(r'[^a-z0-9]', '', fold_chars(w))


def wiki_word_key(w):
    w = SENT.sub('', w)
    w = DROPI.sub(r'\1', w)  # the drop cap is still a letter of the word
    w = re.sub(r'\{\{sc\|([^{}]*)\}\}', r'\1', w)  # so are small caps
    w = re.sub(r'\{\{[^{}]*\}\}', '', w)
    w = w.lower().replace('ſ', 's').replace('f', 's').replace('vv', 'w').replace('u', 'v').replace('j', 'i')
    w = w.translate(str.maketrans('āēīōūñ', 'aeiovn'))
    return re.sub(r'[^a-zæœ]', '', w)


def wiki_to_plain(text: str) -> str:
    """The print text of wikitext: template names, parameter keys, tags, attributes and files removed."""
    t = re.sub(r'\|notext=[^{}|]*', '', wiki_to_ls(nfc(text))).replace('|align=float}}', '}}')
    t = re.sub(r'\{\{Chapter\|\d+\|', '{{Chapter|', t)  # the anchor's number is not print text
    t = _FILE.sub(' ', t)
    t = _ATTR.sub(' ', t)
    t = _TAG.sub(' ', t)
    t = _KEY.sub('|', t)
    while _BARE_TEMPLATE.search(t):
        t = _BARE_TEMPLATE.sub(' ', t)
    t = _TEMPLATE_NAME.sub(' ', t)
    return t.replace('}}', ' ').replace('|', ' ')


# A margin note that runs over a page break (SPLIT_NOTES, CARRIED_NOTES) is joined for transclusion:
# the first half carries the rest in <includeonly>, and the next page's carried half is wrapped in
# <noinclude>. Each Page: shows what the print shows; the transcluded chapter shows one note.
_OUTSIDE_RE = r'\{\{(?:outside (?:R?L|R)|MOUTER)\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\}'
_CARRIED = re.compile(r'<noinclude>(' + _OUTSIDE_RE + r')</noinclude>')
_INCLUDEONLY = re.compile(r'<includeonly>.*?</includeonly>', re.S)


def page_view(t: str) -> str:
    """A Page: wikitext as the Page namespace shows it: <includeonly> text dropped, a carried
    margin note's <noinclude> wrapper removed (the note itself kept)."""
    return _CARRIED.sub(r'\1', _INCLUDEONLY.sub('', t))


def note_param(content: str) -> str:
    """'1=' when a note's text has a top-level '=' (it would otherwise be read as a named parameter)."""
    return '1=' if '=' in re.sub(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}', '', content) else ''


def join_tail(part1: str, part2: str) -> str:
    """The first half of a run-over note with the rest in <includeonly> (no space after {{hws}})."""
    return part1 + ('' if part2.startswith('{{hwe|') else ' ') + '<includeonly>' + part2 + '</includeonly>'


def pagequality_bare(t):
    return re.sub(r'<pagequality level="\d" user="[^"]*"\s*/>', '<pagequality />', t).rstrip('\n')


def page_sha1(t):
    """SHA-1 of a page's wikitext with per-save <pagequality> metadata and trailing newlines normalised away."""
    return hashlib.sha1(pagequality_bare(t).encode('utf-8')).hexdigest()


def pagequality_blank_user(t):
    """Live text with MediaWiki's per-save user="…" and trailing newline normalised away."""
    return re.sub(r'(<pagequality level="\d" )user="[^"]*"', r'\1user=""', t).rstrip('\n')


_ITAL_OPAQUE = re.compile(r'(\{\{(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\}|\[\[[^\]]*\]\]|<[^>]+>)')
_ITAL_DIGITS = re.compile(r'\d+(?:[.,:;\-–/]+\d+|\s+\d+)*[.,:;]*')
_HAS_LETTER = re.compile(r'[^\W\d_]')


def _has_visible_letter(s: str) -> bool:
    return bool(_HAS_LETTER.search(wiki_to_plain(s)))


def _split_italic_digits(inner: str) -> str:
    if not re.search(r'\d', inner):
        return "''" + inner + "''"
    pieces = []
    for idx, part in enumerate(_ITAL_OPAQUE.split(inner)):
        if not part:
            continue
        if idx % 2 == 1:
            # Keep templates/links/tags opaque; treat non-letter templates like {{br}} as upright
            pieces.append((not _has_visible_letter(part), part))
        else:
            pos = 0
            for m in _ITAL_DIGITS.finditer(part):
                if m.start() > pos:
                    pieces.append((False, part[pos:m.start()]))
                pieces.append((True, m.group(0)))
                pos = m.end()
            if pos < len(part):
                pieces.append((False, part[pos:]))
    if not any(is_d for is_d, _ in pieces):
        return "''" + inner + "''"
    merged = []
    for is_d, txt in pieces:
        if merged and merged[-1][0] == is_d:
            merged[-1] = (is_d, merged[-1][1] + txt)
        else:
            merged.append((is_d, txt))
    out = []
    for is_d, txt in merged:
        if is_d or not _has_visible_letter(txt):
            out.append(txt)
        else:
            lead = txt[:len(txt) - len(txt.lstrip())]
            trail = txt[len(txt.rstrip()):]
            core = txt.strip()
            a_lead = "'" if core.startswith("'") else ''
            if a_lead:
                core = core[1:]
            a_trail = "'" if core.endswith("'") else ''
            if a_trail:
                core = core[:-1]
            if _has_visible_letter(core):
                out.append(lead + a_lead + "''" + core + "''" + a_trail + trail)
            else:
                out.append(txt)
    return ''.join(out)


def unitalic_digits(wikitext: str) -> str:
    """Keep Arabic numerals (0–9) upright by closing ''…'' italic runs around them (owner 2026-11-26)."""
    def fix_line(line: str) -> str:
        if "''" not in line or not re.search(r'\d', line):
            return line
        out = []
        i, n = 0, len(line)
        while i < n:
            if line.startswith("'''", i):
                j = i
                while j < n and line[j] == "'":
                    j += 1
                out.append(line[i:j])
                i = j
                continue
            if line.startswith("''", i):
                j = i + 2
                found = -1
                while j < n:
                    if line.startswith("'''", j):
                        while j < n and line[j] == "'":
                            j += 1
                        continue
                    if line.startswith("''", j):
                        found = j
                        break
                    j += 1
                if found >= 0:
                    out.append(_split_italic_digits(line[i + 2:found]))
                    i = found + 2
                    continue
            out.append(line[i])
            i += 1
        return ''.join(out)
    return '\n'.join(fix_line(line) for line in wikitext.split('\n'))


_HTML_ITAL = re.compile(r'<i>([^<]*)</i>')


def _split_html_italic_digits(inner: str) -> str:
    if not re.search(r'\d', inner):
        return f'<i>{inner}</i>'
    pieces = []
    pos = 0
    for m in _ITAL_DIGITS.finditer(inner):
        if m.start() > pos:
            pieces.append((False, inner[pos:m.start()]))
        pieces.append((True, m.group(0)))
        pos = m.end()
    if pos < len(inner):
        pieces.append((False, inner[pos:]))
    out = []
    for is_d, txt in pieces:
        if is_d or not _HAS_LETTER.search(txt):
            out.append(txt)
        else:
            lead = txt[:len(txt) - len(txt.lstrip())]
            trail = txt[len(txt.rstrip()):]
            core = txt.strip()
            out.append(f'{lead}<i>{core}</i>{trail}')
    return ''.join(out)


def unitalic_html_digits(html: str) -> str:
    """Keep Arabic numerals (0–9) upright by closing <i>…</i> italic spans around them."""
    if '<i>' not in html or not re.search(r'\d', html):
        return html
    return _HTML_ITAL.sub(lambda m: _split_html_italic_digits(m.group(1)), html)


_BRACE_PAIR = re.compile(r'\{\{|\}\}')
_BRACE_OR_PIPE = re.compile(r'\{\{|\}\}|\|')
_BRACE_OR_EQ = re.compile(r'\{\{|\}\}|=')
_TRAIL_NOP = re.compile(r'\n?\{\{nop\}\}\s*$')
_ORPHAN_HEAD = re.compile(r'(?:\{\{c\|\{\{(?:larger|x-larger|xx-larger|sc)\|[^\n]+\}\}\}\}\s*)+')
_COLOPHON = re.compile(r'\b(?:LAVS DEO|FINIS|AMEN)\b', re.I)
_NESTED_TPL = re.compile(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}')
_ASCII_WORD = re.compile(r'[A-Za-z]+')


def scan_template(s: str, start: int) -> int:
    """Given s[start:start+2] == '{{', return index immediately after the matching '}}' (or len(s))."""
    depth = 1
    for m in _BRACE_PAIR.finditer(s, start + 2):
        if m.group(0) == '{{':
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return m.end()
    return len(s)


def split_template_args(s: str, arg_start: int) -> tuple[list[str], int]:
    """Split a template's arguments (starting after the first '|', depth 1) at top-level '|'.
    Returns (cells, end_index_after_closing_braces)."""
    depth, seg, parts = 1, arg_start, []
    for m in _BRACE_OR_PIPE.finditer(s, arg_start):
        tok = m.group(0)
        if tok == '{{':
            depth += 1
        elif tok == '}}':
            depth -= 1
            if depth == 0:
                parts.append(s[seg:m.start()])
                return parts, m.end()
        elif depth == 1:
            parts.append(s[seg:m.start()])
            seg = m.end()
    parts.append(s[seg:])
    return parts, len(s)


def template_has_top_eq(s: str, arg_start: int) -> bool:
    """True when a top-level '=' occurs inside the template whose first argument starts at arg_start."""
    depth = 1
    for m in _BRACE_OR_EQ.finditer(s, arg_start):
        tok = m.group(0)
        if tok == '{{':
            depth += 1
        elif tok == '}}':
            depth -= 1
            if depth == 0:
                return False
        elif depth == 1:
            return True
    return False


def orphan_foot_kind(page_body: str) -> tuple[str, str] | None:
    """Detect a trailing heading-only block or short (<10 word) {{dropinitial}} tail at a page foot.
    Returns ('heading', last_para), ('dropinitial', last_para), or None."""
    end_clean = _TRAIL_NOP.sub('', page_body.rstrip())
    paras = [pp.strip() for pp in end_clean.split('\n\n') if pp.strip()]
    if len(paras) < 2:
        return None
    last_para = paras[-1]
    if _ORPHAN_HEAD.fullmatch(last_para) and not _COLOPHON.search(last_para):
        return 'heading', last_para
    if '{{dropinitial|' in last_para:
        after_di = last_para.split('{{dropinitial|', 1)[1]
        plain_di = _NESTED_TPL.sub(' ', after_di)
        if len(_ASCII_WORD.findall(plain_di)) < 10:
            return 'dropinitial', last_para
    return None
