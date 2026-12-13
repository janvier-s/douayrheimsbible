"""Update Index:1582_Rhemes_New_Testament.pdf on English Wikisource.

Dry run by default (prints a diff against the live page); --post saves it.

  python3 -I scripts/wikisource/update_nt_index.py [--post]

Page numbers: printed page p is Page:.../(p + 28) for the whole text (checked on the
Commons scan at 31, 232, 264, 394, 395, 450 and 773). The EEBO copy behind A16049.xml
misnumbers 204, 236, 366 and 367; this copy prints them correctly, so the pagelist
needs no exceptions. Section start pages come from the <head> positions in A16049.xml.
"""
import argparse
import difflib
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('ot', HERE / 'update_ot_index.py')
ot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ot)

TITLE = 'Index:1582 Rhemes New Testament.pdf'
FILE = '1582 Rhemes New Testament.pdf'
OFFSET = 28

# (label, wiki page) for unpaginated matter; (label, printed page) for the text
FRONT = [('Title page', 1), ('The Censure and Approbation', 2), ('The Preface to the Reader', 3),
         ('The Signification of the Numbers and Markes', 25), ('The Bookes of the Nevv Testament', 26)]
TEXT = [
    ('The Summe of the Nevv Testament', 1),
    ('S. Matthew', 2), ('S. Marke', 86), ('S. Luke', 133), ('S. Iohn', 214),
    ('The Summe and Order of the Euangelical Historie', 281),
    ('The Actes of the Apostles', 286),
    ('The Argument of the Epistles in General', 377),
    ('Romanes', 379), ('1 Corinthians', 424), ('2 Corinthians', 468), ('Galatians', 494),
    ('Ephesians', 512), ('Philippians', 525), ('Colossians', 535), ('1 Thessalonians', 545),
    ('2 Thessalonians', 552), ('1 Timothee', 563), ('2 Timothee', 585), ('Titus', 594),
    ('Philemon', 599), ('Hebrevves', 601),
    ('Iames', 640), ('1 Peter', 654), ('2 Peter', 666), ('1 Iohn', 674), ('2 Iohn', 688),
    ('3 Iohn', 690), ('Iude', 692),
    ('The Apocalypse of S. Iohn', 696),
]
BACK = [('A Table of the Epistles and Gospels', 774), ('An Ample and Particular Table (of Controversies)', 777),
        ('The Explication of Certaine Wordes', 799), ('The Faultes Corrected', 800)]
GROUPS = {'The Summe of the Nevv Testament': 'Gospels', 'The Actes of the Apostles': 'Actes',
          'The Argument of the Epistles in General': "S. Paules Epistles", 'Iames': 'Catholike Epistles',
          'The Apocalypse of S. Iohn': 'Apocalypse'}


def roman(n):
    """Lower-case roman numeral, as <pagelist 2to28=roman/> labels the front matter."""
    out = ''
    for v, r in ((10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        out += r * (n // v)
        n %= v
    return out


def link(n, label):
    return f'[[Page:{FILE}/{n}|{label}]]'


def toc():
    out = ['{{div col|colwidth=18em}}', "'''Front matter'''"]
    out += [f'* {link(n, lab)}' + (f' {{{{smaller|(p. {roman(n)})}}}}' if n > 1 else '') for lab, n in FRONT]
    for lab, p in TEXT:
        if lab in GROUPS:
            out.append(f"'''{GROUPS[lab]}'''")
        out.append(f'* {link(p + OFFSET, lab)} {{{{smaller|(p. {p})}}}}')
    out.append("'''Tables'''")
    out += [f'* {link(n, lab)}' for lab, n in BACK]
    out.append('{{div col end}}')
    out.append('{{smaller|First edition of the Rheims New Testament (STC 2884, ESTC S102491, Herbert 177). '
               'Translated from the Latin Vulgate by Gregory Martin; annotations and chapter arguments by '
               'Richard Bristow; revised by William Allen. '
               'Printed by John Fogny at Rhemes, 1582. Scan: [[iarchive:nevvtestamentofi00mart|Internet Archive]].}}')
    return '\n'.join(out)


WIKITEXT = f"""{{{{:MediaWiki:Proofreadpage_index_template
|Type=book
|Title=The Nevv Testament of Iesus Christ, translated faithfully into English, out of the authentical Latin
|Subtitle=according to the best corrected copies of the same, diligently conferred vvith the Greeke and other editions in diuers languages: vvith Arguments of bookes and chapters, Annotations, and other necessarie helpes, for the better vnderstanding of the text, and specially for the discouerie of the Corruptions of diuers late translations, and for cleering the Controversies in religion, of these daies
|Language=en
|Volume=3
|Author=
|Translator=[[w:English College, Douai|English College of Rhemes]] ([[w:Gregory Martin (scholar)|Gregory Martin]], with [[Author:William Allen (1532-1594)|William Allen]], [[w:Richard Bristow|Richard Bristow]], and [[w:Thomas Worthington (scholar)|Thomas Worthington]])
|Editor=[[Author:William Allen (1532-1594)|William Allen]] and [[w:Richard Bristow|Richard Bristow]]
|Illustrator=
|School=
|Publisher=[[w:John Fogny|Iohn Fogny]]
|Address=Rhemes, France
|Year=1582
|Key=New Testament of Iesus Christ (1582)
|ISBN=
|OCLC=
|LCCN=
|BNF_ARK=
|ARC=
|DOI=
|Source=pdf
|Image=1
|Progress=C
|Transclusion=no
|Validation_date=
|Pages=<pagelist 1=Title 2to28=roman 29=1 774to800=Table/>
|Volumes=* [[Index:1609_Doway_Old_Testament.pdf|Volume 1: Old Testament (1609, Genesis to Job)]]
* [[Index:1610_Douai_Old_Testament.pdf|Volume 2: Old Testament (1610, Psalms to 2 Machabees)]]
* [[Index:1582_Rhemes_New_Testament.pdf|Volume 3: New Testament (1582, Matthew to Apocalypse)]]
|Remarks={toc()}
|Width=
|Header=
|Footer=
|wikipedia=Douay–Rheims Bible
|commons=File:1582 Rhemes New Testament.pdf
|wikidata=Q142234272
|portal=The Bible
|tmplver=
}}}}"""

SUMMARY = ('Table of contents (Remarks is the TOC field) linking every book and section; full subtitle from the '
           'title page; Wikidata edition item; Transclusion=no (nothing in mainspace yet); '
           'fix William Allen disambiguation link; portal redirect')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--post', action='store_true')
    ap.add_argument('--print', action='store_true', help='print the proposed wikitext and exit')
    a = ap.parse_args()
    if a.print:
        print(WIKITEXT)
        return
    w = ot.Wiki()
    live = w.get_live(TITLE)
    print(f'live revid {live["revid"]} by {live["user"]} at {live["timestamp"]}')
    if live['text'].strip() == WIKITEXT.strip():
        print('already up to date')
        return
    sys.stdout.writelines(difflib.unified_diff(live['text'].splitlines(True), (WIKITEXT + '\n').splitlines(True),
                                               'live', 'proposed'))
    if a.post:
        print('\nlogged in as', w.login())
        r = w.edit(TITLE, WIKITEXT, SUMMARY, live['revid'])
        print(r.get('edit', r))


if __name__ == '__main__':
    main()
