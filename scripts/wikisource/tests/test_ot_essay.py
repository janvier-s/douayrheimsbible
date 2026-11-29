"""1609 OT: a prose section printed before a book (1 Esdras pp. 954-963: the fifth-age Continuance
essay, then the Argument of Esdras) goes through the Argument pages: argument_intros [1, 0],
per-intro argument_roman, running_overrides, and ARGUMENT_BREAKS that may break inside a word."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

from rhemes import config, generate, ocrpages

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[1]


def test_argument_roman_takes_intro_list():
    b = config.from_dict('x', {'first': 1, 'last': 2, 'argument_roman': [1]})
    assert b.argument_roman == (1,)
    assert config.from_dict('y', {'first': 1, 'last': 2, 'argument_roman': True}).argument_roman is True


def test_argument_break_inside_a_word(tmp_path, monkeypatch):
    monkeypatch.setattr(generate, 'BOOK', 'testbook')
    monkeypatch.setattr(generate, 'OUT', tmp_path)
    monkeypatch.setitem(generate.ARGUMENT_BREAKS, 'testbook', [('obſerue his commandmentes:', 'commandmentes', 7)])
    generate.write_argument_pages('Feare God, and obſerue his commandmentes: for this is euerie man', 100)
    left, right = (tmp_path / '100.wiki').read_text(), (tmp_path / '101.wiki').read_text()
    assert '{{hws|command|commandmentes|title=commandmentes}}<noinclude>' in left
    assert '</noinclude>{{hwe|mentes|commandmentes|title=commandmentes}}: for this' in right


def test_argument_title_line_without_size(monkeypatch):
    monkeypatch.setitem(generate.ARGUMENT_TITLES, ('testbook', 0), [('larger', 'THE HEAD'), ('', 'A plain line.')])
    monkeypatch.setattr(generate, 'BOOK', 'testbook')
    out = generate.argument_body({'title': 'X', 'text': 'Some text.', 'notes': []}, 0, False)
    assert out.startswith('{{c|{{larger|THE HEAD}}}}\n{{c|A plain line.}}\n\n')


@pytest.mark.skipif(not (ocrpages.TK.exists() and ocrpages.SCAN.exists()), reason='OCR not on this machine')
def test_1_esdras_essay_pages(tmp_path):
    r = subprocess.run([sys.executable, '-I', str(HERE / 'rh.py'), 'generate', str(REPO), '1-esdras', '954', str(tmp_path)],
                       capture_output=True, text=True, env={**os.environ, 'RHEMES_VOLUME': 'wikisource/1609-douai-ot-vol1'})
    assert r.returncode == 0, r.stderr[-800:]
    page = lambda n: (tmp_path / f'{n}.wiki').read_text()
    assert '{{rh|934||}}' in page(954) and '{{c|{{x-larger|THE CONTINVANCE OF THE CHVRCH}}}}' in page(954)
    assert '{{rh||Continuance of the Church and Religion.|935}}' in page(955)
    assert '{{rh|936|Continuance of the|}}' in page(956) and '{{rh||Church and Religion.|937}}' in page(957)
    assert page(957).split('</noinclude>', 1)[1].startswith('{{hwe|mentes|commandmentes')
    assert '{{c|{{x-larger|THE ARGVMENT OF THE}}}}' in page(963)
    # the essay is roman with italic quotations; the Argument italic with roman names
    assert "{{dropinitial|A}}L{{sc|beit}} ''there were" in page(954)
    for n in range(954, 983):
        assert (tmp_path / f'{n}.wiki').exists(), n
