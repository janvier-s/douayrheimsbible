"""Lint generated Wikisource page files. Read-only: fix the generator or the data, regenerate.

usage: rh.py lint PAGES_DIR [--only CODE,CODE] [--skip CODE,CODE] [--quiet]
               [--allow-loss FEATURE:SCOPE[,...]] [--allow-shift FEATURE:SCOPE[,...]] --reason TEXT
SCOPE is *, a page n or a range a-b; features are listed in fidelity.py.
Exit status 1 if any error is found (warnings do not fail).

Checks (E = error, W = warning):
  E-ital      italics ('' ... '') unbalanced on a page (counted outside <noinclude>), 4+ apostrophes in a row,
              or Arabic digits (0–9) inside an italic run (the 1582 print sets numerals upright, owner 2026-11-26).
              Each page is parsed alone, so an italic running over a page break must be
              closed at the end of one page and reopened on the next.
  E-bold      odd number of '''
  E-brace     {{ }} unbalanced
  E-tag       <noinclude>/<pagequality> structure broken; stray <i> <b> <br> <na> <cr> <alt> tags
  E-sentinel  leftover generator sentinels (⟦ ⟧) or unreplaced {{MINNER| {{MOUTER|
  E-margin    {{MarginNote}} lacking margin=left|right, margin-width, or text, or empty;
              {{outside L}}/{{outside R}}/{{outside RL}} empty, a sidenotes page without {{sidenotes begin}}/{{sidenotes end}},
              or a margin-letter {{sup|a–d}} glued inside a word
  E-hw-title  every {{hws}}/{{hwe}} needs a plain-text |title= (no {{…}}, '' or ſ), and {{hws}} prefix must not end with '-' (Template:Hyphenated word start)
  E-tpl-italic italics open across a {{MarginNote}} or any template with '' inside (breaks the layout)
  E-foot-ital italics unbalanced in the running head or the footer
  E-status    <pagequality> level 3 or more without a named proofreader
  E-verse     verse numbers out of order, repeated or skipped (across pages, per chapter)
  E-darkmode  table style contains 'background' (triggers MediaWiki night-mode color:#202122) or '!' (th header borders/shading)
  E-lemma-split  the annotation mark ‖ splits a word (a lemma offset off by some letters)
  E-longs     forbidden s{{ls}} (sſ, RULES §3.1) or illegal word-final i{{ls}}/a{{ls}} (is/as)
  E-lang      bare Greek, Hebrew, or Aramaic outside {{lang|…}} (RULES §3.9)
  E-artifact  double combining macron (ō̄), editorial half-brackets (˹˺), inline box-drawing (│┘),
              modifier anchor typo (ᶜ), curly single quotes (‘’), raw HTML entities (&amp;), or nested {{sc|{{sc|
  E-nfc       text not in Unicode NFC (MediaWiki saves NFC, so live would never match: Greek oxia vs tonos)
  E-gap       page files missing from the numeric run
  E-loss      a print feature (long s, macron, vv, italics, small caps...) dropped against git HEAD,
              or a modern form (w, j, double quote) appeared; fix the cause, or --allow-loss with --reason
  E-shift     a print feature turned into its modern sibling vs HEAD (ſ→s, vv→w); --allow-shift with --reason
  W-header    no {{rh}} running head
  W-rh-caps   capital words in {{rh}} or {{rh/1}} outside {{sc}} (owner: title in lowercase small caps, side words capitalized)
  W-catchword catchword in a footer {{rh}} cell: it belongs in {{continues|…}}
  W-signature printer's signature mark in the footer (owner: signatures are left out)
  W-nop       the next page opens a paragraph but this page does not end with {{nop}} on its own line
  W-linebreak single line break inside a paragraph
  W-space     double space, space before , . ; : ? ! ), space after (, trailing space
  W-mark      on a sidenotes page, a verse marker without the print's † (a chapter's drop initial has none)
  W-quote     straight or curly double quotes in the body (the print has none)
  W-orphan    page ends with a heading-only block or a short (<10 word) {{dropinitial}} tail (shifted page break candidate)
  W-spaced-caps spaced ALL-CAPS word other than A N N O T A T I O N S (use {{sc|…}} instead)
  W-modern-j  modern j/J word in early-print text (excluding Roman numerals and Latin -ij/-ijs)
"""
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

