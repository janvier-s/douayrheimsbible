"""Create the Wikidata item for the 1582 Rhemes New Testament edition (run once).

  python3 -I scripts/wikisource/create_nt_wikidata.py [--post]

Uses the same keychain bot password as the Wikisource scripts (SUL login on wikidata.org).
Also adds "has edition or translation" (P747) on the work item, Douay–Rheims Bible.
"""
import argparse
import importlib.util
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('ot', HERE / 'update_ot_index.py')
ot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ot)
ot.API = 'https://www.wikidata.org/w/api.php'

_call = ot.Wiki.call


def call_waiting(self, params, post=False):
    """Retry while Wikidata reports maxlag (bot etiquette), up to ~30 minutes."""
    import time
    for _ in range(60):
        r = _call(self, params, post)
        if r.get('error', {}).get('code') != 'maxlag':
            return r
        time.sleep(30)
    raise SystemExit('gave up: Wikidata still lagged')


ot.Wiki.call = call_waiting

WORK = 'Q1240869'  # Douay–Rheims Bible


def item(q):
    return {'entity-type': 'item', 'numeric-id': int(q[1:]), 'id': q}


def claim(p, value, dtype):
    return {'mainsnak': {'snaktype': 'value', 'property': p, 'datavalue': {'value': value, 'type': dtype}},
            'type': 'statement', 'rank': 'normal'}


def it(p, q):
    return claim(p, item(q), 'wikibase-entityid')


def s(p, v):
    return claim(p, v, 'string')


TITLE = 'The Nevv Testament of Iesus Christ, translated faithfully into English, out of the authentical Latin'
DATA = {
    'labels': {'en': {'language': 'en', 'value': 'The Nevv Testament of Iesus Christ'}},
    'descriptions': {'en': {'language': 'en', 'value': '1582 first edition of the Rheims New Testament, printed by John Fogny'}},
    'aliases': {'en': [{'language': 'en', 'value': a} for a in
                       ('Rheims New Testament (1582)', 'Rhemes New Testament', 'The New Testament of Jesus Christ (1582)')]},
    'claims': [
        it('P31', 'Q3331189'),                      # version, edition or translation
        it('P629', WORK),                           # edition or translation of
        claim('P1476', {'text': TITLE, 'language': 'en'}, 'monolingualtext'),
        it('P407', 'Q1472196'),                     # Early Modern English
        it('P655', 'Q5607070'),                     # translator: Gregory Martin
        it('P98', 'Q1234966'),                      # editor: William Allen
        it('P98', 'Q7324346'),                      # editor: Richard Bristow
        it('P872', 'Q108587142'),                   # printed by: Jean de Foigny (John Fogny)
        it('P291', 'Q41876'),                       # place of publication: Reims
        claim('P577', {'time': '+1582-00-00T00:00:00Z', 'timezone': 0, 'before': 0, 'after': 0, 'precision': 9,
                       'calendarmodel': 'http://www.wikidata.org/entity/Q1985727'}, 'time'),
        s('P1957', 'https://en.wikisource.org/wiki/Index:1582_Rhemes_New_Testament.pdf'),
        s('P996', '1582 Rhemes New Testament.pdf'),
        s('P724', 'nevvtestamentofi00mart'),
        s('P3939', 'S102491'),                      # ESTC
    ],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--post', action='store_true')
    a = ap.parse_args()
    if not a.post:
        print(json.dumps(DATA, ensure_ascii=False, indent=1))
        return
    w = ot.Wiki()
    print('logged in as', w.login())
    r = w.call({'action': 'wbeditentity', 'new': 'item', 'data': json.dumps(DATA), 'bot': 1, 'token': w.csrf,
                'summary': 'New item: 1582 first edition of the Rheims New Testament (Wikisource index)'}, post=True)
    if 'entity' not in r:
        raise SystemExit(r)
    q = r['entity']['id']
    print('created', q)
    r = w.call({'action': 'wbcreateclaim', 'entity': WORK, 'property': 'P747', 'snaktype': 'value',
                'value': json.dumps({'entity-type': 'item', 'numeric-id': int(q[1:])}), 'bot': 1, 'token': w.csrf,
                'summary': f'has edition: {q} (1582 Rheims New Testament)'}, post=True)
    print('P747 on', WORK, ':', r.get('success', r))


if __name__ == '__main__':
    main()
