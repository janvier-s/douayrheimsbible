import pytest

from rhemes import loc, paths


def test_iter_locs_round_trip():
    store = loc.load_store(paths.DATA, 'john')
    seen = 0
    for rest, cont, key in loc.iter_locs(store):
        c2, k2 = loc.resolve(store, rest)
        assert c2 is cont and k2 == key, rest
        seen += 1
    assert seen > 1000


def test_chapters_by_number_not_position():
    # A book may start with a chapter 0 (Tobias had a stray one until 2026-12-05), so chapter N is not chapters[N - 1]
    store = loc.load_store(paths.DATA, 'tobias')
    store.bj['chapters'].insert(0, {'chapter': 0, 'verses': [{'verse': 1, 'text': 'A preface.'}]})
    assert loc.resolve(store, '1:1')[0] is store.bj['chapters'][1]['verses'][0]
    for rest, cont, key in loc.iter_locs(store):
        c2, k2 = loc.resolve(store, rest)
        assert c2 is cont and k2 == key, rest


def test_resolve_hash_key():
    store = loc.load_store(paths.DATA, 'john')
    cont, key = loc.resolve(store, '1:1a1#star')
    assert cont is store.anns[1]['annotations'][0] and key == 'star'


def test_resolve_rejects_unknown():
    store = loc.load_store(paths.DATA, 'john')
    with pytest.raises(ValueError):
        loc.resolve(store, 'nonsense')


def test_find_text_moved():
    import apply_wvv
    assert apply_wvv.find_text is loc.find_text


def test_article_locs_round_trip():
    store = loc.load_store(paths.DATA, 'genesis')
    art_locs = [(rest, cont, key) for rest, cont, key in loc.iter_locs(store) if ':art' in rest]
    assert len(art_locs) > 100
    for rest, cont, key in art_locs:
        c2, k2 = loc.resolve(store, rest)
        assert c2 is cont and k2 == key, rest
    # Explicit checks for title, body, unique marker, and positional fallback for repeated '◦'
    assert loc.resolve(store, '8:art0:title')[1] == 'title'
    assert loc.resolve(store, '8:art0')[1] == 'text'
    assert loc.resolve(store, '8:art0/n10')[1] == 'text'
    assert loc.resolve(store, '8:art0/n.9')[1] == 'text'


def test_resolve_end_matter():
    # Job's Recapitulation sits in endMatters, after the chapters
    store = loc.load_store(paths.DATA, 'job')
    em = store.bj['endMatters'][0]
    assert loc.resolve(store, 'end:0') == (em, 'text')
    assert loc.resolve(store, 'end:0:title') == (em, 'title')
    assert loc.resolve(store, 'end:0#notes') == (em, 'notes')
    with pytest.raises(ValueError):
        loc.resolve(store, 'end:9')


def test_resolve_chapter_verses():
    # "<book> N#verses": a value entry on a chapter's verse list, for a verse the print adds or splits off
    store = loc.load_store(paths.DATA, 'john')
    cont, key = loc.resolve(store, '3#verses')
    assert key == 'verses' and cont['chapter'] == 3 and cont[key][0]['verse'] == 1
