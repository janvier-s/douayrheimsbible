"""Kraken ALTO as an OCR voter: the TSV conversion, the per-wiki-page cache, the readers that take it."""
import os
import time

from rhemes import krakenocr, ocrdiff, sources, volume

ALTO = '''<?xml version="1.0" encoding="UTF-8"?>
<alto xmlns="http://www.loc.gov/standards/alto/ns-v4#">
  <Layout>
    <Page WIDTH="1920" HEIGHT="2571" ID="page_0">
      <PrintSpace HPOS="0" VPOS="0" WIDTH="1920" HEIGHT="2571">
        <TextBlock ID="b1">
          <TextLine ID="l1" HPOS="275" VPOS="138" WIDTH="900" HEIGHT="40">
            <String CONTENT="thy" HPOS="275" VPOS="138" WIDTH="60" HEIGHT="40" WC="0.99"><Glyph CONTENT="t"/></String>
            <SP/>
            <String CONTENT="ſtreingth" HPOS="341" VPOS="138" WIDTH="160" HEIGHT="40" WC="0.9535"/>
            <String CONTENT="pru-" HPOS="520" VPOS="138" WIDTH="70" HEIGHT="40" WC="1.0"/>
          </TextLine>
          <TextLine ID="l2" HPOS="275" VPOS="190" WIDTH="900" HEIGHT="40">
            <String CONTENT="dence" HPOS="275" VPOS="190" WIDTH="90" HEIGHT="40" WC="1"/>
            <String CONTENT="" HPOS="380" VPOS="190" WIDTH="10" HEIGHT="40" WC="1"/>
          </TextLine>
          <TextLine ID="l3" HPOS="275" VPOS="240" WIDTH="10" HEIGHT="40"/>
        </TextBlock>
      </PrintSpace>
    </Page>
  </Layout>
</alto>
'''


def test_alto_to_tsv_layout():
    rows = [r.split('\t') for r in krakenocr.alto_to_tsv(ALTO).splitlines()]
    assert rows[0][0] == 'level' and len(rows[0]) == 12
    assert rows[1][:1] == ['1'] and rows[1][8:10] == ['1920', '2571']
    words = [(r[4], r[5], r[11]) for r in rows[2:]]
    assert words == [('1', '1', 'thy'), ('1', '2', 'ſtreingth'), ('1', '3', 'pru-'), ('2', '1', 'dence')]
    assert rows[3][6:11] == ['341', '138', '160', '40', '95.35']


def _vol(tmp_path, monkeypatch):
    alto = tmp_path / 'alto'
    alto.mkdir()
    (alto / 'ot2-273.xml').write_text(ALTO, encoding='utf-8')
    monkeypatch.setattr(krakenocr, 'CACHE', tmp_path / 'cache')
    return volume.from_dict({'name': 'test-vol', 'kraken_alto': str(alto / 'ot2-{wiki}.xml')}), alto


def test_tsv_for_caches_and_rebuilds(tmp_path, monkeypatch):
    vol, alto = _vol(tmp_path, monkeypatch)
    p = krakenocr.tsv_for(273, vol)
    assert p == tmp_path / 'cache/test-vol/273.kraken.tsv' and p.exists()
    assert krakenocr.tsv_for(274, vol) is None
    assert krakenocr.alto_path(273, volume.Volume()) is None  # no kraken_alto: no voter
    old = p.stat().st_mtime
    src = alto / 'ot2-273.xml'
    src.write_text(ALTO.replace('thy', 'my'), encoding='utf-8')
    os.utime(src, (old + 10, old + 10))
    time.sleep(0.01)
    assert 'my' in krakenocr.tsv_for(273, vol).read_text().split()
    assert krakenocr.book_tsvs(272, 274, vol) == [(273, p)]


def test_readers_take_the_tsv(tmp_path, monkeypatch):
    vol, _ = _vol(tmp_path, monkeypatch)
    p = krakenocr.tsv_for(273, vol)
    assert sources.read_page_width(p) == 1920
    assert [w['text'] for w in sources.read_tsv(p)] == ['thy', 'ſtreingth', 'pru-', 'dence']
    body, margin = ocrdiff.page_streams(p, 'ts', 'k273')
    assert [w[0] for w in body + margin][-1] == 'prudence'  # the line-end hyphen joins


def test_volume_reads_kraken_alto():
    assert volume.Volume().kraken_alto == ''
    vol = volume.load(volume.paths.volume_dir('1610-douai-ot-vol2'))
    assert '{wiki}' in vol.kraken_alto
