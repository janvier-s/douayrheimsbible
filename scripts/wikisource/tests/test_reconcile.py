import subprocess
from pathlib import Path

import pytest

from rhemes import ocrpages
from rhemes import reconcile

needs_ocr = pytest.mark.skipif(not (ocrpages.TK.exists() and ocrpages.SCAN.exists()), reason='OCR not on this machine')


@needs_ocr
def test_generate_book_uses_books_range(tmp_path):
    out = reconcile.generate_book('mark', tmp_path / 'mark')
    nums = sorted(int(p.stem) for p in out.glob('*.wiki'))
    assert nums[0] == 114 and nums[-1] == 160 and len(nums) == 47


GIT = ['git', '-c', 'user.email=t@t', '-c', 'user.name=t', '-c', 'commit.gpgsign=false']
PAGE = '<noinclude><pagequality level="1" user="" />{{{{rh|1|X|Y}}}}</noinclude>{body}<noinclude>{foot}</noinclude>\n'


def page(body, foot='{{continues|And}}'):
    return PAGE.format(body=body, foot=foot)


def test_classify_ls():
    assert reconcile.classify('Pa{{ls}}sion', 'Pa{{ls}}{{ls}}ion') == 'ls:ss'
    assert reconcile.classify('Chri{{ls}}t', 'Christ') == 'ls:other'


def test_classify_macron():
    assert reconcile.classify('cōmaunding', 'commaunding') == 'macron'
    assert reconcile.classify('vpō', 'vpon') == 'macron'
    assert reconcile.classify('vpō', 'vpto') == 'text'


def test_classify_space_sc_greek_ornament():
    assert reconcile.classify('them)', 'them )') == 'space'
    assert reconcile.classify('{{sc|Iesvs}}', 'IESVS') == 'sc'
    assert reconcile.classify("''{{lang|grc|Μισθὸς}}''.", "''Μισθὸς.''") == 'greek'
    assert reconcile.classify('{{dropinitial|T|image=X.png|imgsize=9px}}HE', '{{dropinitial|T}}HE') == 'ornament'
    assert reconcile.classify('therfore', 'therefore') == 'text'


def test_word_diffs_head_foot():
    d = reconcile.word_diffs(page('same body', '{{rh||K ij|And}}'), page('same body'), 5)
    assert [(x.page, x.cls) for x in d] == [(5, 'foot')]
    d = reconcile.word_diffs(page('a Pa{{ls}}sion b'), page('a Pa{{ls}}{{ls}}ion b'), 5)
    assert d == [reconcile.Diff(5, 'Pa{{ls}}sion', 'Pa{{ls}}{{ls}}ion', 'ls:ss')]


def test_write_respects_range_and_frozen(tmp_path):
    gen, pages = tmp_path / 'gen', tmp_path / 'pages'
    gen.mkdir(), pages.mkdir()
    for n in (113, 114, 115):
        (gen / f'{n}.wiki').write_text(f'new {n}')
        (pages / f'{n}.wiki').write_text(f'old {n}')
    manifest = {'113': {'status': 'posted'}, '114': {'status': 'posted', 'source': 'frozen'}, '115': {}}
    assert reconcile.write_pages('mark', gen, pages, manifest, rng=(113, 114)) == [113]
    assert [(pages / f'{n}.wiki').read_text() for n in (113, 114, 115)] == ['new 113', 'old 114', 'old 115']


