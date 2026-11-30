"""Multi-volume configuration (volume.json, paths.volume_dir, config.title_lines) and shared text helpers."""
import json

from rhemes import config, paths, text, volume


def test_default_volume_loads_1582_nt():
    vol = volume.load()
    assert vol.name == '1582-rhemes-nt'
    assert vol.index_pdf == '1582_Rhemes_New_Testament.pdf'
    assert vol.page_offset == 28
    assert vol.midpage_starts == {695: (1, 4), 717: (1, 3), 719: (1, 7)}
    assert vol.midpage_resets == frozenset({718})
    assert 627 in vol.nop_pages
    assert vol.render_running(694, printed=666, verso='V', recto='R', cha='CHA. I.') == '{{rh|666|{{sc|the second epistle.}}|CHA. I.}}'
    assert vol.render_running(628, printed=600, verso='THE EPISTLE', recto='R', cha='CHA. I.') == '{{rh|600|THE EPISTLE|}}'
    assert vol.render_running(999, printed=1, verso='V', recto='R', cha='CHA. I.') is None


def test_custom_volume_dir_and_json(tmp_path, monkeypatch):
    ot = tmp_path / '1609-douai-ot-vol1'
    ot.mkdir()
    (ot / 'volume.json').write_text(json.dumps({
        'name': '1609-douai-ot-vol1',
        'index_pdf': '1609_Douai_Old_Testament_Vol1.pdf',
        'page_offset': 20,
        'midpage_starts': {'42': [1, 5]},
        'midpage_resets': [41],
        'running_overrides': {'10': '{printed}|{verso}|'},
        'nop_pages': [99],
    }))
    vol = volume.load(ot)
    assert vol.index_pdf == '1609_Douai_Old_Testament_Vol1.pdf'
    assert vol.page_offset == 20
    assert vol.midpage_starts == {42: (1, 5)}
    assert vol.midpage_resets == frozenset({41})
    assert vol.nop_pages == frozenset({99})
    assert vol.render_running(10, printed=1, verso='GENESIS', recto='R', cha='CHA. I.') == '{{rh|1|GENESIS|}}'
    monkeypatch.setenv('RHEMES_VOLUME', str(ot))
    assert paths.volume_dir() == ot
    monkeypatch.setenv('RHEMES_VOLUME', '1609-douai-ot-vol1')
    assert paths.volume_dir() == paths.REPO / 'wikisource/1609-douai-ot-vol1'


def test_book_config_title_lines():
    b = config.from_dict('genesis', {
        'first': 21, 'last': 100,
        'title_lines': [['xx-larger', 'THE BOOKE OF'], ['x-larger', 'GENESIS.']],
    })
    assert b.title_lines == (('xx-larger', 'THE BOOKE OF'), ('x-larger', 'GENESIS.'))


def test_scan_template_and_split_args():
    s = 'a {{rh|1|{{sc|the gospel}}|CHA. I.}} b {{outside R|1=a=b {{sc|x=y}}}} c'
    end1 = text.scan_template(s, s.index('{{rh|'))
    assert s[s.index('{{rh|'):end1] == '{{rh|1|{{sc|the gospel}}|CHA. I.}}'
    parts, end_p = text.split_template_args(s, s.index('{{rh|') + 5)
    assert parts == ['1', '{{sc|the gospel}}', 'CHA. I.']
    assert end_p == end1
    assert text.template_has_top_eq('{{outside R|a=b}}', 12) is True
    assert text.template_has_top_eq('{{outside R|{{foo|a=b}}}}', 12) is False


def test_orphan_foot_kind():
    assert text.orphan_foot_kind('Body.\n\n{{c|{{larger|A N N O T A T I O N S}}}}')[0] == 'heading'
    assert text.orphan_foot_kind('Body.\n\n{{c|{{larger|LAVS DEO.}}}}') is None
    assert text.orphan_foot_kind('Body.\n\n{{dropinitial|A}}ND three words.')[0] == 'dropinitial'
    assert text.orphan_foot_kind('Body.\n\n{{dropinitial|A}}ND ' + 'word ' * 12) is None


def test_xmlgaps_paths_come_from_volume_json(tmp_path):
    """xml-gaps reads its XML, OCR dirs and work dir from the selected volume's volume.json (no vol-1 hardcodes)."""
    import os
    import subprocess
    import sys
    v = tmp_path / 'vol2'
    v.mkdir()
    (v / 'volume.json').write_text(json.dumps({'name': 'vol2', 'xml_path': str(tmp_path / 'x.xml'),
                                               'tk_dir': str(tmp_path / 'pages'), 'tk_split': str(tmp_path / 'split'),
                                               'xml_gaps_work': str(tmp_path / 'work')}))
    env = {k: val for k, val in os.environ.items() if not k.startswith('ODR_')}
    env['RHEMES_VOLUME'] = str(v)
    code = 'from rhemes.xmlgaps import paths as P; print(P.VOLUME_DIR, P.XML, P.OCR, P.TK, P.WORK, sep="|")'
    out = subprocess.run([sys.executable, '-c', code], cwd=paths.HERE, env=env, capture_output=True, text=True, check=True)
    assert out.stdout.strip().split('|') == [str(v), str(tmp_path / 'x.xml'), str(tmp_path / 'pages'),
                                             str(tmp_path / 'split'), str(tmp_path / 'work')]
    vol = volume.load(paths.volume_dir('1609-douai-ot-vol1'))
    assert vol.tk_split and vol.xml_gaps_work and vol.xml_path.name == 'A11777.xml'
