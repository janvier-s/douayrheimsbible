from rhemes.xmlgaps import fill as F
from rhemes.xmlgaps import krakenloc as K


def rows(line, words, y):
    return [['5', '1', '1', '1', str(line), str(i), str(100 * i), str(y), '90', '30', '99', w]
            for i, w in enumerate(words, 1)]


def fake(monkeypatch, *lines):
    R = [r for n, ws in enumerate(lines, 1) for r in rows(n, ws.split(), 100 * n)]
    monkeypatch.setattr(F, 'files', lambda book, pb, eng: ['p'] if eng == 'kraken' else [])
    monkeypatch.setattr(F, 'stream_of', lambda p: F.ocr_stream(R))
    monkeypatch.setattr(K, '_split', lambda p: (F.stream_of(p), F.stream_of(p)))


def gap(L, R, tok='●●t'):
    return {'book': 'b', 'pb': 1, 'where': 'para', 'tok': tok, 'L': L.split(), 'R': R.split()}


def test_locate_picks_the_line_with_the_neighbours(monkeypatch):
    fake(monkeypatch, 'and it came to passe that he said', 'behold the king of Babylon shal come')
    _, found, _ = K.locate(gap('the king of', 'shal come', tok='B●●●lon'))
    assert 'Babylon' in [r[11] for r in found]
    assert {r[7] for r in found} == {'200'}


def test_locate_gives_up_without_neighbours(monkeypatch):
    fake(monkeypatch, 'and it came to passe that he said')
    assert K.locate(gap('wholly unrelated words', 'nothing matches', tok='●')) is None