def test_mark_status(tmp_path):
    subprocess.run(GIT + ['init', '-q', str(tmp_path)], check=True)
    (tmp_path / '1.wiki').write_text(page('body one'))
    (tmp_path / '2.wiki').write_text(page('body two'))
    subprocess.run(GIT + ['-C', str(tmp_path), 'add', '.'], check=True)
    subprocess.run(GIT + ['-C', str(tmp_path), 'commit', '-qm', 'base'], check=True)
    base = subprocess.run(['git', '-C', str(tmp_path), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    (tmp_path / '1.wiki').write_text(page('body ONE'))
    (tmp_path / '2.wiki').write_text(page('body two').replace('level="1" user=""', 'level="3" user="Beardo"'))
    manifest = {'1': {'status': 'posted'}, '2': {'status': 'posted', 'source': 'frozen'}}
    assert reconcile.mark_status(tmp_path, manifest, base) == {1: 'changed'}
    assert manifest == {'1': {'status': 'changed'}, '2': {'status': 'posted', 'source': 'frozen'}}


@needs_ocr
def test_ocr_by_page_matches_generator_numbering():
    tk = reconcile.ocr_by_page('mark', 'transkribus')
    assert min(tk) == 115 and max(tk) == 160
    assert 'CHA. II.' in tk[118]  # transkribus page 4 of Mark (index 3), as generate.py numbers it
    assert min(reconcile.ocr_by_page('john', 'tesseract')) == 244


FROZEN = {*range(1, 31), *range(309, 314), *range(402, 405), *range(774, 801)}  # Arguments 314-316, 405-409 generated (owner 2026-11-21); back matter 774-800 frozen


def test_frozen_marked():
    import json
    manifest = json.loads(reconcile.MANIFEST.read_text())
    frozen = {int(k) for k, e in manifest.items() if e.get('source') == 'frozen'}
    assert frozen == FROZEN
    books = reconcile.load_books(reconcile.REPO)
    for b, cfg in books.items():
        assert not FROZEN & set(range(cfg['first'], cfg['last'] + 1)), b
    covered = FROZEN.union(*(range(c['first'], c['last'] + 1) for c in books.values()))
    assert covered == set(range(1, max(covered) + 1))  # every page is generated or frozen


@needs_ocr
def test_ocr_by_page_missing_source_is_empty():
    assert reconcile.ocr_by_page('matthew', 'transkribus') == {}
    assert min(reconcile.ocr_by_page('matthew', 'tesseract')) == 31


def test_vision_numbered_like_tesseract():
    """Matthew's Vision reading (sancta scans) is keyed by the same wiki pages as its Tesseract."""
    vis, ts = reconcile.ocr_by_page('matthew', 'vision'), reconcile.ocr_by_page('matthew', 'tesseract')
    assert vis.keys() == ts.keys() and min(vis) == 31


def test_verify_decisions_against_pages():
    from rhemes import ladder
    head = '<noinclude><pagequality level="1" user="" />{{rh|1|X|Y}}</noinclude>'
    pages = {216: head + 'the 13 Sunday after Pentecoſt. And it came<noinclude></noinclude>\n',
             217: head + 'his Lords Paſſion beheaded, laſt<noinclude></noinclude>\n'}
    ok = ladder.Decision(ladder.Conflict(216, 'Pentecoſt.', 'Pentecost.', ['13', 'Sunday', 'after'], ['And', 'it', 'came']), 3, 'committed', 'x')
    bad = ladder.Decision(ladder.Conflict(217, 'Paſsion', 'Paſſion', ['his', 'Lords'], ['beheaded,', 'laſt']), 3, 'committed', 'x')
    open4 = ladder.Decision(ladder.Conflict(217, 'a', 'b', [], []), 4, '', 'x')
    assert reconcile.verify_decisions([ok, bad, open4], pages) == [bad]


def test_verify_flags_loser_at_the_place():
    # the winner shows up nearby with two weak context words, but the losing form sits at the place itself
    from rhemes import ladder
    head = '<noinclude><pagequality level="1" user="" />{{rh|1|X|Y}}</noinclude>'
    pages = {300: head + 'great the compaſsion of God. And then the compaſſion of God here<noinclude></noinclude>\n'}
    d = ladder.Decision(ladder.Conflict(300, 'compaſsion', 'compaſſion', ['vvith', 'great', 'the'], ['of', 'God.', 'And']), 3, 'generated', 'x')
    assert reconcile.verify_decisions([d], pages) == [d]


def _no_generate(*a, **k):
    raise AssertionError('ladder did work before refusing')


def test_ladder_refuses_to_overwrite(tmp_path, monkeypatch, capsys):
    from rhemes import reconcile
    monkeypatch.setattr(reconcile, 'WS', tmp_path)
    monkeypatch.setattr(reconcile, 'generate_book', _no_generate)
    monkeypatch.setenv('RHEMES_LOCK', str(tmp_path / 'lock'))
    f = tmp_path / 'reconcile/tiny.jsonl'
    f.parent.mkdir()
    f.write_text('{"page": 1}\n{"page": 2}\n')
    with pytest.raises(SystemExit) as e:
        reconcile.main(['ladder', 'tiny'])
    assert e.value.code == 1
    assert 'has 2 recorded decisions' in capsys.readouterr().out
    assert f.read_text() == '{"page": 1}\n{"page": 2}\n'
    assert not (tmp_path / 'lock').exists()


def test_ladder_holds_lock(tmp_path, monkeypatch):
    from rhemes import reconcile
    from rhemes.lock import LockHeld
    monkeypatch.setattr(reconcile, 'WS', tmp_path)
    monkeypatch.setattr(reconcile, 'generate_book', _no_generate)
    monkeypatch.setenv('RHEMES_LOCK', str(tmp_path / 'lock'))
    (tmp_path / 'lock').mkdir()
    with pytest.raises(LockHeld, match='data lock held'):
        reconcile.main(['ladder', 'tiny', '--overwrite'])


def test_status_write_holds_lock(tmp_path, monkeypatch):
    from rhemes import reconcile
    from rhemes.lock import LockHeld
    (tmp_path / 'manifest.json').write_text('{}\n')
    monkeypatch.setattr(reconcile, 'MANIFEST', tmp_path / 'manifest.json')
    monkeypatch.setattr(reconcile, 'mark_status', lambda *a, **k: {})
    monkeypatch.setenv('RHEMES_LOCK', str(tmp_path / 'lock'))
    (tmp_path / 'lock').mkdir()
    reconcile.main(['status'])  # read-only: works while the lock is held
    with pytest.raises(LockHeld, match='data lock held'):
        reconcile.main(['status', '--write'])


def test_status_uses_the_volume_live_base(tmp_path, monkeypatch, capsys):
    """rh.py status compares each volume's pages with that volume's live_base (volume.json), not a global commit."""
    import json
    vol, pages = tmp_path / 'vol', tmp_path / 'vol/pages'
    pages.mkdir(parents=True)
    subprocess.run(GIT + ['init', '-q', str(pages)], check=True)
    (pages / '1.wiki').write_text(page('body one'))
    (pages / '2.wiki').write_text(page('body two'))
    subprocess.run(GIT + ['-C', str(pages), 'add', '.'], check=True)
    subprocess.run(GIT + ['-C', str(pages), 'commit', '-qm', 'live'], check=True)
    live = subprocess.run(['git', '-C', str(pages), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    (pages / '2.wiki').write_text(page('body TWO'))
    subprocess.run(GIT + ['-C', str(pages), 'commit', '-qam', 'later'], check=True)
    (vol / 'manifest.json').write_text(json.dumps({'1': {'status': 'posted'}, '2': {'status': 'posted'}}))
    monkeypatch.setattr(reconcile, 'MANIFEST', vol / 'manifest.json')
    (vol / 'volume.json').write_text(json.dumps({'name': 'x', 'live_base': live}))
    reconcile.cmd_status()
    assert 'status changes: 2:changed' in capsys.readouterr().out
    (vol / 'volume.json').write_text(json.dumps({'name': 'x'}))
    with pytest.raises(SystemExit, match='no live_base'):
        reconcile.cmd_status()


@pytest.mark.parametrize('name', ['1582-rhemes-nt', '1609-douai-ot-vol1'])
def test_each_volume_has_a_live_base_commit(name):
    from rhemes import paths, volume
    base = volume.load(paths.volume_dir(name)).live_base
    assert base
    r = subprocess.run(['git', '-C', str(paths.REPO), 'cat-file', '-e', f'{base}^{{commit}}'])
    assert r.returncode == 0