from . import fidelity

NOINC = re.compile(r'<noinclude>.*?</noinclude>', re.S)
ITAL = re.compile(r"(?<!')''(?!')")
BOLD = re.compile(r"(?<!')'''(?!')")
VERSE = re.compile(r'\{\{verse\|chapter=(\d+)\|verse=(\d+)(?:\|align=float)?\}\}|\{\{verseline\|(\d+)\|(\d+)\}\}')
TAGS = re.compile(r'</?(?:i|b|br|na|cr|alt|sc|col-left|col-right|em|strong|span|div|p)\b[^>]*>', re.I)
SENT = re.compile(r'[⟦⟧]|\{\{MINNER\||\{\{MOUTER\|')
INNER = re.compile(r'\{\{[^{}]*\}\}')


SIGNATURE = re.compile(r'^([A-Z])(?:(?i:\1){1,2})?(?: ij| iij)?$')  # A, Aa, Aaa (+ ij, iij): the gathering letter
BLOCKLINE = re.compile(r'^(?:\{\{c\||\{\||\||\{\{nop\}\}|==|:)')  # centred, table, nop, heading, indented verse
OPENS_PARA = re.compile(r"^(?:\{\{c\||\{\{dropinitial|\{\{verse\|chapter=\d+\|verse=1\|align=float\}\}|\{\{verseline\|\d+\|1\}\}\{\{di\||\{\||CHAP\.|''\d+\. |\d+\. '')")  # 12. ''Word.''] heads an annotation
LEAD_NOTES = re.compile(r'^(?:\s|\{\{(?:MarginNote|outside (?:R?L|R))\|(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\})*')

