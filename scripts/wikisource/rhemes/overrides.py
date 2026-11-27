"""Patches the print needs at a page, verse or note: per book, code-shaped (spec §8).
Plain per-book values are in books.json (config.py). Moved verbatim from generate.py."""

# The title lines as printed, where the title does not split at its last ' OF'.
ARGUMENT_TITLES = {('acts', 0): [('x-larger', '❧ THE ARGVMENT OF'), ('larger', 'THE ACTES OF THE'), ('larger', 'APOSTLES.')],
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
                                   ('larger', 'BOOKE OF IVDGES.')]}

# Multi-page Arguments: the text that opens each following page (read on the scans, pdf314-316, pdf405-409).
ARGUMENT_BREAKS = {'acts': ['Gentiles, by the miniſterie', 'Ievves, and conſequently'],
                   'romans': ['beleeued him to be', 'any Catholike of this time.', 'Gal. 4. ſaying', 'may, and geuing no offence'],
                   'apocalypse': ['comming of Antichriſt: After al']}

# John's Argument is two scan pages (pdf242-243), the word Pas-sion broken at the page end:
# (letters before the break, the word that follows the broken one); the whole word is read from the data.
ARGUMENT_SPLIT = {'john': (3, 'beheaded')}

# Argument notes printed in the INNER margin (read on pdf242: "Iren. li. 2. c. 39." beside chap. 5, 1).
INNER_ARGUMENT_NOTES = {'Iren. li. 2. c. 39.'}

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
INNER_NOTES = {('matthew', 1, 16, '1'), ('1-corinthians', 16, 22, '2')}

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
        ('matthew', 23, 2): [(3, 2)], ('matthew', 25, 34): [(14, None)], ('matthew', 25, 41): [(None, 14)],
        ('matthew', 26, 27): [(None, 4)], ('matthew', 26, 75): [(24, 23)],
        ('matthew', 28, 20): [(15, 17)]}

# Page starts the alignment gets wrong, each checked on the scan: the page's
# first words (normalised as in norm(), joined by spaces).
# '@annhead' / '@chap': the page opens with the ANNOTATIONS or CHAP. heading.
PAGE_STARTS = {('jude', 722): 'sor the body os moyses',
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
               ('exodus', 263): 'and the people seeing',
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
               ('josue', 524): 'and the second lotte came',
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
               ('ruth', 590): '@summary_cont'}

# Catchwords before a heading that the OCR garbles, checked on the scan.
# The book's last page has no next token: its catchword (the next book's first word) goes here too.
CATCHWORDS = {('john', 242): 'ſion', ('john', 243): 'THE', ('john', 245): 'the', ('john', 247): 'CHAP. II.', ('john', 249): 'to',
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
              ('ruth', 589): "''{{ls}}onne,''", ('ruth', 591): 'Prieſthood'}

# Words the print hyphenates across a page break: wiki page -> (first part, rest, whole word).
# Rendered {{hws|de|de{{ls}}ert.|title=desert.}} at the page end and {{hwe|{{ls}}ert.|de{{ls}}ert.}} at the next page's start.
# Do NOT include a trailing '-' in first part: {{hws}} appends the hyphen automatically in Page: space.
SPLIT_WORDS = {('2-john', 717): ('excommuni', 'cated', 'excommunicated'),
               ('2-peter', 696): ('num', 'bers', 'numbers'),
               ('2-peter', 699): ('ac', 'cording', 'according'),
               ('2-timothy', 615): ('Chri', 'ſtian', 'Chriſtian'),
               ('1-timothy', 610): ('do', 'ctrine', 'doctrine'),
               ('1-thessalonians', 577): ('gi', 'uen', 'giuen'),
               ('mark', 115): ('de', 'ſert.', 'deſert.'), ('mark', 127): ('forth', 'vvith', 'forthvvith'),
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
               ('hebrews', 641): ('in', 'terpretation,', 'interpretation,')}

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

# Paragraph starts the OCR reports where the scan has none: 13:45 (64), 19:5 and 19:8 (81),
# 22:16 (90, mid-line) are flush left; 26:2 (mid-line) and 26:3 (102) sit beside the drop cap.
NO_PARAS = {('matthew', 13): [[45, 0]], ('matthew', 19): [[5, 0], [8, 0]], ('matthew', 22): [[16, 0]],
            ('matthew', 26): [[2, 0], [3, 0]], ('mark', 4): [[3, 0]], ('mark', 6): [[50, 7]],
            ('mark', 7): [[26, 0], [27, 0]], ('mark', 9): [[3, 0]], ('mark', 13): [[33, 0]], ('mark', 15): [[36, 0]],
            ('ruth', 4): [[22, 0]]}

# Chapter summaries split across a page break in the print: (book, chapter) -> substring ending page N.
SPLIT_SUMMARIES = {
    ('ruth', 4): 'Hath by her a',
}

# Outer-margin notes split across a page break in the 1582 print (verified on scans 2026-11-27).
# str value: split the matching {{outside L/R|…}} note immediately after that substring and
#            carry the remainder to the outer margin at the top of page N+1.
# tuple value: (prefix_before_word, (hws_prefix, hwe_suffix, full_word)) for a hyphenated word
#              broken across the page boundary inside a margin note.
SPLIT_NOTES = {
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
    ('genesis', 135): 'happened to Iacob,',
    ('genesis', 145): ('by Gods ', ('par', 'ticular', 'particular')),
    # 1609 Douai OT Vol. 1 — Exodus (verified on scans)
    ('exodus', 198): 'bea{{ls}}ts thought',
    ('exodus', 244): 'being founded',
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
    ('josue', 503): 'thou{{ls}}and were',
    ('josue', 506): 'dore of the tabernacle,',
    # 1609 Douai OT Vol. 1 — Judges (verified on scans)
    ('judges', 539): 'lawfully offered in other',
    ('judges', 544): 'ble{{ls}}{{ls}}e the le{{ls}}{{ls}}e,',
    ('judges', 550): "''Leuit.'' 19,",
    ('judges', 555): 'God doth {{ls}}ugge{{ls}}t only',
    ('judges', 567): 'her betray her',
    ('judges', 568): ('nettes, or ', ('o', 'therwiſe,', 'otherwiſe,')),
    ('judges', 580): ('his {{ls}}onne ', ('Phi', 'nees', 'Phinees')),
}
