"""A11777.xml is a <group> of two <text>s, the 1609 tome and the 1610 tome, and the 1610 tome's printed
page numbers start again at 1 (1096 numbers occur in both). Every XML lookup is scoped to a book span,
so a span must end in its own tome: the last book of tome 1 must not run on into tome 2's front matter."""
from rhemes import xmlspan
from rhemes.xmlgaps import books as B
from rhemes.xmlgaps import gaps as GP
from rhemes.xmlgaps import wordfix as W

G1 = '<gap reason="illegible" resp="#APEX" extent="1 letter"><desc>•</desc></gap>'
XML = f'''<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><group>
<text xml:lang="eng"><front><div type="title_page"><pb facs="tcp:1:1"/><p>THE HOLIE BIBLE</p></div></front><body>
<div n="Job" type="book"><pb n="5" facs="tcp:1:2"/><p>Iob ſinned not with his lip{G1}es.</p></div>
</body><back><div type="errata"><pb n="6"/><p>TO THE CVRTEOVS READER.</p></div></back></text>
<text xml:lang="eng"><front><div type="title_page"><pb facs="tcp:1:3"/><p>THE SECOND TOME</p></div>
<div type="preface"><pb n="5"/><p>S. Baſil in pr{G1}log.</p></div></front><body>
<div n="Psalms" type="book"><pb n="5"/><p>Bleſſed is the man that hath not gone in the coun{G1}el.</p></div>
<div n="Proverbs" type="book"><pb n="6"/><p>The parables of Salomon.</p></div>
</body><back><div type="table"><pb n="7"/><p>A TABLE{G1}</p></div></back></text>
</group></text></TEI>'''


def test_xmlspan_cuts_per_tome():
    sp = xmlspan.spans(XML)
    keys = [k for k, _, _ in sp]
    assert keys == ['front', 'job', 'back-1', 'front-2', 'psalms', 'proverbs', 'back']
    assert all(sp[i][2] == sp[i + 1][1] for i in range(len(sp) - 1))  # a partition
    s, e = xmlspan.span(XML, 'job')
    assert 'lip' in XML[s:e] and 'CVRTEOVS' not in XML[s:e] and 'SECOND TOME' not in XML[s:e]
    s, e = xmlspan.span(XML, 'front-2')
    assert 'SECOND TOME' in XML[s:e] and 'Baſil' in XML[s:e] and 'Bleſſed' not in XML[s:e]
    s, e = xmlspan.span(XML, 'proverbs')
    assert 'A TABLE' not in XML[s:e]


def test_xmlgaps_book_spans_stop_at_their_tome():
    sp = B.book_spans(XML, ['job', 'psalms', 'proverbs'])
    assert B.gap_counts(XML, sp) == {'job': 1, 'psalms': 1, 'proverbs': 0}  # not tome 2's preface, nor its table


def test_same_printed_page_in_both_tomes_is_looked_up_in_its_own_book():
    sp = B.book_spans(XML, ['job', 'psalms'])
    rows = {g['book']: g for g in GP.extract(XML, sp)}
    assert rows['job']['pb'] == rows['psalms']['pb'] == 5
    assert rows['job']['L'][-1] == 'his' and rows['psalms']['L'][-1] == 'the'
    a, b, _ = sp['psalms']
    streams, _ = GP.streams(XML, a, b)
    assert W.find(streams, 5, 'Bleſſed') and not W.find(streams, 5, 'Iob')