_RH_OPEN = re.compile(r'\{\{rh\|')
_BRACE_TOK = re.compile(r'\{\{|\}\}|\n')
_MN_OPEN = re.compile(r'\{\{(?:MarginNote|outside (?:R?L|R))\|')
_NOINC_CAP = re.compile(r'<noinclude>(.*?)</noinclude>', re.S)
_RH_TPL = re.compile(r'\{\{rh\|((?:[^{}]|\{\{[^{}]*\}\})*)\}\}')
_RH1_TPL = re.compile(r'\{\{rh/1\|(.*)\}\}')
_SC_TPL = re.compile(r'\{\{sc\|[^{}]*\}\}')
_ROMAN_DOT = re.compile(r'\b[IVXLC]+\.')
_CAPS2 = re.compile(r'\b[A-Z]{2,}')
_PAGEQUALITY = re.compile(r'<pagequality level="(\d)" user="([^"]*)"')
_FOUR_QUOTES = re.compile(r"'{4,}")
_OPAQUE = re.compile(r'\{\{(?:[^{}]|\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\})*\}\}|\[\[[^\]]*\]\]|<[^>]+>')
_DIGIT = re.compile(r'\d')
_OUTSIDE_PFX = re.compile(r'^outside (?:R?L|R)\|(?:1=)?')
_LANG_OR_SC = re.compile(r'\{\{(?:lang\|[^|{}]*|sc)\|([^{}]*)\}\}')
_MN_MARGIN = re.compile(r'\|margin=(left|right)\b')
_MN_WIDTH = re.compile(r'\|margin-width=\d+\b')
_HW_OPEN = re.compile(r'\{\{(?:hwe|hws)\|')
_HWS_PFX = re.compile(r'\{\{hws\|((?:[^{}|]|\{\{[^{}]*\}\})*)')
_HW_TITLE = re.compile(r'\|title=((?:[^{}|]|\{\{[^{}]*\}\})*)')
_HW_BAD_TITLE = re.compile(r"\{\{|''|ſ")
_SUP_SPLIT = re.compile(r'(?:[^\W\d_]|[\u0300-\u036f])\{\{sup\|[a-d]\}\}|\{\{sup\|[a-d]\}\}(?:[^\W\d_]|[\u0300-\u036f])')
_LEMMA_SPLIT = re.compile(r"(?:^|[\s(])[^\W\d_]{1,2}\{\{sup\|‖\}\} [a-zſ]")
_TABLE = re.compile(r'\{[|].*?\|\}', re.S)
_TBL_BG = re.compile(r'style=[\'"][^\'"]*\bbackground\b', re.I)
_TBL_TH = re.compile(r'^\s*!(?:[^\n]*\||[^\n]+)', re.M)
_BAD_SPACE = re.compile(r'\S  +\S|\s[,.;:?!)]|\(\s')
_NOTE_SPACE_PUNCT = re.compile(r'\s\{\{(?:MarginNote|outside (?:R?L|R))\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}[,.;:?!)]')
_DBL_QUOTE = re.compile(r'["“”]')
_ILLEGAL_LONGS = re.compile(r'[sS]\{\{ls\}\}|\b[ia]\{\{ls\}\}(?![A-Za-z{])')
_LANG_TPL = re.compile(r'\{\{lang\|[^|}]+\|[^}]*\}\}')
_FOREIGN_SCRIPT = re.compile(r'[\u0370-\u03FF\u1F00-\u1FFF\u0590-\u05FF]+')
_ARTIFACT = re.compile(r'[āēīōūĀĒĪŌŪ]\u0304|[˹˺│┘┐┌└├┤ᶜ‘’]|&(?:amp|lt|gt|nbsp);|\{\{sc\|\{\{sc\|')
_SPACED_CAPS = re.compile(r'\b(?:[A-Z] ){3,}[A-Z]\b')
_TPL_OPEN = re.compile(r'\{\{[a-zA-Z0-9 _/-]+\|')
_TPL_BARE = re.compile(r'\{\{[a-zA-Z0-9 _/-]+\}\}')
_TAG_OR_ATTR = re.compile(r'<[^>]+>|\b[a-zA-Z0-9_-]+="[^"]*"')
_J_WORD = re.compile(r'\b[A-Za-z]*[jJ][A-Za-z]*\b')
_ROMAN_J = re.compile(r'[ivxlcdm]+j', re.I)
_LATIN_IJ = re.compile(r'[A-Za-z]*ij[s]?')
_TRAIL_NOP = re.compile(r'\n?\{\{nop\}\}\s*$')
_ORPHAN_HEAD = re.compile(r'(?:\{\{c\|\{\{(?:larger|x-larger|xx-larger|sc)\|[^\n]+\}\}\}\}\s*)+')
_COLOPHON = re.compile(r'\b(?:LAVS DEO|FINIS|AMEN)\b', re.I)
_NESTED_TPL = re.compile(r'\{\{(?:[^{}]|\{\{[^{}]*\}\})*\}\}')
_ASCII_WORD = re.compile(r'[A-Za-z]+')
_CHAP_OR_ANNOT = re.compile(r'\{\{c\|\{\{larger\|(?:\{\{sc\|Chap|A N N O T)')


def rh_cells(block):
    """The cells of each {{rh|…}} in a block, split at top-level pipes."""
    out = []
    for m in _RH_OPEN.finditer(block):
        depth, j, cells, cur = 1, m.end(), [], ''
        while j < len(block) and depth:
            if block.startswith('{{', j):
                depth, cur, j = depth + 1, cur + '{{', j + 2
            elif block.startswith('}}', j):
                depth, j = depth - 1, j + 2
                if depth:
                    cur += '}}'
            elif block[j] == '|' and depth == 1:
                cells.append(cur)
                cur, j = '', j + 1
            else:
                cur, j = cur + block[j], j + 1
        out.append(cells + [cur])
    return out


