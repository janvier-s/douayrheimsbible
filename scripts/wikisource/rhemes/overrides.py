"""Patches the print needs at a page, verse or note: per book, code-shaped (spec §8).
Plain per-book values are in books.json (config.py). Moved verbatim from generate.py."""

# The title lines as printed, where the title does not split at its last ' OF'.
ARGUMENT_TITLES = {('psalms', 1): [('x-larger', 'PROEMIAL ANNOTATIONS'), ('larger', 'vpon the Booke of Pſalmes.')],
                   ('psalms', 0): [('larger', 'Concerning interpretation of holie Scriptures')],
                   ('isaie', 1): [('x-larger', 'THE FOVRT PART'), ('larger', 'OF THE OLD TESTAMENT'), ('larger', 'CONTEINING PROPHETICAL'),
                                 ('larger', 'BOOKES.'), ('', 'The argument of Prophetical bookes in general.')],
                   ('isaie', 0): [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'PROPHECIE OF ISAIE.')],
                   ('1-machabees', 0): [('xx-larger', 'THE BOOKES OF'), ('xx-larger', 'MACHABEES'), ('larger', 'PERTEYNING TO THE HI-'),
                                        ('larger', 'STORICAL PART OF THE'), ('larger', 'OLD TESTAMENT.'),
                                        ('', 'The argument of the bookes of Machabees,'), ('', 'with other proœmial Annotations.')],
                   ('proverbs', 1): [('x-larger', 'THE THIRD PART'), ('larger', 'OF THE OLD TESTAMENT,'), ('larger', 'CONTEINING SAPIENTIAL'),
                                     ('larger', 'BOOKES.'), ('', 'The argument of Sapiential Bookes.')],
                   ('proverbs', 0): [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'PROVERBES.')],
                   ('2-esdras', 0): [('x-larger', 'THE ARGVMENT OF THE BOOKE'), ('larger', 'OF NEHEMIAS.')],
                   # 1609 pp. 989-990 (wiki 1009-1010): the essay on the deuterocanonical books, then Tobias's Argument
                   ('tobias', 1): [('x-larger', 'ANNOTATIONS.'), ('', "''Concerning the bookes of'' TOBIAS, IVDITH, WISDOM,"),
                                   ('', "ECCLESIASTICVS, ''and'' MACHABEES.")],
                   ('tobias', 0): [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'BOOKE OF TOBIE.')],
                   ('1-esdras', 1): [('x-larger', 'THE CONTINVANCE OF THE CHVRCH'), ('larger', 'AND RELIGION, IN THE FIFTH AGE.'),
                                   ('', 'From the fundation of the Temple, to the captiuitie in Babylon. The ſpace of 430. yeares.')],
                   ('1-esdras', 0): [('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'BOOKES OF ESDRAS.')],
                   ('acts', 0): [('x-larger', '❧ THE ARGVMENT OF'), ('larger', 'THE ACTES OF THE'), ('larger', 'APOSTLES.')],
                   ('romans', 1): [('x-larger', '❧ THE ARGVMENT OF THE'), ('larger', 'EPISTLES IN GENERAL.')],
                   ('romans', 0): [('larger', 'THE TIME VVHEN THE EPISTLE'), ('larger', 'TO THE ROMANES VVAS VVRITTEN,'),
                                   ('larger', "''and the Argument thereof.''")],
                   ('1-corinthians', 0): [('x-larger', '❧ THE ARGVMENT OF THE'),
                                          ('larger', 'FIRST EPISTLE TO THE'),
                                          ('larger', 'CORINTHIANS.')],
                   ('galatians', 0): [('x-larger', '❧ THE ARGVMENT OF THE'),
                                  ('larger', 'EPISTLE OF S. PAVL TO'),
                                  ('larger', 'THE GALATIANS.')],
                   ('ephesians', 0): [('x-larger', '❧ THE ARGVMENT OF THE'),
                                  ('larger', 'EPISTLE OF S. PAVL TO'),
                                  ('larger', 'THE EPHESIANS.')],
                   ('philippians', 0): [('x-larger', '❧ THE ARGVMENT OF THE'),
                                        ('larger', 'EPISTLE OF S. PAVL TO'),
                                        ('larger', 'THE PHILIPPIANS.')],
                   ('colossians', 0): [('x-larger', '❧ THE ARGVMENT OF THE'),
                                       ('larger', 'EPISTLE OF S. PAVL TO'),
                                       ('larger', 'THE COLOSSIANS.')],
                   ('1-thessalonians', 0): [('x-larger', '❧ THE ARGVMENT OF THE'),
                                            ('larger', 'FIRST EPISTLE OF S. PAVL TO'),
                                            ('larger', 'THE THESSALONIANS.')],
                   ('1-timothy', 0): [('x-larger', 'THE ARGVMENT OF THE'),
                                      ('larger', 'FIRST EPISTLE OF S. PAVL TO'),
                                      ('larger', 'TIMOTHEE.')],
                   ('james', 0): [('x-larger', '❧ THE ARGVMENT OF THE'),
                                  ('larger', 'EPISTLE OF S. IAMES.')],
                   ('1-peter', 0): [('x-larger', 'THE ARGVMENT OF BOTH'),
                                    ('larger', 'THE EPISTLES OF S. PETER, THE'),
                                    ('larger', 'FIRST, AND THE SECOND.')],
                   ('1-john', 0): [('x-larger', 'THE ARGVMENT OF S.'),
                                   ('larger', 'IOHNS THREE EPISTLES.')],
                   ('jude', 0): [('x-larger', 'THE ARGVMENT OF THE'),
                                 ('larger', 'EPISTLE OF S. IVDE.')],
                   ('apocalypse', 0): [('x-larger', 'THE ARGVMENT OF THE'),
                                       ('larger', 'APOCALYPSE OF S. IOHN.')],
                   ('numbers', 0): [('x-larger', 'THE ARGVMENT OF THE'),
                                    ('larger', 'BOOKE OF NVMERI.')],
                   ('josue', 0): [('xx-larger', 'THE SECOND PART'),
                                  ('x-larger', 'OF THE OLD TESTAMENT:'),
                                  ('larger', 'CONTEINING HISTORICAL'),
                                  ('larger', 'BOOKES.'),
                                  ('x-larger', 'The argument of the booke of Ioſue.')],
                   ('judges', 0): [('x-larger', 'THE ARGVMENT OF THE'),
                                   ('larger', 'BOOKE OF IVDGES.')],
                   ('1-kings', 0): [('x-larger', 'THE ARGVMENT OF THE FIRST'),
                                    ('larger', 'BOOKE OF KINGES.')]}

# Multi-page Arguments: the text that opens each following page (read on the scans, pdf314-316, pdf405-409).
ARGUMENT_BREAKS = {'proverbs': ["''Al fiue''"],  # 1610 p. 268 opens a paragraph
                   'daniel': ['wordes: Wheras'],  # 1610 p. 770
                   # 1610 pp. 4-14, the Proemial Annotations (Kraken's first line of each page)
                   'psalms': ['not diuers authores, but', ('Catullus, and Cerenus,', 'Cerenus', 2), "he)'' al greatnes",
                              'was none before, and prophecied', 'manie admirable and miraculous', 'application of ſome ſpecial part',
                              'exactly tranſlated, yet the number', ('It conioyneth the vvhole', 'conioyneth', 3),
                              'inſtruments praiſing God. Likewiſe', ('often alteration, yet', 'alteration', 6), 'forme (as S. Ierom'],
                   'isaie': ['and Sapiential precepts:', 'of holie Scriptures, and other godlie', 'and was cruelly'],  # pp. 450-452
                   '1-machabees': ['is alſo extant in Greke, and Latin', 'fact, and admonisheth'],  # pp. 890-891
                   'tobias': ['{{c|{{x-larger|THE ARGVMENT OF THE}}}}'],  # 1609 p. 990 opens with Tobias's Argument
                   'acts': ['Gentiles, by the miniſterie', 'Ievves, and conſequently'],
                   'romans': ['beleeued him to be', 'any Catholike of this time.', 'Gal. 4. ſaying', 'may, and geuing no offence'],
                   'apocalypse': ['comming of Antichriſt: After al'],
                   # pp. 954-963: the fifth-age Continuance essay, then the Argument of Esdras (print pb 935-943).
                   # (snippet, word, n): the page breaks inside that word of the snippet, after its first n letters.
                   '1-esdras': ["Temple. 3. ''Reg.", "3. ''Reg.'' 15. 4. ''Reg.'' 23.",
                                ('obſerue his commandmentes:', 'commandmentes', 7), 'twentie yeares, his ſonne',
                                "''Contrariwiſe''", 'heauen, that it rayned', "altars, ''and'' imaginarie",
                                ('he anſwered,', 'anſwered', 5), "''admonished Prieſtes"]}

# John's Argument is two scan pages (pdf242-243), the word Pas-sion broken at the page end:
# (letters before the break, the word that follows the broken one); the whole word is read from the data.
ARGUMENT_SPLIT = {'john': (3, 'beheaded')}

# Books whose Argument, title and chapter 1 share the first page (1610 p. 317, Ecclesiastes): the Argument is
# set above the title on the first body page, labelled <book>-intro, and takes no page of its own.
ARGUMENT_ON_TITLE_PAGE = {'ecclesiastes'}

# A book whose title (and often its first verses) begins at the foot of the previous book's last page (1610: most
# of the twelve lesser prophets, 2 Machabees, 3 and 4 Esdras): the previous book's stream ends with the next book's
# own stream up to `cut`, the last words printed on that page (from the XML <pb>); the next book's pages carry the
# rest, from the page after (books.json first). The general form of the 1582 NT's 1 -> 2 Peter and 1 -> 2 -> 3 John.
TRAILING_OPENINGS = {
    'joel': dict(next='amos', cut='graces in his Church.'),                        # p. 829
    'abdias': dict(next='jonas', cut='and it is caulme.'),                         # p. 841
    'jonas': dict(next='micheas', cut='conſumed vnder him: and the'),              # p. 845
    'micheas': dict(next='nahum', cut='to al that wil beleue in him.'),            # p. 853
    'nahum': dict(next='habacuc', cut='their faces a burning'),                    # p. 857
    'habacuc': dict(next='sophonias', cut='by our Lord, and ſweare by'),           # p. 861
    'sophonias': dict(next='aggeus', cut='ſaying: This people ſayth:'),            # p. 865
    'aggeus': dict(next='zacharias', cut='whoſe firſt and'),                       # p. 868
    'zacharias': dict(next='malachie', cut='before his laſt coming to iudge.'),    # p. 883
    'prayer-of-manasses': dict(next='3-esdras', cut='according to your villages and'),  # p. 1002 (wiki 1006)
    '1-machabees': dict(next='2-machabees', cut='and geue he'),                     # p. 946
    '3-esdras': dict(next='4-esdras', cut='two prouinces Tyre'),                    # p. 1028 (wiki 1032)
}

# Intros printed under a book's title, before chapter 1 (the lesser prophets' "THE PROPHECIE OF IOEL."), in roman:
# book -> intro indexes.
# (book, scan stem) that sources._order_ot_tsvs keeps in file order though its text best matches another scan's XML
# page, or matches none: the book's last page, shared with the next book's opening, which the match gives too few of the
# book's own words; or a page before the book's first <pb> in the XML.
SCAN_KEEP = {('nahum', 'nahum-004'), ('3-esdras', '3-esdras-027'),
             ('prayer-of-manasses', 'prayer-of-manasses-001'),  # p. 1005, before the XML's first <pb> of the book
             ('1-machabees', '1-machabees-001'),  # p. 892, the title page (its text best matches p. 893)
             ('osee', 'osee-000a')}  # p. 810 (Commons scan; the cut scans lack it): Argument end, title, summary

TITLE_INTROS = {**{b: [0] for b in ('osee', 'joel', 'amos', 'jonas', 'micheas', 'nahum', 'habacuc', 'sophonias',
                                    'aggeus', 'zacharias', 'malachie', '3-esdras')}}

# Argument notes printed in the INNER margin (read on pdf242: "Iren. li. 2. c. 39." beside chap. 5, 1).
INNER_ARGUMENT_NOTES = {'Iren. li. 2. c. 39.'}

# An Argument's margin letters (a, b, c) keyed to its margin citations: (book, intro) -> the letter and the
# words after it, each found once in the intro. The letter is set as a superscript, and a margin note
# carrying several letters gets a line per letter, as printed (owner 2026-12-01: John's Argument,
# "the b ſonne of Zebedee"; "Hier. in Catal. / a Io. 21, 20. / b Mat. 4, 21. / c Act. 12, 2.").
# The 'a's are the notes' (Io. 21, 20 "whom Jesus loved"; 13, 23 "leaning on his breast"; 13, 24 "Peter beckoned").
ARGUMENT_LETTERS = {
    ('proverbs', 1): ('a <i>correcteth', 'b <i>teacheth', 'c <i>ioyneth'),
    ('john', 0): ('a whom IESVS', 'b ſonne of', 'b the brother', 'c whom Herod', 'a more loued', 'a lieth vpon',
                  'a he deſireth', 'b but he came', 'c onely the virgin'),
}

# Marks in chapter summaries are not in the data yet: words to star, per chapter.
# Matt 2-28 summaries were checked on the scans (round 10): they print no marks.
SUMMARY_STARS = {('matthew', 1): ['Abraham', 'Dauid. 18']}

# Words of a chapter's side heading the print sets in small caps besides its first words (read on the scans).
SIDE_SC = {('mark', 11): lambda x: x.replace(' the Holy ', ' the {{sc|Holy}} ', 1),
           ('john', 1): lambda x: x.replace('THE ACTES', '{{sc|The actes}}', 1),
           ('john', 5): lambda x: x.replace('THE ACTES', '{{sc|The actes}}', 1),
           ('john', 6): lambda x: x.replace('HIS ACTES', '{{sc|His actes}}', 1),
           ('john', 12): lambda x: x.replace('THE 4', '{{sc|The}} 4', 1),
           ('acts', 1): lambda x: x.replace('The 1. part.', '{{sc|The}} 1. part.', 1),
           ('acts', 2): lambda x: x.replace('The 2. part.', '{{sc|The}} 2. part.', 1),
           ('acts', 8): lambda x: x.replace('The 3. part.', '{{sc|The}} 3. part.', 1).replace('THE propagation', '{{sc|The propagation}}', 1),
           ('acts', 10): lambda x: x.replace('The 4. part.', '{{sc|The}} 4. part.', 1).replace('THE propagation', '{{sc|The propagation}}', 1),
           ('acts', 13): lambda x: x.replace('The 5 part.', '{{sc|The}} 5 part.', 1)}

# Annotation titles the print closes with ")" instead of "]" (read on the scans): (book, chapter, annotation index).
PAREN_TITLES = {*[('mark', 2, i) for i in range(6)], *[('mark', 3, i) for i in range(6)], ('mark', 6, 0), ('mark', 6, 5), ('mark', 7, 4), ('mark', 7, 5), ('mark', 9, 0), ('mark', 9, 1), ('mark', 9, 2),
                ('mark', 10, 0), ('mark', 10, 1), ('mark', 10, 2), ('mark', 10, 3), ('mark', 10, 4),
                ('mark', 12, 1), ('mark', 12, 2), ('mark', 12, 3),
                *[('luke', 13, i) for i in range(5)], ('luke', 14, 0),
                ('john', 1, 1), *[('john', 2, i) for i in range(6)], *[('john', 4, i) for i in range(2)],
                *[('john', 5, i) for i in range(4)], *[('john', 6, i) for i in range(5, 16)],
                *[('john', 10, i) for i in range(5)], *[('john', 12, i) for i in range(2)],
                *[('john', 13, i) for i in range(4)], *[('john', 14, i) for i in range(4)],
                ('john', 15, 1), ('john', 15, 3), ('john', 15, 4), ('john', 15, 5),
                *[('john', 16, i) for i in range(2)], *[('john', 17, i) for i in range(3)],
                *[('john', 19, i) for i in range(1, 4)], *[('john', 20, i) for i in range(4)],
                ('philippians', 2, 0), ('philippians', 2, 1), ('philippians', 2, 2), ('philippians', 2, 4),
                ('philippians', 3, 0), ('philippians', 3, 1), ('philippians', 3, 2),
                ('philippians', 4, 0), ('philippians', 4, 1), ('philippians', 4, 2),
                ('colossians', 1, 0),
                *[('colossians', 2, i) for i in range(7)],
                *[('colossians', 3, i) for i in range(2)],
                ('2-john', 1, 0), ('2-john', 1, 1), ('2-john', 1, 3),
                ('jude', 1, 3)}

# Italic annotation notes the print sets in the OUTER margin, beside the side headings,
# though they look like citations: (book, chapter, annotation index, note index), checked
# on the scans. Greek words on page 107 (26:26 τὸν ἄρτον, 26:28 ἐκχυνόμενον); the Greek
# notes on pages 36, 44 and 58 do sit in the inner margin.
# Verse glosses the print sets in the INNER margin, beside the citations, though they carry
# the gloss mark ∷: (book, chapter, verse, note label), checked on the scans. Matt 1:16
# "∷ de qua." sits in the right (inner) margin of page 4 (wiki 32), not the outer.
INNER_NOTES = {('matthew', 1, 16, '1'), ('1-corinthians', 16, 22, '2'),
               ('4-kings', 18, 18, '1')}  # 1609 p. 800 (wiki 820): '∷ or recorder.' in the inner margin (owner 2026-11-29)

# Verse glosses the print marks with * (not ∷) and sets in the INNER margin, beside the
# citations: (book, chapter, verse, note label), checked on the scans. Rendered like a
# starred citation: the note in the inner margin, * in the text. 2 Par 23:5 "the vvekelie
# vvatch." (p. 925, scan 2-paralipomenon-036).
STAR_NOTES = {('2-paralipomenon', 23, 5, '1'),
              ('exodus', 2, 3, '1'),
              ('judith', 10, 3, '1'), ('judith', 10, 5, '1')}  # 1609 p. 1025 (wiki 1045): '* Sanda-lia.', '* Stiped barley.' in the inner margin  # 1609 p. 177: '* bitume', note 'a kind of glevv' in the inner margin (its 'a' is not a margin letter)

OUTER_NOTES = {('matthew', 26, 5, 3), ('matthew', 26, 8, 0), ('john', 2, 3, 1), ('john', 2, 5, 0),
               ('john', 3, 0, 1), ('john', 3, 1, 0), ('john', 3, 1, 2), ('john', 4, 0, 1), ('john', 4, 0, 3),
               ('john', 4, 1, 1), ('john', 4, 1, 2), ('john', 6, 1, 1), ('john', 6, 1, 3), ('john', 6, 1, 5),
               ('john', 6, 2, 0), ('john', 6, 5, 1), ('john', 6, 7, 1), ('john', 6, 12, 0), ('john', 6, 12, 1),
               ('john', 6, 12, 3), ('john', 6, 13, 1), ('john', 6, 15, 1), ('john', 8, 0, 2),
               ('john', 10, 3, 1), ('john', 13, 1, 1), ('john', 20, 0, 1), ('john', 20, 0, 3),
               ('john', 20, 2, 1), ('john', 20, 2, 2), ('john', 20, 3, 2), ('john', 20, 3, 3),
               ('john', 21, 0, 1), ('john', 21, 0, 2), ('john', 21, 0, 4), ('john', 21, 0, 6), ('john', 21, 1, 0)}

# Citations with no * in the print (stored at the verse end) whose margin note the print sets
# beside an earlier word, on an earlier page: (book, chapter, verse) -> word.
# 27:35 'Pſ. 21, 19' beside 'They deuided' (109; the verse ends on 110).
CREND_AT = {('matthew', 27, 35): 24}

# Wiki-only ‖ fixes, checked on the scan: (from word, to word) per verse, None = no bar.
# 23:2 '‖ the chaire' (92); 25:34 has no ‖ in the print, 25:41 has '‖ Get' (101; the
# annotation title '34. Come ye, 41 get ye away' gives only the first).
# These stay out of the data on purpose: the site draws ‖ before each tinted lemma, and
# the lemma spans are right (the titles quote 'Chaire of Moyses' and 'Come ye'). A span
# in 25:41 would tint words whose click opens 25:41's annotations, of which there are none.
# 26:27 '‖ he gaue thankes' (103): the 26:26 'Bleſſed.' annotation covers both verbs;
# 26:75 '‖ he vvept bitterly' (106; the lemma is the title's 'Wept bitterly');
# 28:20 'vvith you ‖ al daies' (113; the title is 'With you al daies').
BARS = {('mark', 1, 12): [(9, 8)], ('mark', 1, 35): [(11, 10)], ('mark', 6, 9): [(8, 11)],
        ('matthew', 1, 25): [(None, 10)],  # the title 'Til, Firſt-borne' gives only the first
        ('matthew', 23, 2): [(3, 2)], ('matthew', 25, 34): [(14, None)], ('matthew', 25, 41): [(None, 14)],
        ('matthew', 26, 27): [(None, 4)], ('matthew', 26, 75): [(24, 23)],
        ('matthew', 28, 20): [(15, 17)]}

# Annotation numbers the print has other than the verse the note belongs to, each checked on the scan
# (2026-12-26). Wiki only: the data keeps the real verse, which the site uses as the anchor.
# (book, chapter, annotation index in the chapter): printed number.
ANN_NUMBERS = {
    ('matthew', 4, 3): '11',  # 10: Him only
    ('luke', 24, 1): '46',  # 47: Penance to be
    ('acts', 8, 8): '27',  # 26: This is deſert
    ('acts', 15, 0): '1',  # 2: Appointed
    ('acts', 15, 10): '37',  # 39: Diſſenſion
    ('1-corinthians', 15, 0): '11',  # 10: vvith me
    ('colossians', 3, 1): '9',  # 10: Doing on
    ('matthew', 11, 4): '18',  # 19: Eating and
    ('romans', 1, 7): '26',  # 24: Hath deliuered
    ('acts', 7, 2): '58',  # 57: They ſtoned
    ('psalms', 21, 2): '18',  # 17: They haue digged
    ('psalms', 31, 1): '1',  # 2: VVhoſe ſinnes
    ('psalms', 33, 1): '14 15',  # 14: Stay thy
}

# Pages the page guard (generate.page_guard) may pass although their body matches a neighbouring
# scan better than their own, each checked on the scan: (book, wiki page): reason.
SHIFT_OK = {}

# Page starts the alignment gets wrong, each checked on the scan: the page's
# first words (normalised as in norm(), joined by spaces).
# '@annhead' / '@chap': the page opens with the ANNOTATIONS or CHAP. heading; '@summary_cont': with the rest of a
# split chapter summary; '~text': with the token whose wikitext contains text (a one-token heading).
PAGE_STARTS = {
    # 1610 Psalms (2026-12-12): the print's foot and head lines as Kraken reads them; not checked on a scan
    ('psalms', 20): 'vnto the end in songves',
    ('psalms', 74): 'this psalme is composed in order',
    ('psalms', 77): '@summary_cont',
    ('psalms', 97): 'a psalme to asaph',
    ('psalms', 104): 'o god save me',
    ('psalms', 161): '~{{verse|chapter=86|verse=1',  # p. 160 ends at the summary; the verse 1 "To" opens 161
    ('psalms', 204): 'ovr lord on thy righthand',
    ('psalms', 251): 'vnto the end a psalme os',
    ('psalms', 256): 'i have cried to thee',  # 141:6 opens the page (scan 2026-12-26); p. 255 has it as catchword
    # 1610 OT Vol. 2 (2026-12-12): the printed catchword (Vision), page-breaks --strict; not yet checked on a crop
    ('ecclesiasticus', 421): 'to him that seareth',
    ('nahum', 856): 'to thee citie os',
    ('3-esdras', 1023): 'then sisennes the',  # p. 1018 ends with the catchword THEN (Kraken)
    ('osee', 811): '@chap',  # p. 810 ends with the summary under the title (Vision on the Commons scan)
    ('ecclesiasticus', 433): '@chap',  # p. 432 ends at 40:32; catchword DEATH → 433 opens ch. 41 "O death" (BOOKS.md 432|433)
    ('isaie', 524): '@chap',  # p. 523 ends at 50:6; catchword HEARE → 524 opens ch. 51 (BOOKS.md 523|524)
    # 1609 OT Vol. 1, whole-volume page-break pass (2026-11-28): Vision OCR of each page image, checked on
    # catchword crops of the scans
    # second round: rh.py page-breaks (the printed catchword), each checked on its crop
    ('leviticus', 301): 'the brest and the',  # the catchword says 'breſt,'; the page opens 'the breſt'
    ('genesis', 53): 'os natvre or now',
    ('genesis', 82): 'to thy mistresse and',
    ('genesis', 99): 'i beseech thee and',
    ('genesis', 101): 'i dranke and she',
    ('genesis', 110): 'os his hvnting saying',
    ('genesis', 111): '@annhead',
    ('genesis', 117): 'os this match and',
    ('genesis', 153): 'heare vs now once',
    ('genesis', 155): 'him die and we',
    ('genesis', 159): 'in the land os',
    ('exodus', 224): 'os salse goddes avovching',
    ('exodus', 255): 'in the third a',
    ('exodus', 256): 'os the lord and',
    ('exodus', 260): 'be pvt into them',
    ('exodus', 264): 'to whom thov swarest',
    ('leviticus', 283): 'to the north besore',
    ('leviticus', 295): 'as ovr lord had',
    ('leviticus', 336): 'to me and wil',
    ('numbers', 366): 'it in a milne',
    ('1-paralipomenon', 864): 'he went ovt to',
    ('1-paralipomenon', 868): 'os the arke continvally',
    ('1-paralipomenon', 886): 'as at this day',
    ('1-paralipomenon', 888): 'os ovr lord by',
    ('2-paralipomenon', 920): 'can anie man resist',
    ('2-esdras', 984): 'to the prayer os',
    ('1-paralipomenon', 841): 'presvme by his private',
    ('3-kings', 735): 'ordinances',
    ('genesis', 23): 'seede os their owne',
    ('genesis', 25): 'remaine withovt their',
    ('genesis', 28): 'apostles time praying',
    ('genesis', 31): 'comanded',
    ('genesis', 32): 'in no wise it',
    ('genesis', 35): 'svbiection',
    ('genesis', 42): 'payres os al sortes',
    ('genesis', 48): 'there nothing thovgh',
    ('genesis', 49): '~Briefe',
    ('genesis', 50): 'propagation',
    ('genesis', 61): '@chap',
    ('genesis', 65): 'children',
    ('genesis', 67): '~continvance',
    ('genesis', 70): 'neighbovres',
    ('genesis', 71): '@chap',
    ('genesis', 78): 'perpetval',
    ('genesis', 83): 'appeareth svssiciently by',
    ('genesis', 84): 'and thy seede aster',
    ('genesis', 91): 'said to the yovnger',
    ('genesis', 95): '@chap',
    ('genesis', 115): 'catholiqve chvrch',
    ('genesis', 124): 'nor bvrie them',
    ('genesis', 139): '@chap',
    ('genesis', 141): '@annhead',
    ('genesis', 144): 'his place to reach',
    ('genesis', 157): 'preserved',
    ('genesis', 158): 'thersore',
    ('genesis', 165): 'mvltitvdes',
    ('genesis', 166): 'mvltiplied',
    ('exodus', 177): 'discrepat qvicqvid',
    ('exodus', 180): 'see he called',
    ('exodus', 181): 'sorth ovt os the',
    ('exodus', 185): 'consirming',
    ('exodus', 192): 'os that evil which',
    ('exodus', 193): 'becometh',
    ('exodus', 194): 'miracvlovs',
    ('exodus', 197): '@chap',
    ('exodus', 208): 'conserence',
    ('exodus', 209): 's cyprian',
    ('exodus', 216): '~continvance',
    ('exodus', 237): 'heaven i have',
    ('exodus', 240): 'notwithstanding',
    ('exodus', 244): 'wil not geve',
    ('exodus', 252): 'gold and thov shalt erect',
    ('exodus', 263): '@summary_cont',
    ('exodus', 280): 'vestimentes',
    ('leviticus', 297): 'external',
    ('leviticus', 299): 'dipping',
    ('leviticus', 304): 'otherwise necessarie',
    ('leviticus', 313): 'tabernacle',
    ('leviticus', 321): 'copvlation',
    ('leviticus', 322): 'and ovr lord spake to moyses',
    ('leviticus', 332): 'i wil geve',
    ('numbers', 343): 'generations',
    ('numbers', 347): 'pertaineth',
    ('deuteronomy', 423): 'inhabite',
    ('deuteronomy', 448): 'whatsoever',
    ('deuteronomy', 457): 'innocent',
    ('deuteronomy', 475): 'sarthest',
    ('deuteronomy', 476): 'thersore',
    ('josue', 505): 'commanded',
    ('josue', 511): 'movntaines',
    ('josue', 524): '@summary_cont',
    ('2-kings', 688): 'absalom',
    ('3-kings', 768): 'speaketh',
    ('3-kings', 775): 'iezrahelite',
    ('1-paralipomenon', 839): 'also and vsal',
    ('1-paralipomenon', 842): 'begat iair',
    ('1-paralipomenon', 844): 'iechonias and sedecias',
    ('1-paralipomenon', 847): 'east qvarter',
    ('1-paralipomenon', 850): 'his sonne achitob',
    ('1-paralipomenon', 855): 'ephraim and manasses',
    ('1-paralipomenon', 857): '@chap',
    ('1-paralipomenon', 858): '@chap',
    ('1-paralipomenon', 859): 'desended',
    ('1-paralipomenon', 877): '@chap',
    ('1-paralipomenon', 883): 'hebronites',
    ('2-paralipomenon', 893): '@chap',
    ('2-paralipomenon', 897): '@chap',
    ('2-paralipomenon', 898): 'by movth thov',
    ('2-paralipomenon', 902): '@summary_cont',
    ('2-paralipomenon', 908): 'and concvbines',
    ('2-paralipomenon', 911): 'thersore abias',
    ('2-paralipomenon', 916): '@summary_cont',
    ('2-esdras', 1007): 'magistrates',
    ('2-esdras', 1008): 'and people',
    ('2-esdras', 991): '@chap', ('2-esdras', 997): '@chap', ('2-esdras', 1002): 'and the princes',
    # Tobias: checked on the page-foot crops (rh.py page-breaks, 2026-11-29)
    ('tobias', 1028): 'li de gloria martyrvm',
    # Judith: checked on the page-foot crops (rh.py page-breaks, 2026-11-29)
    ('job', 1093): 'os innocentes the earth', ('job', 1115): 'i have made a covenant', ('job', 1118): 'waies this thersore is',
    ('job', 1119): 'to me sor the', ('job', 1121): 'excedingly thersore iob in', ('job', 1125): '@chap',
    ('esther', 1062): '@chap', ('esther', 1075): 'heaven thov art lord os al',
    ('judith', 1038): 'and it came to passe when', ('judith', 1043): 'os ovr lord and vttered their', ('judith', 1052): '@chap',
               # 2 Paralipomenon and 1 Esdras: first body line of each page on the Vision OCR of the
               # page image, the foot lines and catchwords on the scan (2026-11-28)
               ('2-paralipomenon', 924): 'and the inhabitantes os iervsalem',
               ('2-paralipomenon', 925): '@chap',
               ('2-paralipomenon', 927): '@summary_cont',
               ('2-paralipomenon', 928): 'they that wrovght did indvstriovsly',
               ('2-paralipomenon', 932): 'rest in the same side',
               ('2-paralipomenon', 934): 'twentie yeares old was achaz',
               ('2-paralipomenon', 936): '@chap',
               ('2-paralipomenon', 939): 'to the hovse os ovr lord in iervsalem',
               ('2-paralipomenon', 940): 'the phase the sovrtenth day os',
               ('2-paralipomenon', 941): 'and when these thinges had',
               ('2-paralipomenon', 946): 'name sor ever and i wil',
               ('2-paralipomenon', 949): 'the man that sent yov to me',
               ('2-paralipomenon', 950): 'and iosias made in iervsalem',
               ('2-paralipomenon', 952): 'os iosias os his mercies',
               ('2-paralipomenon', 953): 'os ovr lord his god',
               ('1-esdras', 967): 'chervb and adon and emer',
               ('1-esdras', 969): '@chap',
               ('1-esdras', 971): 'and there prophecied aggevs',
               ('1-esdras', 978): 'os the priestes and os the levites',
               ('jude', 722): 'sor the body os moyses',
               ('jude', 723): '@annhead',
               ('2-peter', 696): '@annhead',
               ('2-peter', 699): '@chap',
               ('2-peter', 701): 's peter here affirmeth',
               ('matthew', 37): 'salvation bvt it is', ('matthew', 39): 'it is written heretikes',
               ('matthew', 44): 'pvt on is not', ('matthew', 45): 'leade vs not s cypr',
               ('matthew', 57): 'lesser in the kingdom', ('matthew', 58): '@annhead',
               ('matthew', 66): 'avthor os evil tertvl', ('matthew', 69): '@chap', ('matthew', 71): '@annhead',
               ('matthew', 72): 'and there came to', ('matthew', 76): '@chap', ('matthew', 79): 'ones that beleeve in',
               ('matthew', 81): 'nativitie an angel sor', ('matthew', 84): '@chap', ('matthew', 86): 'nations avg de verb',
               ('matthew', 89): 'to lay hands vpon', ('matthew', 92): 'a man not attyred', ('matthew', 96): '@chap',
               ('matthew', 101): 'i sow not gather', ('matthew', 102): '@annhead',
               ('matthew', 107): 'thovgh now not only', ('matthew', 108): '@chap',
               ('matthew', 113): 'wil persvade him and',
               # Transkribus broke the lines of sancta 13/3, which pulls 152's start late
               ('mark', 120): '@annhead', ('mark', 123): '@chap', ('mark', 131): 'he blessed and brake', ('mark', 141): '@chap', ('mark', 144): '@annhead', ('mark', 149): 'shal receiue larger iudgement', ('mark', 151): 'be and vnles the lord', ('mark', 156): '@annhead', ('mark', 159): 'the prophet saying the law',
               ('mark', 152): 'sorraine sovldiars so shal',
               ('john', 246): 'the lambe os god', ('john', 247): 'vs in a sort', ('john', 248): '@chap', ('john', 250): 'to worke miracles',
               ('john', 253): '@chap', ('john', 255): 'have entred into their labovrs', ('john', 257): 'aster these things there was',
               ('john', 261): 'to him there is a boy', ('john', 264): '@annhead', ('john', 266): 'is yov shal see', ('john', 267): 'schismatikes heretikes or apostataes',
               ('john', 270): 'and iesvs went into the', ('john', 273): '@chap', ('john', 276): 'amen amen i say to', ('john', 277): 'os blinde men',
               ('john', 281): 'thersore walked no more', ('john', 286): 'to whom i shal reach',
               ('john', 287): 'directed by the holy ghost', ('john', 289): '@annhead', ('john', 290): 'i am the trve vine',
               ('john', 292): 'these things have i spoken', ('john', 296): '@chap', ('john', 300): 'tooke his garments',
               ('john', 302): 'and the sirst os the', ('john', 304): 'os the qvantitie space', ('john', 306): '@chap',
               ('john', 308): 'is he acknowledge',
               ('colossians', 566): '@annhead', ('colossians', 567): 'sor i wil have yov', ('colossians', 570): '@chap',
               ('1-thessalonians', 577): 'sor the which cavse sorbearing', ('1-thessalonians', 579): '@chap',
               ('2-thessalonians', 589): 'vnqviet among yov neither have',
               ('1-timothy', 596): 'who wil al men', ('1-timothy', 597): '@chap', ('1-timothy', 599): 'epiphanivs hæres',
               ('1-timothy', 606): 'a seniovr rebvke not bvt', ('1-timothy', 611): 'doctrine which is according', ('1-timothy', 612): '@annhead',
               # Luke page breaks verified against 1582 scans/OCR
               ('luke', 166): '@annhead', ('luke', 173): '@annhead',
               # 185 ends "forgi-", 186 opens "uen thee" (norm folds f→s, u→v)
               ('luke', 186): 'sorgiven thee',
               ('luke', 197): '@annhead',
               ('luke', 200): 'bright candel it shal lighten', ('luke', 201): '@annhead',
               ('luke', 204): 'shal appoint his portion with',
               ('luke', 216): 'and he said to his',
               ('luke', 235): '@chap',
               # Acts page breaks verified against 1582 scans (2026-11-27)
               ('acts', 319): '@annhead',
               ('acts', 321): '@chap',
               ('acts', 329): '@chap',
               ('acts', 333): 'also os the priests obeied',
               # 337 ends with the annotations at "Pariſ."; 338 opens with CHAP. VIII
               ('acts', 338): '@chap',
               ('acts', 355): 'and there were in the',
               ('acts', 356): 'and pavl rising vp and',
               ('acts', 358): '@annhead',
               ('acts', 370): '@chap',
               ('acts', 398): 'an angel s pavl had',
               ('acts', 401): 'concerning this sect the heretikes',
               ('romans', 419): '@chap',
               ('romans', 425): '@annhead',
               ('romans', 434): 'collest two malesactors being',
               ('romans', 447): '@chap',
               ('1-corinthians', 455): '@annhead',
               ('1-corinthians', 460): 'so let a man esteeme',
               ('1-corinthians', 465): 'and concerning the things whereos',
               ('1-corinthians', 469): '@chap',
               ('1-corinthians', 472): '@annhead',
               ('1-corinthians', 488): '@annhead',
               ('1-corinthians', 492): '@chap',
               ('1-corinthians', 495): '@chap',
               ('2-corinthians', 508): 'commend not ovr selves againe',
               ('2-corinthians', 512): '@chap',
               ('2-corinthians', 519): '@chap',
               ('galatians', 528): 'it trve no more then',
               ('galatians', 534): '@annhead',
               ('ephesians', 545): '@chap',
               ('ephesians', 549): 'be ye thersore solowers os',
               ('philippians', 562): 'al yovr c minnerc lacke',
               ('philemon', 630): 'his epistles to the',
               ('hebrews', 634): '@summary',
               ('hebrews', 642): 'interpretation the king os ivstice',
               ('hebrews', 645): 'lastly it soloweth os this',
               ('hebrews', 647): 'bvt the svmme concerning those',
               ('hebrews', 658): 'it is horrible let al',
               ('hebrews', 662): '@chap',
               ('hebrews', 665): 'and benesicence avd commvnication do',
               ('james', 671): 'is this to visite pvpilles',
               ('james', 672): 'my brethren have not the',
               ('james', 677): 'srom whence are warres',
               ('james', 678): '@annhead',
               ('james', 679): 'no that yov sall not',
               ('1-peter', 685): '@summary',
               ('1-peter', 686): 'as having the sreedom sor',
               ('1-peter', 689): '@annhead',
               ('1-peter', 690): '@chap',
               ('1-john', 705): 'my litle children these things',
               ('1-john', 710): '@annhead',
               ('1-john', 712): '@annhead',
               # 1609 Douai OT Vol. 1 — Genesis (verified against A11777.xml <pb>)
               ('genesis', 39): '@annhead',
               ('genesis', 56): '@chap',
               ('genesis', 58): '@chap',
               ('genesis', 74): '@chap',
               ('genesis', 85): '@annhead',
               ('genesis', 89): 'and the two angels',
               ('genesis', 127): '@chap',
               ('genesis', 132): '@annhead',
               ('genesis', 138): '@annhead',
               ('genesis', 154): '@annhead',
               # 1609 Douai OT Vol. 1 — Exodus (verified against A11777.xml <pb>)
               ('exodus', 179): '@annhead',
               ('exodus', 189): '@chap',
               ('exodus', 212): '@chap',
               ('exodus', 232): '@chap',
               ('exodus', 236): 'and ovr lord spake al',
               ('exodus', 243): 'is any man steale an',
               ('exodus', 248): '@annhead',
               ('exodus', 266): '@chap',
               ('exodus', 270): '@chap',
               # 1609 Douai OT Vol. 1 — Leviticus (verified against A11777.xml <pb>)
               ('leviticus', 285): '@chap',
               ('leviticus', 286): '@chap',
               # 1609 Douai OT Vol. 1 — Numbers (verified against A11777.xml <pb> & Vision OCR)
               ('numbers', 344): '@chap',
               ('numbers', 353): 'malediction and an example os',
               ('numbers', 354): 'and ovr lord spake vnto',
               ('numbers', 356): '@chap',
               ('numbers', 359): 'day the prince os the',
               ('numbers', 362): 'ægypt the sirst moneth saying',
               ('numbers', 367): 'is the hand os the',
               ('numbers', 369): 'and the people marched srom',
               ('numbers', 370): 'caried a clvster and the',
               ('numbers', 380): '@annhead',
               ('numbers', 385): 'the rodde there came sorth',
               ('numbers', 386): 'did as ovr lord had',
               ('numbers', 388): 'devovred ar os the moabites',
               ('numbers', 391): '@chap',
               ('numbers', 392): 'retvrne to balac and thvs',
               ('numbers', 399): '@chap',
               ('numbers', 402): 'two everie lambe the tenth',
               ('numbers', 403): 'os slowre tempered with oile',
               ('numbers', 408): 'os the hoste were come',
               ('numbers', 409): 'coastes which ovr lord gave',
               ('numbers', 413): '@annhead',
               # 1609 Douai OT Vol. 1 — Deuteronomy (verified against A11777.xml <pb> & scans)
               ('deuteronomy', 421): 'tabernacles and said ovr lord',
               ('deuteronomy', 434): 'al the daies os ovr',
               ('deuteronomy', 436): '@chap',
               ('deuteronomy', 439): 'pray and yovr sinne that',
               ('deuteronomy', 452): '@chap',
               ('deuteronomy', 468): 'when the sirst brother dying',
               ('deuteronomy', 473): 'thy hand the srvites os',
               ('deuteronomy', 488): '@chap',
               # 1609 Douai OT Vol. 1 — Josue (verified against A11777.xml <pb> & scans)
               ('josue', 493): 'os the doore os thy',
               ('josue', 496): '@chap',
               ('josue', 497): 'marched throvgh the plaine and',
               ('josue', 499): '@chap',
               ('josue', 501): '@chap',
               ('josue', 517): '@chap',
               ('josue', 520): 'sea bvt machmethath looketh to',
               ('josue', 522): '@chap',
               ('josue', 526): 'an end os dividing the',
               ('josue', 528): 'to caleb the sonne os',
               ('josue', 532): '@chap',
               # 1609 Douai OT Vol. 1 — Judges (verified against A11777.xml <pb> & scans)
               ('judges', 539): 'inhabitantes os cetron naalol',
               ('judges', 540): 'he had done with israel',
               ('judges', 541): '@chap',
               ('judges', 543): '@chap',
               ('judges', 544): 'to the torrent cison',
               ('judges', 547): '@chap',
               ('judges', 548): 'to ward him and',
               ('judges', 550): 'in the valley on the',
               ('judges', 551): 'into the campe os madian',
               ('judges', 552): '@chap',
               ('judges', 558): 'and approching to the doore',
               ('judges', 560): '@chap',
               ('judges', 561): 'to the king os ammon',
               ('judges', 566): 'my name which is merveilovs',
               ('judges', 579): '@chap',
               ('judges', 581): 'as once and twise they',
               # 1609 Douai OT Vol. 1 — Ruth (verified against A11777.xml <pb> & scans)
               ('ruth', 589): 'sels downe and lie there',
               ('ruth', 590): '@summary_cont',
               # 1609 Douai OT Vol. 1 — 1 Kings (verified against A11777.xml <pb> & scans)
               ('1-kings', 598): '@chap',
               ('1-kings', 602): 'in their secrete partes',
               ('1-kings', 605): 'the men os israel issving',
               ('1-kings', 608): '@chap',
               ('1-kings', 620): 'os israel and he answered',
               ('1-kings', 621): '@chap',
               ('1-kings', 625): '@annhead',
               ('1-kings', 627): 'wil geve him his davghter',
               ('1-kings', 630): 'and to me they have geven',
               ('1-kings', 642): 'his men with wordes and permitted',
               ('1-kings', 643): '@chap',
               ('1-kings', 649): 'set vpon to day david answered',
               ('1-kings', 652): 'is it had bene an illvsion',
               ('1-kings', 656): 'vpon it which when his esqvier',
               # 1609 Douai OT Vol. 1 — 2 Kings (verified against A11777.xml <pb> & scans)
               ('2-kings', 659): 'thheresore aster these thinges david',
               ('2-kings', 661): 'him in the sepvlchre os',
               ('2-kings', 664): 'os the sonnes os beniamin',
               ('2-kings', 676): 'os his cvppe and sleping',
               ('2-kings', 678): '@chap',
               ('2-kings', 683): 'in his hovse sayd why',
               ('2-kings', 700): 'movntaynes were strycken and shaken',
               ('2-kings', 701): 'and the poore people thov',
               # 1609 Douai OT Vol. 1 — 3 Kings (verified against A11777.xml <pb> & scans)
               ('3-kings', 713): 'better then him sels and slew',
               ('3-kings', 714): '@summary_cont',
               ('3-kings', 716): '@chap',
               ('3-kings', 721): 'ovt os the wal and coming',
               ('3-kings', 726): 'soote stoole as holie sathers',
               ('3-kings', 727): 'his sonne king salomon bvilded',
               ('3-kings', 728): 'day os the seventh moneth',
               ('3-kings', 736): 'gentiles os al',
               ('3-kings', 743): 'sathers is the heaven shal',
               ('3-kings', 757): 'man os god that was disobedient',
               ('3-kings', 759): 'os ieroboam arose and departed',
               ('3-kings', 760): '@summary_cont',
               ('3-kings', 761): 'side the king os ivda asa',
               ('3-kings', 762): 'that he wrovght are not these',
               ('3-kings', 769): 'is nothing and againe he said',
               ('3-kings', 770): 'sor ovr lord the god os',
               ('3-kings', 771): '@chap',
               ('3-kings', 779): 'in samaria and washed his',
               # 1609 Douai OT Vol. 1 — 4 Kings (verified against A11777.xml <pb> & scans)
               ('4-kings', 783): 'solowed them who also stood',
               ('4-kings', 786): 'destroyed the cities everie',
               ('4-kings', 791): 'he said wel my maister',
               ('4-kings', 795): '@chap',
               ('4-kings', 797): 'and elisevs spake to the',
               ('4-kings', 798): 'srom elisevs came to his',
               ('4-kings', 799): '@chap',
               ('4-kings', 802): 'and achab had seventie sonnes',
               ('4-kings', 803): 'beside the cabbin two and',
               ('4-kings', 805): 'os yov goe in on',
               ('4-kings', 807): 'kinges scribe and the high',
               ('4-kings', 808): '@summary_cont',
               ('4-kings', 810): 'in the second yeare os',
               ('4-kings', 812): '@summary_cont',
               ('4-kings', 818): 'al the sinnes os ieroboam',
               ('4-kings', 825): '@chap',
               ('4-kings', 830): 'heard it sayth ovr lord',
               ('4-kings', 833): 'he reigned three monethes',
               ('4-kings', 835): '@chap',
               ('4-kings', 837): 'it came to passe in'}

# Catchwords before a heading that the OCR garbles, checked on the scan.
# The book's last page has no next token: its catchword (the next book's first word) goes here too.
CATCHWORDS = {
    # 1610 OT Vol. 2: Vision reads CHAF. on the Commons scan of p. 810 (Kraken: the page ends under the summary)
    ('osee', 810): 'CHAP.',
    ('ezechiel', 748): 'the',  # Vision misreads the catchword as 'chapters.' (p. 749 opens 'the true ſenſe')
    ('2-machabees', 987): 'gliſh',  # En-gliſh (SPLIT_WORDS)
    # 1609 OT Vol. 1, whole-volume page-break pass (2026-11-28): Vision OCR of each page image, checked on
    # catchword crops of the scans
    ('1-paralipomenon', 840): 'ſume',
    ('tobias', 1027): "''li. de''",
    ('tobias', 1009): '',  # p. 989 has no catchword, only the signature Dddddd 3
    ('tobias', 1030): "''diuers''",
    ('esther', 1061): 'CHAP.', ('esther', 1074): 'heauen.',
    ('esther', 1079): "''to good''", ('job', 1080): 'THE',
    ('job', 1092): 'of inno-', ('job', 1107): 'me as', ('job', 1114): 'I haue', ('job', 1117): 'waies.', ('job', 1118): 'to me:',
    ('job', 1120): 'cedingly.', ('job', 1124): 'CHAP.',
    ('job', 1130): "''preſeuering''", ('job', 1131): "''knowlege''",  # 1130: the print's catchword misprint (p. 1111 opens 'perſeuering')
    ('judith', 1055): "''which''", ('judith', 1037): 'AND', ('judith', 1042): 'of our', ('judith', 1051): 'CHAP.', ('judith', 1052): 'culiar', ('judith', 1054): 'ding',
    ('genesis', 38): 'ANNO', ('genesis', 110): 'ANNO-', ('leviticus', 300): 'breſt,', ('exodus', 178): 'ANNO-', ('3-kings', 734): "''ces prouided''",
    ('genesis', 30): 'manded',
    ('genesis', 34): 'iection',
    ('genesis', 49): 'gation',
    ('genesis', 64): 'dren.',
    ('genesis', 69): 'boures,',
    ('genesis', 77): 'tual,',
    ('genesis', 156): 'ſerued',
    ('genesis', 157): 'fore',
    ('genesis', 164): 'titudes',
    ('genesis', 165): 'plied:',
    ('exodus', 184): 'ming',
    ('exodus', 192): 'cometh',
    ('exodus', 193): 'raculous',
    ('exodus', 207): 'ference',
    ('exodus', 239): 'ſtanding',
    ('exodus', 262): "14. ''VVher-''",
    ('exodus', 279): 'mentes,',
    ('leviticus', 296): 'ternal',
    ('leviticus', 298): 'ping',
    ('leviticus', 312): 'nacle',
    ('leviticus', 320): 'pulation,',
    ('leviticus', 321): 'ſinnes',
    ('numbers', 342): 'rations',
    ('numbers', 346): 'taineth',
    ('deuteronomy', 422): 'bite',
    ('deuteronomy', 447): 'ſoeuer',
    ('deuteronomy', 456): 'cent',
    ('deuteronomy', 474): 'theſt',
    ('deuteronomy', 475): 'fore',
    ('josue', 504): 'manded',
    ('josue', 510): 'taines',
    ('josue', 523): "''in like''",
    ('2-kings', 687): 'lom:',
    ('3-kings', 767): 'keth,',
    ('3-kings', 774): 'lite.',
    ('1-paralipomenon', 858): 'ded',
    ('1-paralipomenon', 882): 'nites',
    ('2-paralipomenon', 901): "14. ''Diſ-''",
    ('2-paralipomenon', 915): "''rie.'' 14.",
    ('2-esdras', 1006): 'ſtrates,',
    ('2-paralipomenon', 924): 'CHAP.', ('2-paralipomenon', 926): "''yeares''",
              ('1-esdras', 964): 'lettes', ('1-esdras', 966): 'rub,', ('1-esdras', 968): 'CHAP.',
              ('1-esdras', 972): 'ment', ('1-esdras', 979): 'nations',
              ('judges', 547): 'toward', ('2-esdras', 996): 'CHAP.', ('1-esdras', 982): 'THE', ('1-esdras', 955): "3. ''Reg.''", ('1-esdras', 956): 'mentes:', ('1-esdras', 958): 'Contrari-', ('1-esdras', 959): 'heauen', ('1-esdras', 961): 'red,',
              ('1-esdras', 962): 'admonished',
              ('john', 242): 'ſion', ('john', 243): 'THE', ('john', 245): 'the', ('john', 247): 'CHAP. II.', ('john', 249): 'to',
              ('john', 251): 'led.', ('john', 252): 'CHAP.', ('john', 253): 'band.', ('john', 254): 'haue', ('john', 256): 'AFTER', ('john', 259): 'that', ('john', 260): 'to',
              ('john', 263): 'ANNOT.', ('john', 264): 'nedly', ('john', 265): "''62. If''", ('john', 266): 'Schiſma-', ('john', 267): 'ueiled.', ('john', 269): 'AND', ('john', 270): '† Againe', ('john', 271): 'God',
              ('john', 272): 'CHAP.', ('john', 275): 'Amen,', ('john', 276): 'of', ('john', 277): "''1. Climeth''", ('john', 280): 'therfore',
              ('john', 284): 'per', ('john', 286): 'directed', ('john', 288): 'ANNOT.', ('john', 289): 'I AM', ('john', 291): 'Theſe',
              ('john', 293): "''13. The''", ('john', 294): '† I', ('john', 295): 'CHAP.', ('john', 297): '† {{sc|Iesvs}}',
              ('john', 301): 'AND', ('john', 305): 'CHAP.', ('john', 307): '(if', ('john', 308): 'THE',
              ('matthew', 75): 'Chap.', ('matthew', 95): 'Cha. XXIIII.', ('matthew', 101): 'ANNOT-',
              ('matthew', 107): 'Chap. XXVII.', ('matthew', 113): 'THE',
              ('mark', 114): 'THE', ('mark', 115): 'ſert.', ('mark', 119): 'ANNOT.', ('mark', 122): 'Chap. IIII.', ('mark', 127): 'vvith', ('mark', 129): 'rodias',
              ('mark', 130): 'he', ('mark', 140): 'Chap. X.', ('mark', 143): 'ANNOT', ('mark', 149): 'And', ('mark', 152): 'ring', ('mark', 155): 'ANNOT.', ('mark', 160): 'THE',
              ('luke', 161): 'THE', ('luke', 165): 'ANNOT.', ('luke', 166): "''36. Eliſabeth''", ('luke', 172): 'ANNOT.',
              ('luke', 178): "''24. The''", ('luke', 185): 'uen', ('luke', 189): 'incon-',
              ('luke', 196): 'ANNOT.', ('luke', 200): 'ANNOT.',
              ('luke', 204): "''11. Be''", ('luke', 241): 'THE',
              ('matthew', 63): 'ga-',
              ('acts', 316): 'THE', ('acts', 334): 'fa-', ('acts', 336): 'cute', ('acts', 337): 'CHAP.', ('acts', 357): 'ANNOT.', ('acts', 401): 'THE', ('romans', 407): 'Gal. 4.', ('romans', 409): 'THE', ('romans', 410): '† For', ('romans', 418): 'CHAP.', ('romans', 424): 'ANNOT.', ('romans', 451): 'THE',
              ('1-corinthians', 452): 'THE', ('1-corinthians', 454): 'ANNOT.', ('1-corinthians', 471): 'ANNOT.', ('1-corinthians', 487): 'ANNOT.', ('1-corinthians', 496): 'THE',
              ('2-corinthians', 521): 'THE',
              ('galatians', 522): 'THE', ('galatians', 533): 'ANNOT.', ('galatians', 539): 'THE',
              ('ephesians', 540): 'THE', ('ephesians', 552): 'THE',
              ('philippians', 553): 'THE', ('philippians', 554): 'ſo', ('philippians', 555): "''1. Bi{{ls}}hop.''",
              ('philippians', 560): 'Therfore', ('philippians', 562): 'THE',
              ('colossians', 563): 'THE', ('colossians', 565): 'ANNOT.', ('colossians', 566): 'FOR',
              ('colossians', 568): 'deceitfully', ('colossians', 569): 'CHAP.', ('colossians', 572): 'THE',
              ('1-thessalonians', 573): 'THE', ('1-thessalonians', 574): 'he',
              ('1-thessalonians', 575): 'are', ('1-thessalonians', 576): 'FOR',
              ('1-thessalonians', 577): 'uen', ('1-thessalonians', 578): 'CHAP.',
              ('1-thessalonians', 579): 'that', ('1-thessalonians', 580): 'THE',
              ('2-thessalonians', 581): 'concerning', ('2-thessalonians', 582): 'lying:',
              ('2-thessalonians', 583): 'magnus.', ('2-thessalonians', 584): 'the',
              ('2-thessalonians', 585): 'worship', ('2-thessalonians', 586): '9. In',
              ('2-thessalonians', 587): 'that', ('2-thessalonians', 588): 'vnquiet',
              ('2-thessalonians', 589): 'Religious', ('2-thessalonians', 590): 'THE',
              ('1-timothy', 591): 'THE', ('1-timothy', 595): "''4. Vvho''", ('1-timothy', 596): 'CHAP.',
              ('1-timothy', 598): 'Epipha-',
              ('1-timothy', 600): 'apprehen{{ls}}ion', ('1-timothy', 601): 'exerci{{ls}}e',
              ('1-timothy', 603): "''5. Sanctified.''", ('1-timothy', 605): 'A Seniour',
              ('1-timothy', 607): 'Apo{{ls}}tle', ('1-timothy', 608): "''{{ls}}entence''",
              ('1-timothy', 610): 'ctrine', ('1-timothy', 611): 'ANNOT.',
              ('1-timothy', 612): "''effect,''", ('1-timothy', 613): 'THE',
              ('2-timothy', 614): 'of',
              ('2-timothy', 615): 'ſtian',
              ('2-timothy', 616): 'Contend',
              ('2-timothy', 617): 'among',
              ('2-timothy', 618): 'ſinnes,',
              ('2-timothy', 619): 'ſaluation,',
              ('2-timothy', 620): 'iudge:',
              ('2-timothy', 621): 'Hovv.',
              ('2-timothy', 622): 'THE',
              ('titus', 623): 'muſt',
              ('titus', 624): 'Iohn',
              ('titus', 625): 'good',
              ('titus', 626): 'thee:',
              ('titus', 627): 'PAVL',
              ('philemon', 628): 'vvilt',
              ('philemon', 629): 'his',
              ('philemon', 630): 'THE',
              ('hebrews', 667): 'THE',
              ('james', 668): 'THE', ('james', 677): 'ANNOT.',
              ('james', 681): 'THE',
              ('1-peter', 682): 'THE',
              ('1-peter', 694): 'made',
              ('2-peter', 695): 'ANNOT.',
              ('2-peter', 696): 'bers',
              ('2-peter', 697): 'abominable',
              ('2-peter', 698): 'CHAP.',
              ('2-peter', 699): 'cording',
              ('2-peter', 700): 'S. Peter',
              ('2-peter', 701): 'THE',
              ('1-john', 702): 'THE', ('1-john', 709): 'ANNOT.', ('1-john', 711): 'ANNOT.',
              ('1-john', 716): '† I vvas',
              ('2-john', 717): 'cated.',
              ('2-john', 718): 'of',
              ('3-john', 719): 'THE',
              ('jude', 720): 'THE',
              ('jude', 721): 'for',
              ('jude', 722): 'ANNOT.',
              ('jude', 723): 'THE',
              ('apocalypse', 724): 'comming',
              ('apocalypse', 725): 'THE', ('apocalypse', 764): 'repre-', ('apocalypse', 770): 'chryſo-',
              # printed catchwords longer than the first word of the next page, read on the scan
              ('matthew', 38): "''6. It is''", ('matthew', 44): "''13. Leade vs not:''", ('matthew', 91): "''11. A man''", ('matthew', 94): "''3. What''",
              # clean catchwords at corrected page breaks (2026-11-27)
              ('acts', 320): 'CHAP.', ('acts', 369): 'CHAP.',
              ('romans', 433): 'Tvvo',
              ('1-corinthians', 468): 'CHAP.',
              ('2-corinthians', 507): 'mend', ('2-corinthians', 511): 'CHAP.',
              ('hebrews', 633): "''By''", ('hebrews', 641): 'terpretation,',
              ('1-peter', 684): "''Novv''", ('1-peter', 688): 'ANNOT.', ('1-peter', 689): 'CHAP.',
              # 1609 Douai OT Vol. 1
              ('deuteronomy', 418): 'THE',
              ('josue', 495): 'CHAP.', ('josue', 498): 'CHAP.', ('josue', 516): 'CHAP.',
              ('josue', 521): 'CHAP.', ('josue', 531): 'CHAP.',
              ('judges', 536): 'THE', ('judges', 540): 'CHAP.', ('judges', 542): '',
              ('judges', 546): 'CHAP.', ('judges', 551): 'CHAP.', ('judges', 559): 'CHAP.',
              ('judges', 578): 'CHAP.', ('judges', 584): 'THE',
              ('ruth', 589): "''{{ls}}onne,''", ('ruth', 591): 'Prieſthood',
              ('1-kings', 592): '', ('1-kings', 597): 'CHAP.', ('1-kings', 607): 'CHAP.',
              ('1-kings', 608): 'diatly', ('1-kings', 620): 'CHAP.', ('1-kings', 624): '',
              ('1-kings', 642): 'CHAP.', ('1-kings', 656): '',
              ('2-kings', 677): 'CHAP.', ('2-kings', 700): '† And', ('2-kings', 706): 'THE',
              ('3-kings', 713): "''to gouerne''", ('3-kings', 715): 'CHAP.',
              ('3-kings', 758): 'of Ieroboam', ('3-kings', 759): "''warres''",
              ('3-kings', 768): 'is nothing.', ('3-kings', 770): 'CHAP.',
              ('3-kings', 778): 'in Samaria,', ('3-kings', 779): 'THE',
              ('4-kings', 780): 'an Angel', ('4-kings', 790): 'he ſayd:',
              ('4-kings', 794): 'CAHP.', ('4-kings', 798): 'CHAP.',
              ('4-kings', 802): 'ſide', ('4-kings', 804): 'of you',
              ('4-kings', 807): "''earth,''", ('4-kings', 809): 'AND',
              ('4-kings', 811): "''killeth''", ('4-kings', 817): 'al the',
              ('4-kings', 820): 'of Ægypt', ('4-kings', 824): 'CHAP.',
              ('4-kings', 825): '† And', ('4-kings', 829): 'heard it,',
              ('4-kings', 832): 'he reigned', ('4-kings', 834): 'CHAP.',
              ('4-kings', 836): 'it came', ('4-kings', 837): ''}

# Words the print hyphenates across a page break: wiki page -> (first part, rest, whole word).
# Rendered {{hws|de|de{{ls}}ert.|title=desert.}} at the page end and {{hwe|{{ls}}ert.|de{{ls}}ert.}} at the next page's start.
# Do NOT include a trailing '-' in first part: {{hws}} appends the hyphen automatically in Page: space.
SPLIT_WORDS = {
    # 1609 OT Vol. 1, whole-volume page-break pass (2026-11-28): Vision OCR of each page image, checked on
    # catchword crops of the scans
    ('1-paralipomenon', 840): ('pre', 'ſume', 'preſume'),
    ('job', 1131): ('ac', 'knowlege', 'acknowlege'), ('job', 1120): ('ex', 'cedingly', 'excedingly'),
    ('judith', 1052): ('pe', 'culiar', 'peculiar'), ('judith', 1054): ('proui', 'ding', 'prouiding'),
    ('3-kings', 734): ('Ordinan', 'ces', 'Ordinances'),
    ('2-machabees', 987): ('En', 'gliſh', 'Engliſh'),  # 1610 OT Vol. 2: XML En-gliſh, Kraken gliſh on 988
    ('genesis', 30): ('cō', 'manded', 'cōmanded'),
    ('genesis', 34): ('ſub', 'iection', 'ſubiection'),
    ('genesis', 49): ('propa', 'gation', 'propagation'),
    ('genesis', 64): ('chil', 'dren.', 'children.'),
    ('genesis', 69): ('neigh', 'boures,', 'neighboures,'),
    ('genesis', 77): ('perpe', 'tual,', 'perpetual,'),
    ('genesis', 156): ('pre', 'ſerued', 'preſerued'),
    ('genesis', 157): ('Ther', 'fore', 'Therfore'),
    ('genesis', 164): ('mul', 'titudes', 'multitudes'),
    ('genesis', 165): ('multi', 'plied:', 'multiplied:'),
    ('exodus', 184): ('confir', 'ming', 'confirming'),
    ('exodus', 192): ('be', 'cometh', 'becometh'),
    ('exodus', 193): ('mi', 'raculous', 'miraculous'),
    ('exodus', 207): ('con', 'ference', 'conference'),
    ('exodus', 239): ('notwith', 'ſtanding', 'notwithſtanding'),
    ('exodus', 279): ('veſti', 'mentes,', 'veſtimentes,'),
    ('leviticus', 296): ('ex', 'ternal', 'external'),
    ('leviticus', 298): ('dip', 'ping', 'dipping'),
    ('leviticus', 312): ('taber', 'nacle', 'tabernacle'),
    ('leviticus', 320): ('co', 'pulation,', 'copulation,'),
    ('numbers', 342): ('gene', 'rations', 'generations'),
    ('numbers', 346): ('per', 'taineth', 'pertaineth'),
    ('deuteronomy', 422): ('inha', 'bite', 'inhabite'),
    ('deuteronomy', 447): ('what', 'ſoeuer', 'whatſoeuer'),
    ('deuteronomy', 456): ('inno', 'cent', 'innocent'),
    ('deuteronomy', 474): ('far', 'theſt', 'fartheſt'),
    ('deuteronomy', 475): ('ther', 'fore', 'therfore'),
    ('josue', 504): ('com', 'manded', 'commanded'),
    ('josue', 510): ('moun', 'taines', 'mountaines'),
    ('2-kings', 687): ('Abſa', 'lom:', 'Abſalom:'),
    ('3-kings', 767): ('ſpea', 'keth,', 'ſpeaketh,'),
    ('3-kings', 774): ('Iezrahe', 'lite.', 'Iezrahelite.'),
    ('1-paralipomenon', 858): ('defen', 'ded', 'defended'),
    ('1-paralipomenon', 882): ('Hebro', 'nites', 'Hebronites'),
    ('2-esdras', 1006): ('magi', 'ſtrates,', 'magiſtrates,'),
    ('2-john', 717): ('excommuni', 'cated', 'excommunicated'),
               ('2-peter', 696): ('num', 'bers', 'numbers'),
               ('2-peter', 699): ('ac', 'cording', 'according'),
               ('2-timothy', 615): ('Chri', 'ſtian', 'Chriſtian'),
               ('1-timothy', 610): ('do', 'ctrine', 'doctrine'),
               ('1-thessalonians', 577): ('gi', 'uen', 'giuen'),
               ('mark', 115): ('de', 'ſert.', 'deſert.'), ('mark', 127): ('forth', 'with', 'forthwith'),
               ('mark', 129): ('He', 'rodias', 'Herodias'), ('mark', 152): ('hea', 'ring', 'hearing'),
               ('john', 251): ('fil', 'led.', 'filled.'), ('john', 253): ('huſ', 'band.', 'huſband.'),
               ('john', 264): ('vnlear', 'nedly', 'vnlearnedly'), ('john', 266): ('Schiſma', 'tikes,', 'Schiſmatikes,'),
               ('john', 267): ('mar', 'ueiled,', 'marueiled,'), ('john', 284): ('ſup', 'per,', 'ſupper,'),
               # 336 ends "perſe-", 337 opens "cute?" (Tesseract/Vision read "perfe-"/"cute")
               ('acts', 336): ('perſe', 'cute?', 'perſecute?'),
               # 185 ends "forgi-", 186 opens "uen"; 598 ends "Epipha-", 599 opens "nius"
               ('luke', 185): ('forgi', 'uen', 'forgiuen'),
               ('1-timothy', 598): ('Epipha', 'nius', 'Epiphanius'),
               # 507 ends "com-", 508 opens "mend"; 641 ends "in-", 642 opens "terpretation,"
               ('2-corinthians', 507): ('com', 'mend', 'commend'),
               ('hebrews', 641): ('in', 'terpretation,', 'interpretation,'),
               # 1609 Douai OT Vol. 1 — 1 Kings: 608 ends "imme-", 609 opens "diatly"
               ('1-kings', 608): ('imme', 'diatly', 'immediatly'),
               # 1609 Douai OT Vol. 1 — 4 Kings: 802 ends "be-", 803 opens "ſide"
               ('4-kings', 802): ('be', 'ſide', 'beſide'),
               # 1609 Douai OT Vol. 1 — 1 Esdras: 964 "gob-|lettes", 966 "Che-|rub,", 972 "cōmand-|ment", 979 "abomi-|nations."
               ('1-esdras', 964): ('gob', 'lettes', 'goblettes'),
               ('1-esdras', 966): ('Che', 'rub,', 'Cherub,'),
               ('1-esdras', 972): ('cōmand', 'ment', 'cōmandment'),
               ('1-esdras', 979): ('abomi', 'nations.', 'abominations.')}

# Paragraph starts the OCR misses, each checked on the scan (wiki page in brackets):
# beside a drop cap (31, 39, 56), on a page the OCR splits into two blocks (45), 10:40 (55),
# half indents inside a verse (12:39 'The vvicked' 60, 13:3 'Behold' 62), 13:19 (63),
# 13:47 (65; the OCR gives its indent to 13:45, which opens with the same words), 14:34 (68),
# 21:33 (88), 22:15 (90; the OCR gives its indent to 22:16), 23:16 (93) and 24:15 (96).
MANUAL_PARAS = {('matthew', 1): [[2, 0]], ('matthew', 5): [[3, 0]], ('matthew', 7): [[6, 0], [7, 0]],
                ('matthew', 10): [[40, 0]], ('matthew', 11): [[2, 0]], ('matthew', 12): [[39, 6]],
                ('matthew', 13): [[3, 10], [19, 0], [47, 0]], ('matthew', 14): [[34, 0]],
                ('matthew', 21): [[33, 0]], ('matthew', 22): [[15, 0]], ('matthew', 23): [[16, 0]],
                ('matthew', 24): [[15, 0]], ('mark', 4): [[3, 3]], ('mark', 5): [[35, 0]],
                ('mark', 8): [[22, 0]], ('mark', 9): [[38, 0]], ('mark', 11): [[15, 5]],
                ('mark', 12): [[13, 0], [35, 0], [41, 0]], ('mark', 13): [[32, 0]], ('mark', 15): [[33, 0]]}

# 1609 canticles: the print sets every verse on its own indented line, which the ink indent
# detector reads unreliably (2026-11-30, every page checked on the scans). Deut 32:1-43 (the song
# ends at 43; 44 on is prose), Judges 5:1-32, 1 Kings 2:1-9 (10 runs on mid-line, 11 is prose),
# 2 Kings 22:3-51 plus 22:2 'Our Lord is my rocke' (word 3; 'And he ſayd:' runs on after 'Saul.').
MANUAL_PARAS.update({
    ('deuteronomy', 32): [[v, 0] for v in range(1, 44)],
    ('judges', 5): [[v, 0] for v in range(1, 33)],
    ('1-kings', 2): [[v, 0] for v in range(1, 10)],
    ('2-kings', 22): [[2, 3]] + [[v, 0] for v in range(3, 52)],
})

# 1610 Canticle of Canticles: every verse is set on its own indented line, as the 1609 canticles
MANUAL_PARAS.update({('canticle-of-canticles', c): [[v, 0] for v in range(1, n + 1)]
                     for c, n in {1: 16, 2: 17, 3: 11, 4: 16, 5: 17, 6: 12, 7: 13, 8: 14}.items()})

# Paragraph starts the OCR reports where the scan has none: 13:45 (64), 19:5 and 19:8 (81),
# 22:16 (90, mid-line) are flush left; 26:2 (mid-line) and 26:3 (102) sit beside the drop cap.
NO_PARAS = {('matthew', 13): [[45, 0]], ('matthew', 19): [[5, 0], [8, 0]], ('matthew', 22): [[16, 0]],
            ('matthew', 26): [[2, 0], [3, 0]], ('mark', 4): [[3, 0]], ('mark', 6): [[50, 7]],
            ('mark', 7): [[26, 0], [27, 0]], ('mark', 9): [[3, 0]], ('mark', 13): [[33, 0]], ('mark', 15): [[36, 0]],
            ('ruth', 4): [[22, 0]]}

# Paragraph audit 2026-12-10: the OCR's ink indent split a sentence at a verse
# start (the line is flush, midline, or wrapped around a drop initial). Each was
# checked against the OCR line; the print keeps the sentence together.
# Pages are the 1609 OT wiki pages, or the 1582 NT ones for the last three.
NO_PARAS.update({
    ('genesis', 32): [[8, 0]],                       # 124
    ('exodus', 3): [[17, 0]],                        # 180
    ('leviticus', 11): [[2, 0]],                     # 301, drop-initial wrap
    ('leviticus', 20): [[2, 0]],                     # 322, drop-initial wrap
    ('numbers', 3): [[8, 0]],                        # 346
    ('josue', 4): [[2, 0]],                          # 496, drop-initial wrap
    ('1-kings', 1): [[11, 0]],                       # 594
    ('2-kings', 23): [[28, 0]],                      # 703
    ('3-kings', 6): [[38, 0]],                       # 721
    ('4-kings', 6): [[20, 0]],                       # 793
    ('4-kings', 14): [[4, 0]],                       # 810
    ('1-paralipomenon', 11): [[38, 0], [44, 0]],      # 860
    ('2-paralipomenon', 6): [[2, 0]],                # 897
    ('2-paralipomenon', 14): [[14, 0]],              # 912
    ('tobias', 1): [[17, 0]],                        # 1011
    ('tobias', 3): [[2, 0]],                         # 1013, drop-initial wrap
    ('judith', 16): [[2, 0]],                        # 1053, drop-initial wrap
    ('job', 13): [[21, 0]],                          # 1097
    ('job', 16): [[2, 0]],                           # 1100
    ('acts', 20): [[3, 0]],                          # NT 379
    ('colossians', 1): [[2, 0]],                     # NT 564
    ('1-timothy', 1): [[11, 0]],                     # NT 592
})

# Chapter summaries split across a page break in the print: (book, chapter) -> substring ending page N.
SPLIT_SUMMARIES = {
    ('psalms', 37): 'truſting in',  # 1610 p.76 ends here, catchword 'God'
    # 1609 OT Vol. 1, whole-volume page-break pass (2026-11-28): Vision OCR of each page image, checked on
    # catchword crops of the scans
    ('2-paralipomenon', 8): 'in the ſolemne feaſtes.',
    ('2-paralipomenon', 18): ('falſe prophetes promiſing ', ('victo', 'rie.', 'victorie.')),
    ('josue', 19): '10. The third',
    ('exodus', 32): 'performe his promiſe.',
    ('ruth', 4): 'Hath by her a',
    ('3-kings', 3): 'he asketh wiſdom',
    ('3-kings', 15): '16. VVho hauing',
    ('4-kings', 13): '18. and to ſtrike the',
    ('4-kings', 15): '8. Sellum',
    ('2-paralipomenon', 24): '15. Ioiada an hundred thirtie',
}

# Outer-margin notes split across a page break in the 1582 print (verified on scans 2026-11-27).
# str value: split the matching {{outside L/R|…}} note immediately after that substring and
#            carry the remainder to the outer margin at the top of page N+1.
# tuple value: (prefix_before_word, (hws_prefix, hwe_suffix, full_word)) for a hyphenated word
#              broken across the page boundary inside a margin note.
# An Argument that starts at the foot of a book's last page and runs onto the next book's first page
# (1609 OT): the previous book prints its head and text up to `cut`, with the first `notes` margin notes;
# the next book opens with the rest above its title. `split_note`: a margin note that runs across the
# page break, as in SPLIT_NOTES (the previous book's last page also needs that SPLIT_NOTES entry).
TRAILING_ARGUMENTS = {
    # 1609 p. 962 (wiki 982): the whole Argument of Nehemias stands under 1 Esdras 10; 2 Esdras opens with its title
    # roman=0: the Vol. 1 data's <i> spans are the print's roman ones (as on write_argument's pages); default 1 (Vol. 2)
    '1-esdras': dict(next='2-esdras', cut=None, notes=4, roman=0,
                     lines=[('x-larger', 'THE ARGVMENT OF THE BOOKE'), ('larger', 'OF NEHEMIAS.')]),
    # 1610 (Vol. 2), the cut from the XML <pb>: `intro` is the next book's intro (default 0); cut None, the whole
    # Argument stands on the previous book's last page and the next book opens with its title
    'ecclesiastes': dict(next='canticle-of-canticles', cut='the twelue tribes', notes=4,           # pp. 333-334
                         lines=[('x-larger', 'THE ARGVMENT OF THE CANTICLE'), ('larger', 'OF CANTICLES.')]),
    'canticle-of-canticles': dict(next='wisdom', cut='exhortat. Martyrum', notes=1,                # pp. 342-343
                                  lines=[('x-larger', 'THE ARGVMENT OF THE BOOKE'), ('larger', 'OF WISDOM.')]),
    'wisdom': dict(next='ecclesiasticus', cut='It was written by', notes=1,                        # pp. 372-373
                   lines=[('x-larger', 'THE ARGVMENT OF'), ('larger', 'ECCLESIASTICVS.')]),
    'baruch': dict(next='ezechiel', cut=None, notes=8,                                             # p. 674
                   lines=[('x-larger', 'THE ARGVMENT OF'), ('larger', 'EZECHIELS PROPHECIE.')]),
    # pp. 809-810: Daniel ends, the Argument of the twelve lesser Prophets (Osee's intro 1) begins under a rule
    'daniel': dict(next='osee', intro=1, cut='Here vve may note', notes=7,
                   lines=[('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'TWELVE LESSE PROPHECIES.')]),
    # pp. 1010-1011: Tobias ends, the Argument of Judith begins under a double rule
    'tobias': dict(next='judith', cut='diuers whom', notes=3,
                   lines=[('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'BOOKE OF IVDITH.')],
                   split_note=('Others Doctors both ', ('be', 'fore', 'before'))),
    # pp. 1035-1036: Judith ends, the Argument of Esther begins under an ornament band (set as a rule);
    # on p. 1036 its third paragraph follows a rule with its own drop initial (rule_paras: index in the rest)
    'judith': dict(next='esther', cut='which may be diuided', notes=4,
                   lines=[('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'BOOKE OF ESTHER.')], rule_paras=[1]),
    # pp. 1059-1060: Esther ends, the Argument of Job begins under a rule and fills p. 1060 (wiki 1080)
    'esther': dict(next='job', cut='to good and bad', notes=3,
                   lines=[('x-larger', 'THE ARGVMENT OF THE'), ('larger', 'BOOKE OF IOB.')]),
}

# A book's end matters (data endMatters) set after its last verse, in the order of the data: `heads`, the title
# lines of each as printed [[(size or '', line), ...], ...]; `close`, wikitext the print sets after them; `essay`,
# with chapter_pages, a section and subpage of its own ("<book>-essay<last chapter + 1>", titled in mainspace.json).
# Their <i> runs are kept as in an article.
END_MATTERS = {
    # 1609 p. 988 (wiki 1008): under the last verse of Nehemias, a rule and the note that 3-4 Esdras follow the Machabees
    '2-esdras': dict(heads=[], close="{{rule|100%}}\n\n{{c|{{larger|THE THIRD, AND FOVRTH BOOKES OF ESDRAS, WITH THE PRAYER OF MANASSES, ''folow after the'' MACHABEES.}}}}"),
    # pp. 1110-1114 (wiki 1130-1134); the volume closes under a double rule
    'job': dict(heads=[[('x-larger', 'A BRIEF RECAPITVLATION'), ('larger', 'of this ſtrange and ſacred hiſtorie.')]],
                close='{{rule|80%}}\n\n{{c|{{larger|THE END OF THE FIRST TOME.}}}}'),
    # 1610 pp. 988-1004: the sixth-age Continuance essay after the last annotation (data endMatters[0])
    '2-machabees': dict(heads=[[('x-larger', 'THE CONTINVANCE OF THE CHVRCH,'), ('larger', 'AND RELIGION IN THE SIXTH AGE:'),
                                ('', 'from the captiuitie in Babylon to the coming of our'),
                                ('', 'Sauiour, nere the ſpace of 640. yeares.')]], essay=True),
}

# (book, chapter, verse): mixed-case words of the data's <sc> spans that the page sets in small capitals all the
# same ({{sc|God}}: capital G, small-capital "od"); elsewhere a mixed-case word in <sc> stays roman (sc_marks).
# Genesis 1:1, the owner's edit of p. 21 (rev 16510826, 2026-12-02).
# (book, chapter, verse): the word of the verse before which the print sets the chapter's Annotations, the verse
# and the rest of the chapter running on after them (1610 p. 59: after the title of Psalm 28, before BRING).
ANNOT_IN_VERSE = {('psalms', 28, 1): 'Bring'}

SC_MIXED = {('genesis', 1, 1): ['God']}

# (book, chapter, verse) whose float number merges with the next verse's ("4, 5"): the two numbers fall on one
# line of the main-namespace column (460px) and overlap, though the verse is longer than MERGE_VERSE_CHARS.
# Found by rendering every 1609 chapter page in a browser and comparing the numbers' boxes (2026-12-05: 122, all
# on one line) and every 1582 chapter page (116).
FORCE_MERGE = {
    ('genesis', 5, 21), ('genesis', 9, 8), ('genesis', 10, 23), ('genesis', 11, 1), ('genesis', 11, 12),
    ('genesis', 15, 6), ('genesis', 19, 36), ('genesis', 24, 64), ('genesis', 29, 1), ('genesis', 29, 23),
    ('genesis', 36, 1), ('genesis', 36, 4), ('genesis', 36, 32), ('genesis', 37, 6), ('genesis', 37, 24),
    ('genesis', 43, 1), ('genesis', 44, 25), ('genesis', 46, 19), ('genesis', 49, 5), ('genesis', 49, 14),
    ('genesis', 49, 16),
    ('exodus', 12, 1), ('exodus', 12, 47), ('exodus', 13, 4), ('exodus', 14, 14), ('exodus', 15, 3),
    ('exodus', 23, 32), ('exodus', 24, 15), ('exodus', 25, 21), ('exodus', 26, 27), ('exodus', 30, 1),
    ('exodus', 34, 33), ('exodus', 36, 28), ('exodus', 39, 11),
    ('leviticus', 4, 17), ('leviticus', 7, 1), ('leviticus', 7, 17), ('leviticus', 15, 20), ('leviticus', 16, 9),
    ('leviticus', 25, 1),
    ('numbers', 1, 27), ('numbers', 4, 36), ('numbers', 7, 26), ('numbers', 7, 56), ('numbers', 7, 80),
    ('numbers', 9, 2), ('numbers', 13, 6), ('numbers', 14, 1), ('numbers', 15, 13), ('numbers', 21, 31),
    ('numbers', 29, 4), ('numbers', 31, 38), ('numbers', 33, 39), ('numbers', 34, 26),
    ('deuteronomy', 1, 2), ('deuteronomy', 15, 1), ('deuteronomy', 22, 11), ('deuteronomy', 28, 17),
    ('deuteronomy', 31, 1),
    ('josue', 12, 10), ('josue', 15, 43), ('josue', 16, 4),
    ('judges', 11, 4),
    ('ruth', 3, 5),
    ('1-kings', 8, 17),
    ('3-kings', 1, 22), ('3-kings', 6, 11), ('3-kings', 6, 14), ('3-kings', 14, 1), ('3-kings', 14, 30),
    ('4-kings', 10, 20),
    ('1-paralipomenon', 1, 14), ('1-paralipomenon', 3, 14), ('1-paralipomenon', 6, 2), ('1-paralipomenon', 6, 17),
    ('1-paralipomenon', 6, 25), ('1-paralipomenon', 9, 5), ('1-paralipomenon', 11, 38),
    ('1-paralipomenon', 11, 45), ('1-paralipomenon', 15, 4), ('1-paralipomenon', 16, 19),
    ('1-paralipomenon', 21, 1), ('1-paralipomenon', 25, 12), ('1-paralipomenon', 25, 20),
    ('2-paralipomenon', 9, 28), ('2-paralipomenon', 13, 1), ('2-paralipomenon', 25, 22),
    ('2-paralipomenon', 34, 19),
    ('1-esdras', 2, 12), ('1-esdras', 2, 17), ('1-esdras', 2, 28), ('1-esdras', 7, 3),
    ('2-esdras', 7, 18), ('2-esdras', 7, 23), ('2-esdras', 11, 10), ('2-esdras', 12, 2),
    ('tobias', 7, 1), ('tobias', 8, 1),
    ('judith', 7, 21), ('judith', 9, 8), ('judith', 16, 19), ('judith', 16, 27),
    ('esther', 7, 1), ('esther', 10, 4), ('esther', 13, 8), ('esther', 15, 12),
    ('job', 3, 1), ('job', 6, 16), ('job', 13, 17), ('job', 13, 21), ('job', 19, 22), ('job', 20, 24),
    ('job', 30, 9), ('job', 31, 11), ('job', 33, 1), ('job', 34, 1), ('job', 37, 1), ('job', 38, 1),
    ('job', 39, 22), ('job', 40, 1), ('job', 41, 1), ('job', 41, 18),
    ('matthew', 5, 4), ('matthew', 6, 21), ('matthew', 11, 14), ('matthew', 13, 1), ('matthew', 14, 1),
    ('matthew', 15, 7), ('matthew', 15, 15), ('matthew', 21, 18), ('matthew', 22, 1), ('matthew', 22, 41),
    ('matthew', 23, 1), ('matthew', 23, 11), ('matthew', 25, 7), ('matthew', 25, 12), ('matthew', 26, 9),
    ('mark', 1, 1), ('mark', 1, 12), ('mark', 1, 18), ('mark', 1, 33), ('mark', 3, 33), ('mark', 4, 9),
    ('mark', 5, 25), ('mark', 6, 40), ('mark', 9, 16), ('mark', 9, 48), ('mark', 10, 36), ('mark', 13, 10),
    ('mark', 15, 3),
    ('luke', 1, 54), ('luke', 7, 18), ('luke', 8, 9), ('luke', 8, 11), ('luke', 8, 53), ('luke', 11, 35),
    ('luke', 13, 10), ('luke', 17, 5), ('luke', 18, 21), ('luke', 19, 34), ('luke', 20, 45), ('luke', 21, 29),
    ('luke', 22, 63), ('luke', 23, 1), ('luke', 23, 52), ('luke', 24, 42),
    ('john', 1, 35), ('john', 4, 19), ('john', 4, 31), ('john', 5, 8), ('john', 6, 67), ('john', 7, 9),
    ('john', 8, 8), ('john', 8, 36), ('john', 9, 1), ('john', 9, 10), ('john', 9, 33), ('john', 10, 19),
    ('john', 10, 22), ('john', 13, 13), ('john', 13, 17), ('john', 14, 8), ('john', 14, 14), ('john', 14, 25),
    ('john', 15, 1), ('john', 15, 18), ('john', 16, 1), ('john', 18, 24), ('john', 19, 1), ('john', 19, 8),
    ('john', 20, 10),
    ('acts', 7, 18), ('acts', 7, 28), ('acts', 12, 24), ('acts', 18, 1), ('acts', 19, 11), ('acts', 20, 33),
    ('acts', 21, 9), ('acts', 21, 15), ('acts', 27, 36),
    ('romans', 3, 6), ('romans', 3, 14), ('romans', 3, 23), ('romans', 8, 33), ('romans', 9, 14),
    ('romans', 12, 12), ('romans', 15, 10), ('romans', 16, 3),
    ('1-corinthians', 10, 14), ('1-corinthians', 12, 4), ('1-corinthians', 14, 32),
    ('2-corinthians', 3, 12), ('2-corinthians', 6, 11), ('2-corinthians', 10, 17), ('2-corinthians', 11, 5),
    ('galatians', 2, 15), ('galatians', 5, 1), ('galatians', 5, 7),
    ('ephesians', 2, 1), ('ephesians', 3, 1), ('ephesians', 3, 15), ('ephesians', 5, 1), ('ephesians', 5, 22),
    ('ephesians', 6, 1),
    ('colossians', 2, 4),
    ('1-timothy', 4, 7), ('1-timothy', 5, 3), ('1-timothy', 5, 6), ('1-timothy', 5, 15), ('1-timothy', 6, 6),
    ('2-timothy', 4, 19),
    ('titus', 1, 8), ('titus', 2, 1), ('titus', 2, 11),
    ('philemon', 1, 23),
    ('james', 1, 9),
    ('3-john', 1, 1),
    ('jude', 1, 2),
}

# (book, chapter, verse) at the foot of a page whose float number overlaps the next verse's at the top of the
# next page, once the two pages run together in the main namespace (one line of the 460px column). Each Page:
# keeps its own number; transcluded, the first shows none and the second "v, v+1" (cross_page_merge).
# Found by the same rendering as FORCE_MERGE (2026-12-05).
CROSS_PAGE_MERGE = {('genesis', 24, 64), ('genesis', 36, 4), ('1-paralipomenon', 6, 25), ('2-esdras', 12, 2),
                    ('job', 30, 9), ('mark', 1, 12), ('mark', 1, 33), ('1-timothy', 4, 7)}

# Verses the print begins without a † or a margin number (the data divides them as the Vulgate does):
# (book, chapter, verse). The page keeps the verse anchor, without the †.
UNMARKED_VERSES = {('judith', 4, 6)}  # p. 1014 (wiki 1034): no † or 6 before 'that they should take'; the margin goes 5, 7

# A book that begins on the previous book's last page (TRAILING_ARGUMENTS), so that its own pages open mid-chapter:
# (book, chapter, verse) of the first verse on its first page.
OPENS_AT_VERSE = {('2-machabees', 1, 4)}  # 1:1-3 stand at the foot of p. 946 (1 Machabees)

# A verse note the print sets as a paragraph of its own after the verse (or 'before' it), with other notes of
# the verse anchored inside it: (book, chapter, verse): (paragraph note label, [(note label, mark, text the
# note follows[, 'in'|'out' margin])][, 'before']). The note's <i> runs are kept. Esther: S. Jerome's notes on
# the Greek parts, read on the scans (pp. 1052-1056).
NOTE_PARAGRAPHS = {
    ('esther', 10, 3): ('2', [('a', '∷', 'That'), ('1', '*', 'written in')]),
    ('esther', 11, 1): ('2', [('3', '∷', 'nor with any of', 'in')]),
    ('esther', 12, 6): ('2', [('3', '*', 'in the volum:')]),
    ('esther', 13, 7): ('1', [('2', '', 'where it is read,'), ('3', '*', 'nor extant with', 'in')]),
    ('esther', 15, 1): ('2', [], 'before'),
    ('esther', 15, 3): ('2', []),
}

# A margin note that runs onto the next page and that the 1582 NT data keeps as two notes (the rest is
# an unmarked note at the head of page N): (book, N): the end of the first half on page N-1. The pages
# are joined for transclusion (generate.join_carried_note); SPLIT_NOTES pages are joined the same way.
CARRIED_NOTES = {('2-john', 718): 'is tolerable:', ('jude', 722): '{{ls}}uperior, or that'}

SPLIT_NOTES = {
    ('2-paralipomenon', 932): 'common conuer{{ls}}ation with',
    ('tobias', 1030): ('Others Doctors both ', ('be', 'fore', 'before')),  # TRAILING_ARGUMENTS
    # Judith: margin notes that run onto the next page, read on the margin crops (2026-11-29)
    ('judith', 1034): ('managed al{{ls}}o the temporal ', ('af', 'fayres', 'affayres')), ('judith', 1035): 'could not be',
    ('judith', 1039): 'before they', ('judith', 1043): 'commendable, but',
    ('esther', 1063): ('in delaying to propo{{ls}}e her ', ('peti', 'tion', 'petition')), ('esther', 1065): 'of al the Iewes',
    ('esther', 1066): 'Such honour is due to',
    ('job', 1086): 'This di{{ls}}puter hauing', ('job', 1106): 'After imputation of fal{{ls}}e crimes, this',
    ('job', 1108): 'Heretikes doing and teaching again{{ls}}t their owne', ('job', 1121): 'Aboue al other Lawgeuers God is mo{{ls}}t able to',
    ('2-esdras', 1003): ('E{{ls}}dras went againe to babylon, and obtayning a ', ('fa', 'uorable', 'fauorable')),
    ('matthew', 67): 'that gouerne',
    ('matthew', 82): 'of S. Paul Ian.',
    ('mark', 145): 'enemies frō his',
    ('luke', 162): 'in the meane time',
    ('luke', 187): 'but teacheth that',
    ('luke', 192): 'of Exorci{{ls}}mes, and',
    ('luke', 238): ('on the fir{{ls}}t of the ', ('Sab', 'both.', 'Sabboth.')),
    ('john', 266): ('Peter beareth the ', ('per', 'ſon', 'perſon')),
    ('1-corinthians', 462): 'not al {{ls}}inners, but',
    ('1-corinthians', 480): 'is a part of the',
    ('1-corinthians', 492): 'al our forefathers',
    ('galatians', 527): 'The Church maketh not',
    ('galatians', 531): 'venial {{ls}}innes, men',
    ('ephesians', 542): 'Chri{{ls}}t is head of the',
    ('colossians', 568): 'explicated: and that',
    ('2-thessalonians', 581): 'that is, by the',
    ('1-timothy', 594): 'Princes & powers,',
    ('1-john', 712): '{{ls}}pecial faith and',
    ('apocalypse', 740): 'multitude folovving',
    ('apocalypse', 767): 'is the time of',
    # 1609 Douai OT Vol. 1 — Genesis (verified on scans)
    ('genesis', 21): 'in who{{ls}}e lowe{{ls}}t',
    ('genesis', 92): 'at the ioyful',
    ('genesis', 135): 'hapned to Iacob,',
    ('genesis', 145): ('by Gods ', ('par', 'ticular', 'particular')),
    # 1609 Douai OT Vol. 1 — Exodus (verified on scans)
    ('exodus', 198): 'bea{{ls}}ts thought',
    ('exodus', 244): 'being foūded',
    ('exodus', 256): ('The fir{{ls}}t ', ('pre', 'paration', 'preparation')),
    ('exodus', 263): 'Gods promi{{ls}}e,',
    ('exodus', 267): 'Bapti{{ls}}me be lo{{ls}}t,',
    # 1609 Douai OT Vol. 1 — Leviticus (verified on scans)
    ('leviticus', 294): 'high Prie{{ls}}t at',
    ('leviticus', 320): 'diuers things;',
    ('leviticus', 334): 'wil nedes',
    # 1609 Douai OT Vol. 1 — Numbers (verified on scans)
    ('numbers', 351): 'God in{{ls}}tructeth in the',
    ('numbers', 363): 'wi{{ls}}er {{ls}}orte',
    ('numbers', 370): 'nece{{ls}}{{ls}}arie in euerie',
    ('numbers', 376): 'Moy{{ls}}es proued before',
    ('numbers', 377): ('in wordes fauour ', ('ſchiſma', 'tikes,', 'ſchiſmatikes,')),
    ('numbers', 382): 'to the toppe',
    ('numbers', 394): 'of the Iudges,',
    ('numbers', 410): 'by what degrees',
    # 1609 Douai OT Vol. 1 — Deuteronomy (verified on scans)
    ('deuteronomy', 427): ('old law, ', ('ſigni', 'fied', 'ſignified')),
    ('deuteronomy', 462): 'not able to',
    ('deuteronomy', 466): 'in Gods Church;',
    ('deuteronomy', 468): 'payed euerie',
    ('deuteronomy', 480): ('they were ', ('a', 'bundantly', 'abundantly')),
    # 1609 Douai OT Vol. 1 — Josue (verified on scans)
    ('josue', 493): 'that Io{{ls}}ue',
    ('josue', 503): 'thou{{ls}}ād were',
    ('josue', 506): 'dore of the tabernacle.',
    # 1609 Douai OT Vol. 1 — Judges (verified on scans)
    ('judges', 539): 'lawfully offered in other',
    ('judges', 544): 'ble{{ls}}{{ls}}e the le{{ls}}{{ls}}e,',
    ('judges', 550): "''Leuit.'' 19,",
    ('judges', 555): 'God doth {{ls}}ugge{{ls}}t only',
    ('judges', 567): 'her betray her',
    ('judges', 568): ('nettes, or ', ('o', 'therwiſe,', 'otherwiſe,')),
    ('judges', 580): ('his {{ls}}onne ', ('Phi', 'nees', 'Phinees')),
    # 1609 Douai OT Vol. 1 — 1 Kings (verified on scans)
    ('1-kings', 601): ('fal{{ls}}e god ', ('Apol', 'lo.', 'Apollo.')),
    ('1-kings', 614): ('to come ', ('be', 'fore', 'before')),
    ('1-kings', 629): 'prai{{ls}}es of one',
    ('1-kings', 641): 'king by Gods',
    ('1-kings', 648): 'were al{{ls}}o of',
    ('1-kings', 653): 'Lord for me: {{ls}}o',
    ('1-kings', 655): 'wounded by',
    # 1609 Douai OT Vol. 1 — 2 Kings (verified on scans)
    ('2-kings', 657): ('ob{{ls}}erued with ', ('mour', 'ning', 'mourning')),
    ('2-kings', 659): ('and great ', ('artil', 'lerie', 'artillerie')),
    ('2-kings', 661): 'fal out among',
    ('2-kings', 671): 'table with the',
    ('2-kings', 686): 'fault therein,',
    ('2-kings', 693): 'Iuda. So Semei',
    ('2-kings', 699): ('enimies being ', ('ſubuer', 'ted,', 'ſubuerted,')),
    ('2-kings', 701): ('yet the ful ', ('con', 'uerſion', 'conuerſion')),
    # 1609 Douai OT Vol. 1 — 3 Kings (verified on scans)
    ('3-kings', 720): ('that al ', ('car', 'ued', 'carued')),
    ('3-kings', 736): 'not {{ls}}ee the',
    ('3-kings', 743): 'they proceede',
    ('3-kings', 745): ('and ', ('deuo', 'tion.', 'deuotion.')),
    ('3-kings', 754): 'they {{ls}}acrificed',
    ('3-kings', 758): "''that he might prouoke:",
    ('3-kings', 760): 'and Abias had',
    ('3-kings', 771): 'and contemning',
    ('3-kings', 776): 'King Io{{ls}}aphat,',
    ('3-kings', 778): 'to put on his',
    # 1609 Douai OT Vol. 1 — 4 Kings (verified on scans)
    ('4-kings', 790): 'and al tho{{ls}}e',
    ('4-kings', 800): 'vniu{{ls}}tly {{ls}}toned',
    ('4-kings', 819): 'but when the',
    ('4-kings', 825): 'by like',
}


# How the print marks a book's glosses where it is not the generic ∷ (1610 Proverbs, survey 2026-12-18):
# 'letters' = an italic letter in the text and the same letter before the margin note (ch 1, 2, 3, 5);
# 'bare' = the side topics of ch 10-29: margin note, no mark in the text, except the NOTE_MARK_KEEP glosses
# (A11777 n="::", 15:1, 16:1, 22:1) and the starred ones, which keep their mark.
NOTE_MARKS = {**{('proverbs', c): 'letters' for c in (1, 2, 3, 5)},
              **{('proverbs', c): 'bare' for c in range(10, 30)}}
NOTE_MARK_KEEP = {('proverbs', 15, 1, '1'), ('proverbs', 16, 1, '1'), ('proverbs', 22, 1, '1')}
