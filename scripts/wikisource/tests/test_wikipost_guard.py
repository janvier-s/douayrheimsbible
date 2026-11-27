import sys

import pytest

from rhemes import wikipost

PAGE = '<noinclude><pagequality level="1" user="" />{{rh|||}}</noinclude>{text}<noinclude>{{rh|||}}</noinclude>'


class FakeWiki:
    edited = []
    live_pages = {}

    def login(self):
        return 'Bot@x'

    def live(self, n):
        return self.live_pages.get(n)

    def call(self, params, post=False):  # post-edit live lint check: nothing flagged
        return {'query': {'linterrors': [], 'pages': []}}

    def edit(self, n, text, summary, baserevid):
        FakeWiki.edited.append(n)
        return {'edit': {'newrevid': 100 + n}}


@pytest.fixture
def fake_env(tmp_path, monkeypatch):
    (tmp_path / 'pages').mkdir()
    (tmp_path / 'pages' / '1.wiki').write_text(PAGE.format(text='Passion'))
    (tmp_path / 'pages' / '2.wiki').write_text(PAGE.format(text='olde text'))
    (tmp_path / 'manifest.json').write_text('{}')
    FakeWiki.edited = []
    FakeWiki.live_pages = {
        1: {'text': PAGE.format(text='Pa{{ls}}{{ls}}ion'), 'revid': 7, 'user': 'Bot'},
        2: {'text': PAGE.format(text='old text'), 'revid': 8, 'user': 'Bot'},
    }
    monkeypatch.setattr(wikipost, 'Wiki', FakeWiki)
    monkeypatch.setattr(wikipost, 'ROOT', tmp_path)
    monkeypatch.setattr(wikipost.time, 'sleep', lambda s: None)
    monkeypatch.setattr(sys, 'argv', ['wikipost.py', '1-2', '--post', '--summary', 's'])
    return FakeWiki


def test_post_refuses_loss_and_continues(fake_env, capsys):
    wikipost.main()
    out = capsys.readouterr().out
    assert '1: REFUSED fidelity' in out and fake_env.edited == [2]


def test_post_override_allows(fake_env):
    sys.argv += ['--allow-shift', 'ls:1', '--reason', 'per XML']
    wikipost.main()
    assert fake_env.edited == [1, 2]


def test_dry_run_reports_refusal(fake_env, capsys):
    sys.argv[:] = ['wikipost.py', '1-2']
    wikipost.main()
    assert '1: REFUSED fidelity' in capsys.readouterr().out and fake_env.edited == []


def test_refusal_shows_where(fake_env, capsys):
    sys.argv[:] = ['wikipost.py', '1']
    wikipost.main()
    assert 'Pa{{ls}}{{ls}}ion → Passion' in capsys.readouterr().out


def test_post_status_filter_and_normalized_sha1(tmp_path, monkeypatch, capsys):
    import json
    from rhemes import text
    (tmp_path / 'pages').mkdir()
    p1 = PAGE.format(text='unchanged')
    p2 = PAGE.format(text='olde text')
    (tmp_path / 'pages' / '1.wiki').write_text(p1)
    (tmp_path / 'pages' / '2.wiki').write_text(p2)
    (tmp_path / 'manifest.json').write_text(json.dumps({
        '1': {'status': 'posted', 'sha1': text.page_sha1(p1)},
        '2': {'status': 'changed', 'sha1': 'oldhash'},
    }))
    FakeWiki.edited = []
    # Live page 2 has proofread level="3" user="Human": sha1 saved to manifest must still match local page_sha1
    FakeWiki.live_pages = {
        1: {'text': p1, 'revid': 7, 'user': 'Bot'},
        2: {'text': PAGE.format(text='old text').replace('level="1" user=""', 'level="3" user="Human"'), 'revid': 8, 'user': 'Bot'},
    }
    monkeypatch.setattr(wikipost, 'Wiki', FakeWiki)
    monkeypatch.setattr(wikipost, 'ROOT', tmp_path)
    monkeypatch.setattr(wikipost.time, 'sleep', lambda s: None)
    monkeypatch.setattr(sys, 'argv', ['wikipost.py', '--status', 'changed', '--post', '--summary', 's'])
    wikipost.main()
    assert FakeWiki.edited == [2]
    m = json.loads((tmp_path / 'manifest.json').read_text())
    assert m['2']['status'] == 'posted'
    assert m['2']['sha1'] == text.page_sha1(p2)


def test_live_batch_handles_pagination_and_missing(monkeypatch):
    w = wikipost.Wiki()
    calls = []

    def fake_call(params, post=False):
        calls.append(params)
        if 'rvcontinue' not in params:
            return {
                'continue': {'rvcontinue': 'tok1', 'continue': '||'},
                'query': {'pages': [
                    {'title': f'Page:{wikipost.INDEX}/1', 'revisions': [{'revid': 11, 'user': 'Bot', 'slots': {'main': {'content': 'a'}}}]},
                    {'title': f'Page:{wikipost.INDEX}/2'},  # deferred to next page by continue
                    {'title': f'Page:{wikipost.INDEX}/3', 'missing': True},
                ]},
            }
        return {
            'query': {'pages': [
                {'title': f'Page:{wikipost.INDEX}/2', 'revisions': [{'revid': 22, 'user': 'Bot', 'slots': {'main': {'content': 'b'}}}]},
            ]},
        }

    monkeypatch.setattr(w, 'call', fake_call)
    got = w.live_batch([1, 2, 3, 2], batch_size=50)
    assert len(calls) == 2
    assert got[1] == {'text': 'a', 'revid': 11, 'user': 'Bot'}
    assert got[2] == {'text': 'b', 'revid': 22, 'user': 'Bot'}
    assert got[3] is None
