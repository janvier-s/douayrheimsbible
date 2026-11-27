"""Every string in odr-original and odr is NFC (RULES §3.7), writes the abbreviation stroke as a
macron rather than a tilde (RULES §3.5), and contains no nested <sc><sc>, double combining
macrons, editorial half-brackets, or inline ASCII box-drawing artifacts."""
import json
import re
import unicodedata

import pytest

from rhemes import paths

_BAD_ARTIFACT = re.compile(r'<sc><sc>|[āēīōūĀĒĪŌŪ]\u0304|[˹˺│┘┐┌└├┤]')


def _strings(o, path=()):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from _strings(v, path + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _strings(v, path + (i,))


def _problems(root):
    bad = []
    for f in sorted(root.rglob('*.json')):
        if f.name.startswith('search-'):
            continue
        for path, s in _strings(json.loads(f.read_text(encoding='utf-8'))):
            if not s.isascii():
                if unicodedata.normalize('NFC', s) != s:
                    bad.append(f'{f.relative_to(root)} {list(path)}: not NFC')
                    continue
                if '\u0303' in unicodedata.normalize('NFD', s):
                    bad.append(f'{f.relative_to(root)} {list(path)}: tilde (write the macron U+0304)')
                    continue
                if '\ufffd' in s:
                    bad.append(f'{f.relative_to(root)} {list(path)}: U+FFFD replacement character')
                    continue
            if '<sc><sc>' in s or (not s.isascii() and _BAD_ARTIFACT.search(s)):
                m = _BAD_ARTIFACT.search(s)
                if m:
                    bad.append(f'{f.relative_to(root)} {list(path)}: artifact {m.group(0)!r}')
    return bad


@pytest.mark.parametrize('root', [paths.DATA, paths.DATA_ODR], ids=['odr-original', 'odr'])
def test_data_is_nfc_without_tildes(root):
    bad = _problems(root)
    assert not bad, f'{len(bad)} strings:\n' + '\n'.join(bad[:20])