def braces(t):
    """Problem string or ''. Counts {{ and }} left to right."""
    depth, line, first = 0, 1, 1
    for m in _BRACE_TOK.finditer(t):
        tok = m.group(0)
        if tok == '{{':
            if depth == 0:
                first = line
            depth += 1
        elif tok == '}}':
            depth -= 1
            if depth < 0:
                return f'line {line}: }}}} without a matching {{{{'
        else:
            line += 1
    return f'{depth} unclosed {{{{ (outermost opened on line {first})' if depth else ''


def margin_notes(t):
    """Yield the text of each {{MarginNote|...}}, {{outside L|...}}, {{outside R|...}} and {{outside RL|...}}, nesting respected."""
    for m in _MN_OPEN.finditer(t):
        depth, j = 1, m.end()
        while j < len(t) and depth:
            if t.startswith('{{', j):
                depth, j = depth + 1, j + 2
            elif t.startswith('}}', j):
                depth, j = depth - 1, j + 2
            else:
                j += 1
        yield t[m.start() + 2:j - 2]


def near(s, a, b, w=22):
    return repr(s[max(0, a - w):b + w])


def head_texts(d, nums):
    """{n: page text in git HEAD}; pages not in HEAD, or a directory outside git, are left out."""
    pre = subprocess.run(['git', '-C', str(d), 'rev-parse', '--show-prefix'], capture_output=True, text=True)
    if pre.returncode:
        return {}
    req = ''.join(f'HEAD:{pre.stdout.strip()}{n}.wiki\n' for n in nums).encode()
    raw = subprocess.run(['git', '-C', str(d), 'cat-file', '--batch'], input=req, capture_output=True).stdout
    out, i = {}, 0
    for n in nums:
        j = raw.index(b'\n', i)
        head = raw[i:j].split()
        if len(head) == 3 and head[1] == b'blob':
            size = int(head[2])
            out[n] = raw[j + 1:j + 1 + size].decode()
            i = j + 1 + size + 1
        else:
            i = j + 1
    return out


def fidelity_vs_head(d, ov):
    """E-loss / E-shift for each page whose print features dropped against git HEAD."""
    files = {int(f.stem): f for f in Path(d).glob('*.wiki')}
    base = head_texts(d, sorted(files))
    out = []
    for n in sorted(base):
        cur = files[n].read_text()
        if base[n] == cur:
            continue
        for msg in fidelity.refusals(n, base[n], cur, ov, with_where=True):
            out.append(('E-shift' if ' shift ' in msg else 'E-loss', n, msg + ' vs HEAD'))
    return out


def lint(d, ov=None):
    """List of (code, page, message). With overrides `ov`, also the fidelity check against git HEAD."""
    out = fidelity_vs_head(d, ov) if ov is not None else []
    files = sorted(Path(d).glob('*.wiki'), key=lambda f: int(f.stem))
    nums = [int(f.stem) for f in files]
    for a, b in zip(nums, nums[1:]):
        if b != a + 1:
            out.append(('E-gap', a, f'pages {a + 1}-{b - 1} missing from the run'))
    book_starts = set()
    bp = Path(d).parent / 'books.json'
    if bp.exists():
        import json
        book_starts = {cfg['first'] for cfg in json.loads(bp.read_text()).values() if isinstance(cfg, dict) and 'first' in cfg}
    last_ch = last_v = None
    bodies = {}
    for f in files:
        n = int(f.stem)
        if n in book_starts:
            last_ch = last_v = None
            if n == 695:  # 2 Peter 1:1-4 is on page 694
                last_ch, last_v = 1, 4
            if n == 717:  # 2 John 1:1-3 is on page 716
                last_ch, last_v = 1, 3
            if n == 719:  # 3 John 1:1-7 is on page 718
                last_ch, last_v = 1, 7
        t = f.read_text()
        body = NOINC.sub('', t)
        if not t.isascii() and unicodedata.normalize('NFC', t) != t:
            out.append(('E-nfc', n, 'text is not NFC-normalised'))

        # page structure
        if not t.startswith('<noinclude><pagequality '):
            out.append(('E-tag', n, 'does not start with <noinclude><pagequality …>'))
        if t.count('<noinclude>') != 2 or t.count('</noinclude>') != 2:
            out.append(('E-tag', n, f'expected 2 <noinclude> blocks, found {t.count("<noinclude>")} open / {t.count("</noinclude>")} close'))
        if not t.rstrip().endswith('</noinclude>'):
            out.append(('E-tag', n, 'does not end with </noinclude>'))
        for m in TAGS.finditer(body):
            out.append(('E-tag', n, f'stray tag {m.group(0)!r}'))
        blocks = _NOINC_CAP.findall(t)
        if '{{outside' in body or '{{sidenotes' in t:
            if len(blocks) != 2 or '{{sidenotes begin}}' not in blocks[0] or not blocks[1].rstrip().endswith('{{sidenotes end}}'):
                out.append(('E-margin', n, '{{outside …}} notes need {{sidenotes begin}} in the header and {{sidenotes end}} at the end of the footer'))
        if not blocks or '{{rh|' not in blocks[0]:
            out.append(('W-header', n, 'no {{rh}} running head'))
        if blocks:
            for m in _RH_TPL.finditer(blocks[0]):
                bare = _SC_TPL.sub('', m.group(1))
                if _CAPS2.search(_ROMAN_DOT.sub('', bare)):
                    out.append(('W-rh-caps', n, f'capitals in the running head: use small caps ({m.group(0)[:50]})'))
            for m in _RH1_TPL.finditer(blocks[0]):  # centred head (front matter)
                bare = _SC_TPL.sub('', m.group(1))
                if _CAPS2.search(bare):
                    out.append(('W-rh-caps', n, f'capitals in the centred running head: use small caps ({m.group(0)[:50]})'))
        m = _PAGEQUALITY.search(t)
        if m and int(m.group(1)) >= 3 and not m.group(2).strip():
            out.append(('E-status', n, f'pagequality level {m.group(1)} without a named proofreader: use level 1'))
        foot = blocks[-1] if len(blocks) > 1 else ''
        for cells in rh_cells(foot):
            if len(cells) > 2 and cells[2].strip():
                out.append(('W-catchword', n, f'catchword {cells[2]!r} in a footer {{{{rh}}}}: use {{{{continues|…}}}}'))
            sig = [c for k, c in enumerate(cells) if SIGNATURE.match(c.strip()) and (k == 1 or ' ' in c.strip())]
            if sig:  # a bare letter only in the centre cell, where the print sets it; with ij/iij anywhere
                out.append(('W-signature', n, f'signature mark in the footer: {foot[:60]!r}'))

        # italics and bold
        ni = len(ITAL.findall(body))
        if ni % 2:
            out.append(('E-ital', n, f'unbalanced italics ({ni} markers): close at the page end, reopen on the next'))
        for blk in blocks:
            if len(ITAL.findall(blk)) % 2:
                out.append(('E-foot-ital', n, f'unbalanced italics in running head/footer: {blk[-60:]!r}'))
            for m in _FOUR_QUOTES.finditer(blk):
                out.append(('E-foot-ital', n, f'{len(m.group(0))} apostrophes in a row in running head/footer near …{near(blk, m.start(), m.end())}'))
        nb = len(BOLD.findall(body))
        if nb % 2:
            out.append(('E-bold', n, f"odd number of ''' ({nb})"))
        for m in _FOUR_QUOTES.finditer(body):
            out.append(('E-ital', n, f'{len(m.group(0))} apostrophes in a row near …{near(body, m.start(), m.end())}'))
        # Arabic numerals are never set in italic in the 1582 print (owner 2026-11-26)
        for region in (body, foot):
            for line in region.split('\n'):
                if "''" not in line or not _DIGIT.search(line):
                    continue
                pos_i, ln_len = 0, len(line)
                while pos_i < ln_len:
                    if line.startswith("'''", pos_i):
                        while pos_i < ln_len and line[pos_i] == "'":
                            pos_i += 1
                        continue
                    if line.startswith("''", pos_i):
                        end_i = pos_i + 2
                        while end_i < ln_len and not (line.startswith("''", end_i) and not line.startswith("'''", end_i)):
                            if line.startswith("'''", end_i):
                                while end_i < ln_len and line[end_i] == "'":
                                    end_i += 1
                            else:
                                end_i += 1
                        if end_i < ln_len:
                            plain_inner = _OPAQUE.sub('', line[pos_i + 2:end_i])
                            if _DIGIT.search(plain_inner):
                                out.append(('E-ital', n, f'numeral inside italics near …{near(line, pos_i, min(end_i + 2, pos_i + 40))}'))
                            pos_i = end_i + 2
                            continue
                    pos_i += 1

        # templates
        p = braces(t)
        if p:
            out.append(('E-brace', n, p))
        for m in SENT.finditer(t):
            out.append(('E-sentinel', n, f'leftover {m.group(0)!r} near …{near(t, m.start(), m.end())}'))
        for tpl in margin_notes(body):
            if tpl.startswith('outside'):
                note = _OUTSIDE_PFX.sub('', tpl)
                if not INNER.sub('', _LANG_OR_SC.sub(r'\1', note)).strip():
                    out.append(('E-margin', n, 'empty margin note'))
                continue
            if not (_MN_MARGIN.search(tpl) and _MN_WIDTH.search(tpl) and '|text=' in tpl):
                out.append(('E-margin', n, f'malformed margin note: {tpl[:70]!r}'))
            elif not INNER.sub('', _LANG_OR_SC.sub(r'\1', tpl.split('|text=', 1)[1])).strip():
                out.append(('E-margin', n, 'empty margin note'))

        # hws/hwe title parameter check (required when param 2 has {{ls}} to avoid malformed HTML in Page: space)
        for m in _HW_OPEN.finditer(body):
            depth, j = 1, m.end()
            while j < len(body) and depth:
                if body.startswith('{{', j):
                    depth, j = depth + 1, j + 2
                elif body.startswith('}}', j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            tpl = body[m.start():j]
            if tpl.startswith('{{hws|'):
                prefix = _HWS_PFX.match(tpl)
                if prefix and prefix.group(1).endswith('-'):
                    out.append(('E-hw-title', n, f'hws prefix ends with hyphen (template adds one automatically): {tpl[:60]}'))
            title = _HW_TITLE.search(tpl)
            if not title:
                out.append(('E-hw-title', n, f'hyphen template without |title=: {tpl[:50]}'))
            elif _HW_BAD_TITLE.search(title.group(1)):
                out.append(('E-hw-title', n, f'hyphen template title must be plain text: {tpl[:60]}'))

        for m in _SUP_SPLIT.finditer(body):
            out.append(('E-margin', n, f'margin letter {{{{sup|…}}}} splits a word near …{near(body, m.start(), m.end())}'))
        for m in _LEMMA_SPLIT.finditer(body):  # 'l{{sup|‖}} et': the mark inside 'let'
            out.append(('E-lemma-split', n, f'‖ splits a word: {body[max(0, m.start() - 15):m.end() + 10]}'))
        depth = 0  # template depth at the start of each line: breaks inside {{center|…}} blocks are layout
        body_lines = body.split('\n')
        for a_line, b_line in zip(body_lines, body_lines[1:]):
            depth += a_line.count('{{') - a_line.count('}}')
            if depth == 0 and a_line.strip() and b_line.strip() and not (
                    BLOCKLINE.match(a_line) or BLOCKLINE.match(b_line) or a_line.rstrip().endswith('}}')):
                out.append(('W-linebreak', n, f'single line break inside a paragraph near …{a_line[-30:]!r}'))
        bodies[n] = body

        # margin note inside unclosed italics check (MediaWiki parser issue: italics cannot extend over floated span)
        for para in body.split('\n\n'):
            pos = 0
            in_ital = False
            while pos < len(para):
                if para.startswith('{{', pos):
                    depth, j = 1, pos + 2
                    while j < len(para) and depth:
                        if para.startswith('{{', j):
                            depth, j = depth + 1, j + 2
                        elif para.startswith('}}', j):
                            depth, j = depth - 1, j + 2
                        else:
                            j += 1
                    tmpl = para[pos:j]
                    pos = j
                    if in_ital and (tmpl.startswith(('{{MarginNote', '{{outside')) or "''" in tmpl):
                        out.append(('E-tpl-italic', n, f'template inside unclosed italics near …{near(para, pos - len(tmpl), pos)}'))
                elif para.startswith("'''''", pos):
                    in_ital = not in_ital
                    pos += 5
                elif para.startswith("'''", pos):
                    pos += 3
                elif para.startswith("''", pos):
                    in_ital = not in_ital
                    pos += 2
                else:
                    pos += 1

        # dark mode / table checks
        if '{|' in body:
            for tbl in _TABLE.finditer(body):
                tbl_text = tbl.group(0)
                for m in _TBL_BG.finditer(tbl_text):
                    out.append(('E-darkmode', n, "table style contains 'background' which triggers MediaWiki night-mode color:#202122; omit background entirely"))
                for m in _TBL_TH.finditer(tbl_text):
                    out.append(('E-darkmode', n, "table header '!' (th) creates default browser/skin borders and shading; use standard '|' (td) with bold text instead"))

        # verse sequence and marks
        for m in VERSE.finditer(body):
            ch, v = int(m.group(1) or m.group(3)), int(m.group(2) or m.group(4))
            if n == 718 and v == 1:  # 3 John begins mid-page on page 718
                last_ch = last_v = None
            if ch != last_ch:
                if v != 1:
                    out.append(('E-verse', n, f'chapter {ch} starts at verse {v}'))
            elif v != last_v + 1:
                out.append(('E-verse', n, f'{ch}:{v} follows {ch}:{last_v}'))
            last_ch, last_v = ch, v
            # the print sets † at every verse start but a chapter's first, under its drop initial (§2.1)
            # {{dropinitial|T|fl={{verse|…}}}}, or a chapter's first verse set before its initial: no †
            in_drop = body.startswith('}}', m.end()) or v == 1
            if (m.group(3) or '{{sidenotes begin}}' in t) and not in_drop and not body.startswith(('†', '{{di|'), m.end()):
                out.append(('W-mark', n, f'{ch}:{v} lacks the print\'s † after the verse number'))

        # spacing and quotes
        for lineno, line in enumerate(body_lines, 1):
            if line != line.rstrip():
                out.append(('W-space', n, f'trailing space on body line {lineno}'))
            plain = line
            while INNER.search(plain):
                plain = INNER.sub('X', plain)
            for m in _BAD_SPACE.finditer(plain):
                out.append(('W-space', n, f'{m.group(0)!r} near …{near(plain, m.start(), m.end())}'))
        for m in _NOTE_SPACE_PUNCT.finditer(body):
            out.append(('W-space', n, f'space before a margin note that precedes punctuation near …{near(body, m.start(), m.start() + 1)}'))
        flat = body
        while INNER.search(flat):
            flat = INNER.sub('', flat)
        for m in _DBL_QUOTE.finditer(flat):
            out.append(('W-quote', n, f'quote mark near …{near(flat, m.start(), m.end())}'))

        # long-s hygiene (RULES §3.1): never s{{ls}} or word-final i{{ls}}/a{{ls}}
        for m in _ILLEGAL_LONGS.finditer(body):
            out.append(('E-longs', n, f'illegal long-s {m.group(0)!r} near …{near(body, m.start(), m.end())}'))

        # foreign scripts must be wrapped in {{lang|…}} (RULES §3.9)
        body_no_lang = _LANG_TPL.sub(' ', body) if '{{lang|' in body else body
        if not body_no_lang.isascii():
            for m in _FOREIGN_SCRIPT.finditer(body_no_lang):
                out.append(('E-lang', n, f'unwrapped foreign script {m.group(0)!r} (use {{{{lang|…}}}}): …{near(body_no_lang, m.start(), m.end())}'))

        # editorial / encoding artifacts
        for m in _ARTIFACT.finditer(body):
            out.append(('E-artifact', n, f'encoding/editorial artifact {m.group(0)!r} near …{near(body, m.start(), m.end())}'))

        # spaced ALL-CAPS words other than A N N O T A T I O N S (RULES §4.4)
        for m in _SPACED_CAPS.finditer(body):
            if m.group(0).replace(' ', '') != 'ANNOTATIONS':
                out.append(('W-spaced-caps', n, f'spaced capitals {m.group(0)!r} (use {{{{sc|…}}}} if small caps)'))

        # modern j/J in early-print text (RULES §3.3; excludes Roman numerals & Latin -ij/-ijs)
        if 'j' in body_no_lang or 'J' in body_no_lang:
            j_txt = _TPL_OPEN.sub(' ', body_no_lang)
            j_txt = _TPL_BARE.sub(' ', j_txt)
            j_txt = _TAG_OR_ATTR.sub(' ', j_txt)
            for m in _J_WORD.finditer(j_txt):
                w = m.group(0)
                if not (_ROMAN_J.fullmatch(w) or _LATIN_IJ.fullmatch(w)
                        or w.lower() in ('justify', 'adjust', 'object')):
                    out.append(('W-modern-j', n, f'modern j/J word {w!r} near …{near(j_txt, m.start(), m.end())}'))

        # orphaned trailing heading or short drop-initial tail (shifted page-break candidate)
        end_clean = _TRAIL_NOP.sub('', body.rstrip())
        paras_list = [pp.strip() for pp in end_clean.split('\n\n') if pp.strip()]
        if len(paras_list) >= 2:
            last_para = paras_list[-1]
            if _ORPHAN_HEAD.fullmatch(last_para) and not _COLOPHON.search(last_para):
                out.append(('W-orphan', n, f'trailing heading at page foot: {last_para[:60]!r}'))
            elif '{{dropinitial|' in last_para:
                after_di = last_para.split('{{dropinitial|', 1)[1]
                plain_di = _NESTED_TPL.sub(' ', after_di)
                if len(_ASCII_WORD.findall(plain_di)) < 10:
                    out.append(('W-orphan', n, f'short drop-initial tail at page foot: {last_para[:60]!r}'))
    for n, body in bodies.items():
        nxt = bodies.get(n + 1)
        ends = body.rstrip()
        lead = LEAD_NOTES.sub('', nxt or '')
        # a book, Argument or section title (THE SVMME…): its own transclusion; chapter headings are not
        new_work = lead.startswith(('{{c|{{x-larger|', '{{c|{{xx-larger|', '{{c|[[File:')) or (
            lead.startswith('{{c|{{larger|') and not _CHAP_OR_ANNOT.match(lead))
        if nxt is not None and OPENS_PARA.match(lead) and not new_work and not ends.endswith(('\n{{nop}}', '|}')):
            out.append(('W-nop', n, f'page {n + 1} opens a paragraph: end this page with {{{{nop}}}} on its own line'))
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ov = fidelity.parse_overrides(argv)
    args = fidelity.strip_override_args(argv)
    if not args or args[0].startswith('-'):
        sys.exit(__doc__)
    opt = {a: args[i + 1] for i, a in enumerate(args) if a in ('--only', '--skip') and i + 1 < len(args)}
    only = set(opt.get('--only', '').split(',')) - {''}
    skip = set(opt.get('--skip', '').split(',')) - {''}
    res = [r for r in lint(args[0], ov) if (not only or r[0] in only) and r[0] not in skip]
    if '--quiet' not in args:
        for code, n, msg in res:
            print(f'{n}: {code} {msg}')
    errs = [r for r in res if r[0].startswith('E')]
    counts = {}
    for code, _, _ in res:
        counts[code] = counts.get(code, 0) + 1
    summary = ', '.join(f'{k} {v}' for k, v in sorted(counts.items()))
    print(f'{len(errs)} error(s), {len(res) - len(errs)} warning(s)' + (f' — {summary}' if summary else ''))
    sys.exit(1 if errs else 0)

