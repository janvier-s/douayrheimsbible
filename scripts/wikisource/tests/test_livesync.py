"""Tests for the end-to-end Wikisource live-edits ingestion pipeline (livesync + multi-target fixlive + wikifetch)."""
import json
import xml.etree.ElementTree as ET

import pytest

from rhemes import fidelity, fixes, fixlive, livesync, loc, text, wikifetch, wikipost


def _page(body, pq='level="1" user="Sokonok"', head='{{sidenotes begin}}{{rh|12|{{sc|the gospel}}|{{sc|according to s. marke.}}}}', foot='{{continues|And}}\n{{sidenotes end}}'):
    return f'<noinclude><pagequality {pq} />{head}</noinclude>{body}<noinclude>{foot}</noinclude>'


TINY_XML = """<?xml version="1.0" encoding="UTF-8"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0">
<text>
<front>
<div type="preface"><p>The tranſlation of the olde <hi>Latin</hi> text is co<g ref="char:cmbAbbrStroke">̄</g>mendable.</p></div>
</front>
<body>
<div n="Mark" type="gospel">
<div n="1" type="chapter">
<p><label type="milestone"><seg type="milestoneunit">verse </seg>1</label>
It is eui<g ref="char:EOLhyphen"/>
dent that he came.<note place="margin"><hi>Luc. 3, 31.</hi></note>
<label type="milestone"><seg type="milestoneunit">verse </seg>2</label>
And the Phariſees &amp; Scribes ſaid nothing in the <hi>Propheres:</hi> here.</p>
</div>
</div>
</body>
</text>
</TEI>
"""


def _setup_repo(tmp_path):
    """Create a minimal repo layout (books.json, manifest.json, pages/, odr-original, odr, fixes/, XML)."""
    ws = tmp_path / 'wikisource/1582-rhemes-nt'
    (ws / 'pages').mkdir(parents=True)
    (ws / 'fixes').mkdir(parents=True)

    (ws / 'books.json').write_text(json.dumps({
        'mark': {'first': 114, 'last': 160, 'ornaments': False, 'golden': False},
    }))
    (ws / 'manifest.json').write_text(json.dumps({
        '15': {'sha1': 'aaa', 'source': 'frozen', 'status': 'posted', 'revid': 1000},
        '115': {'sha1': 'bbb', 'status': 'posted', 'revid': 2000},
    }))

    orig_root = tmp_path / 'static/data/odr-original'
    (orig_root / 'mark/annotations').mkdir(parents=True)
    (orig_root / 'mark.json').write_text(json.dumps({
        'book': 'mark',
        'intros': [],
        'chapters': [{
            'chapter': 1,
            'summary': 'S.',
            'verses': [
                {
                    'verse': 1,
                    'text': 'It is euident that he came. <cr>[1]</cr>',
                    'cross_refs': [{'text': 'Luc. 3, 31.'}],
                },
                {
                    'verse': 2,
                    'text': 'And the Phariſees & Scribes ſaid nothing in the <i>Propheres:</i> here.',
                },
            ],
        }],
    }, indent=2, ensure_ascii=False) + '\n')

    odr_root = tmp_path / 'static/data/odr'
    (odr_root / 'mark/annotations').mkdir(parents=True)
    (odr_root / 'mark.json').write_text(json.dumps({
        'book': 'mark',
        'intros': [],
        'chapters': [{
            'chapter': 1,
            'summary': 'S.',
            'verses': [
                {
                    'verse': 1,
                    'text': 'It is evident that he came. <cr>[1]</cr>',
                    'cross_refs': [{'text': 'Luc. 3, 31.'}],
                },
                {
                    'verse': 2,
                    'text': 'And the Pharisees & Scribes said nothing in the <i>Propheres:</i> here.',
                },
            ],
        }],
    }, indent=2, ensure_ascii=False) + '\n')

    xml_path = tmp_path / 'A16049.xml'
    xml_path.write_text(TINY_XML)

    p15 = _page('The tran{{ls}}lation of the olde \'\'Latin\'\' text is cōmendable.', pq='level="3" user="ProofreaderA"')
    p115 = _page(
        '{{verse|chapter=1|verse=1|align=float}}It is euident that he came. * {{outside L|\'\'Luc. 3, 31.\'\'}}\n'
        '{{verse|chapter=1|verse=2|align=float}}And the Phari{{ls}}ees & Scribes {{ls}}aid nothing in the \'\'Propheres:\'\' here.'
    )
    (ws / 'pages/15.wiki').write_text(p15)
    (ws / 'pages/115.wiki').write_text(p115)
    return ws, xml_path, p15, p115


# ---- 1. Classification tests ----

def test_classify_identical_and_pagequality_only():
    a = _page('Hello {{ls}}ir.', pq='level="1" user="Sokonok"')
    assert livesync.classify_edit(a, a).kind == 'identical'

    b = _page('Hello {{ls}}ir.', pq='level="3" user="Billinghurst"')
    cls = livesync.classify_edit(a, b)
    assert cls.kind == 'pagequality-only'
    assert cls.categories == ['pagequality']
    assert cls.pq_before == (1, 'Sokonok')
    assert cls.pq_after == (3, 'Billinghurst')
    assert cls.pq_upgraded is True and cls.pq_downgraded is False
    assert cls.fidelity_findings == []


def test_classify_wikisource_only_layout_changes():
    base = _page(
        '{{verse|chapter=1|verse=1|align=float}}Hello {{outside L|\'\'Luc. 3, 31.\'\'}} '
        '{{hws|in|interpretation|title=interpretation}}',
        head='{{sidenotes begin}}{{rh|12|{{sc|the gospel}}|{{sc|marke.}}}}',
        foot='{{continues|terp}}\n{{sidenotes end}}',
    )
    # Header + footer + {{nop}} + hws hyph= + outside L->R swap + whitespace + align=float removal
    edited = _page(
        '{{verse|chapter=1|verse=1}}Hello   {{outside R|\'\'Luc. 3, 31.\'\'}} '
        '{{hws|in|interpretation|title=interpretation|hyph=-}}\n{{nop}}',
        pq='level="3" user="Editor"',
        head='{{sidenotes begin}}{{rh|12|{{sc|the gospel}}|{{sc|mark.}}}}',
        foot='{{continues|terpretation}}\n{{sidenotes end}}',
    )
    cls = livesync.classify_edit(base, edited)
    assert cls.kind == 'wikisource-only'
    assert set(cls.categories) >= {'pagequality', 'header', 'footer', 'layout'}


def test_classify_substantive_categories_and_fidelity_alert():
    base = _page('{{verse|chapter=1|verse=1}}It is euident the Phari{{ls}}ees came. * {{outside L|\'\'Luc. 3, 31.\'\'}}')

    # 1582 orthography (long-s -> round s triggers fidelity ls:shift!)
    e_ls = _page('{{verse|chapter=1|verse=1}}It is euident the Pharisees came. * {{outside L|\'\'Luc. 3, 31.\'\'}}')
    cls_ls = livesync.classify_edit(base, e_ls)
    assert cls_ls.kind == 'substantive'
    assert 'orthography' in cls_ls.categories and 'text' not in cls_ls.categories
    assert any(f['feature'] == 'ls' and f['kind'] == 'shift' for f in cls_ls.fidelity_findings)

    # Margin-note citation digit change -> substantive margin-note + text
    e_mn = _page('{{verse|chapter=1|verse=1}}It is euident the Phari{{ls}}ees came. * {{outside L|\'\'Luc. 3, 21.\'\'}}')
    cls_mn = livesync.classify_edit(base, e_mn)
    assert cls_mn.kind == 'substantive'
    assert 'margin-note' in cls_mn.categories and 'text' in cls_mn.categories

    # Typography change (italics added)
    e_it = _page('{{verse|chapter=1|verse=1}}It is \'\'euident\'\' the Phari{{ls}}ees came. * {{outside L|\'\'Luc. 3, 31.\'\'}}')
    cls_it = livesync.classify_edit(base, e_it)
    assert cls_it.kind == 'substantive' and 'typography' in cls_it.categories

    # Verse number change
    e_v = _page('{{verse|chapter=1|verse=2}}It is euident the Phari{{ls}}ees came. * {{outside L|\'\'Luc. 3, 31.\'\'}}')
    cls_v = livesync.classify_edit(base, e_v)
    assert cls_v.kind == 'substantive' and 'verse-marker' in cls_v.categories

    # Print mark change
    e_pm = _page('{{verse|chapter=1|verse=1}}It is euident the Phari{{ls}}ees came. {{outside L|\'\'Luc. 3, 31.\'\'}}')
    cls_pm = livesync.classify_edit(base, e_pm)
    assert cls_pm.kind == 'substantive' and 'print-mark' in cls_pm.categories


# ---- 2. Batch Discovery, Non-Sokonok Filtering & Incremental State ----

class FakeFetcher:
    def __init__(self, heads, histories, extra_revs=None):
        self.heads = heads
        self.histories = histories
        self.extra_revs = extra_revs or {}
        self.head_calls = []
        self.history_calls = []
        self.revid_calls = []

    def fetch_heads(self, nums, index=wikifetch.INDEX, delay=0.2, batch_size=50):
        self.head_calls.append((list(nums), index))
        return {n: self.heads.get(n) for n in nums}

    def fetch_history(self, page, index=wikifetch.INDEX, stop_revid=0, since=None, delay=0.2):
        self.history_calls.append((page, index, stop_revid))
        return list(self.histories.get(page, []))

    def fetch_revids(self, revids, delay=0.2):
        self.revid_calls.append(list(revids))
        return {r: self.extra_revs[r] for r in revids if r in self.extra_revs}


def test_scan_skips_unchanged_and_finds_intermediate_human_edit():
    p_orig = _page('It is euident that he came.')
    p_human1 = _page('It is euidēt that he came.', pq='level="3" user="Alice"')
    p_human2 = _page('It is euidēt that he cometh.', pq='level="3" user="Alice"')
    p_sokonok = _page('It is euidēt that he cometh.\n{{nop}}', pq='level="3" user="Alice"')

    manifest = {
        '10': {'revid': 100, 'status': 'posted'},  # unchanged by Sokonok -> skipped!
        '11': {'revid': 200, 'status': 'posted'},  # human edited at 201 & 202, then Sokonok at 203!
        '12': {'revid': 300, 'status': 'posted'},  # only Sokonok edited again at 301 -> ignored!
        '13': {'revid': 400, 'status': 'posted'},  # non-Sokonok rev equals manifest, not yet in state -> surfaced!
    }
    heads = {
        10: {'revid': 100, 'parentid': 99, 'user': 'Sokonok', 'timestamp': '2026-11-25T00:00:00Z', 'comment': ''},
        11: {'revid': 203, 'parentid': 202, 'user': 'Sokonok', 'timestamp': '2026-11-25T03:00:00Z', 'comment': 'add nop'},
        12: {'revid': 301, 'parentid': 300, 'user': 'Sokonok', 'timestamp': '2026-11-25T02:00:00Z', 'comment': 'bot tweak'},
        13: {'revid': 400, 'parentid': 399, 'user': 'ShakespeareFan00', 'timestamp': '2026-11-20T10:00:00Z', 'comment': 'fix'},
        14: None,  # missing page
    }
    histories = {
        11: [
            {'revid': 203, 'parentid': 202, 'user': 'Sokonok', 'timestamp': '2026-11-25T03:00:00Z', 'comment': 'add nop', 'content': p_sokonok},
            {'revid': 202, 'parentid': 201, 'user': 'Alice', 'timestamp': '2026-11-25T02:00:00Z', 'comment': 'came -> cometh', 'content': p_human2},
            {'revid': 201, 'parentid': 200, 'user': 'Alice', 'timestamp': '2026-11-25T01:00:00Z', 'comment': 'macron', 'content': p_human1},
            {'revid': 200, 'parentid': 199, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': 'initial', 'content': p_orig},
        ],
        12: [
            {'revid': 301, 'parentid': 300, 'user': 'Sokonok', 'timestamp': '2026-11-25T02:00:00Z', 'comment': 'bot tweak', 'content': p_sokonok},
            {'revid': 300, 'parentid': 299, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': 'initial', 'content': p_orig},
        ],
        13: [
            {'revid': 400, 'parentid': 399, 'user': 'ShakespeareFan00', 'timestamp': '2026-11-20T10:00:00Z', 'comment': 'fix', 'content': p_human1},
            # Note: parent 399 intentionally absent from history to test fetch_revids fallback
        ],
    }
    extra_revs = {
        399: {'revid': 399, 'parentid': 0, 'user': 'Sokonok', 'timestamp': '2026-11-19T00:00:00Z', 'comment': 'init', 'content': p_orig},
    }
    fetcher = FakeFetcher(heads, histories, extra_revs)
    scan, texts = livesync.scan_pages(
        [10, 11, 12, 13, 14],
        manifest=manifest,
        state={'version': 1, 'index': wikifetch.INDEX, 'pages': {}},
        delay=0,
        fetcher=fetcher,
    )

    # Page 10 never fetched history; page 14 counted missing; page 12 ignored-only
    assert [c[0] for c in fetcher.history_calls] == [11, 12, 13]
    assert fetcher.revid_calls == [[399]]
    assert scan['meta']['skipped_unchanged'] == 1
    assert scan['meta']['missing_pages'] == 1
    assert scan['meta']['ignored_only_advances'] == {12: 301}

    found_pages = {p['page']: p for p in scan['pages']}
    assert set(found_pages) == {11, 13}

    # Page 11: both Alice revisions captured, net before->after isolates Alice (not Sokonok's 203), flagged superseded
    p11 = found_pages[11]
    assert p11['superseded_by_ignored'] is True
    assert p11['base_revid'] == 200 and p11['head_revid'] == 202 and p11['latest_live_revid'] == 203
    assert [r['revid'] for r in p11['revisions']] == [201, 202]
    assert p11['revisions'][0]['diff_url'] == 'https://en.wikisource.org/w/index.php?diff=201'
    assert texts[11]['before'] == p_orig and texts[11]['after'] == p_human2 and texts[11]['live'] == p_sokonok
    assert p11['classification']['kind'] == 'substantive'

    # Incremental state: once 11 (rev 202) and 13 (rev 400) are marked reviewed, re-scanning skips them!
    state = {'version': 1, 'index': wikifetch.INDEX, 'pages': {}}
    livesync.record_decision(state, 11, 203, 'accepted', user='Alice')
    livesync.record_decision(state, 13, 400, 'rejected', user='ShakespeareFan00', note='bad edit')
    fetcher2 = FakeFetcher(heads, histories, extra_revs)
    scan2, _ = livesync.scan_pages([10, 11, 12, 13], manifest=manifest, state=state, delay=0, fetcher=fetcher2)
    assert scan2['pages'] == []
    assert [c[0] for c in fetcher2.history_calls] == [12]  # 10, 11, 13 all skipped at head scan!

    # A deferred decision DOES still resurface!
    state_def = {'version': 1, 'index': wikifetch.INDEX, 'pages': {}}
    livesync.record_decision(state_def, 13, 400, 'deferred', user='ShakespeareFan00')
    fetcher3 = FakeFetcher(heads, histories, extra_revs)
    scan3, _ = livesync.scan_pages([13], manifest=manifest, state=state_def, delay=0, fetcher=fetcher3)
    assert [p['page'] for p in scan3['pages']] == [13]

    # A NEWER edit after a rejected rev DOES resurface!
    heads_new = dict(heads)
    heads_new[13] = {'revid': 405, 'parentid': 400, 'user': 'Bob', 'timestamp': '2026-11-26T00:00:00Z', 'comment': 'better'}
    hist_new = dict(histories)
    hist_new[13] = [
        {'revid': 405, 'parentid': 400, 'user': 'Bob', 'timestamp': '2026-11-26T00:00:00Z', 'comment': 'better', 'content': p_human2},
        {'revid': 400, 'parentid': 399, 'user': 'ShakespeareFan00', 'timestamp': '2026-11-20T10:00:00Z', 'comment': 'fix', 'content': p_human1},
    ]
    fetcher4 = FakeFetcher(heads_new, hist_new)
    scan4, _ = livesync.scan_pages([13], manifest=manifest, state=state, delay=0, fetcher=fetcher4)
    assert [p['page'] for p in scan4['pages']] == [13]
    assert [r['revid'] for r in scan4['pages'][0]['revisions']] == [405]


def test_scan_supports_alternate_index_and_custom_ignore_user():
    p_a = _page('Genesis one.')
    p_b = _page('Genesis two.')
    heads = {1: {'revid': 50, 'parentid': 49, 'user': 'OtherUser', 'timestamp': '2026-11-25T00:00:00Z', 'comment': ''}}
    histories = {
        1: [
            {'revid': 50, 'parentid': 49, 'user': 'OtherUser', 'timestamp': '2026-11-25T00:00:00Z', 'comment': 'fix', 'content': p_b},
            {'revid': 49, 'parentid': 0, 'user': 'BotOT', 'timestamp': '2026-11-24T00:00:00Z', 'comment': 'init', 'content': p_a},
        ]
    }
    fetcher = FakeFetcher(heads, histories)
    scan, _ = livesync.scan_pages(
        [1],
        index='1610_Douai_Old_Testament.pdf',
        ignore_users=('BotOT',),
        manifest={},
        delay=0,
        fetcher=fetcher,
    )
    assert fetcher.head_calls[0][1] == '1610_Douai_Old_Testament.pdf'
    assert len(scan['pages']) == 1
    assert scan['pages'][0]['title'] == 'Page:1610_Douai_Old_Testament.pdf/1'
    assert scan['pages'][0]['users'] == ['OtherUser']


# ---- 3. Multi-target Proposal Generation (odr-original, odr, xml) ----

def test_multitarget_spelling_only_skips_odr_and_maps_xml_macron_and_eolhyphen(tmp_path):
    _, xml_path, _, p115 = _setup_repo(tmp_path)
    orig_st = loc.load_store(tmp_path / 'static/data/odr-original', 'mark')
    odr_st = loc.load_store(tmp_path / 'static/data/odr', 'mark')
    xml_txt = xml_path.read_text()

    # Editor changes euident -> euidēt (1582 macron spelling only; XML has eui<g ref="char:EOLhyphen"/>\ndent!)
    live = p115.replace('euident', 'euidēt')
    rev = {'revid': 5001, 'user': 'HumanEditor', 'timestamp': '2026-11-25T10:00:00Z', 'comment': 'macron'}
    res = fixlive.propose_live_multi(
        115, live, p115, rev,
        orig_store=orig_st, odr_store=odr_st, xml_text=xml_txt,
        book='mark', xml_books=['mark'], taken=set(),
    )
    assert res.unplaced == []
    # Two entries: one for odr-original (no odr!), one XML companion with <g ref="char:cmbAbbrStroke">̄</g>
    assert len(res.entries) == 2
    e_orig, e_xml = res.entries
    assert e_orig.target == ('odr-original',)
    assert e_orig.odr_new is None
    assert 'euident' in e_orig.old and 'euidēt' in e_orig.new

    assert e_xml.target == ('xml',)
    assert 'eui<g ref="char:EOLhyphen"/>\ndent' in e_xml.old
    assert 'euid<g ref="char:cmbAbbrStroke">\u0304</g>t' not in e_xml.new
    assert 'euide<g ref="char:cmbAbbrStroke">\u0304</g>t' in e_xml.new

    # Verify both apply cleanly and XML stays valid
    ctx = fixes.Ctx(tmp_path, xml_path)
    rep = fixes.apply(res.entries, ctx, write=False)
    assert rep.counts()['conflict'] == 0 and rep.counts()['pending'] == 2


def test_multitarget_content_fix_maps_odr_original_odr_and_xml(tmp_path):
    _, xml_path, _, p115 = _setup_repo(tmp_path)
    orig_st = loc.load_store(tmp_path / 'static/data/odr-original', 'mark')
    odr_st = loc.load_store(tmp_path / 'static/data/odr', 'mark')
    xml_txt = xml_path.read_text()

    # Editor fixes typo Propheres: -> Prophetes: (substantive content fix -> all 3 targets!)
    live = p115.replace("''Propheres:''", "''Prophetes:''")
    rev = {'revid': 5002, 'user': 'HumanEditor', 'timestamp': '2026-11-25T10:00:00Z', 'comment': 'typo'}
    res = fixlive.propose_live_multi(
        115, live, p115, rev,
        orig_store=orig_st, odr_store=odr_st, xml_text=xml_txt,
        book='mark', xml_books=['mark'], taken=set(),
    )
    assert res.unplaced == []
    # Data has <i>Propheres:</i> while XML has <hi>Propheres:</hi>, so odr-original+odr entry + xml companion
    by_t = {e.target: e for e in res.entries}
    assert ('odr-original', 'odr') in by_t
    assert ('xml',) in by_t

    e_json = by_t[('odr-original', 'odr')]
    assert 'Propheres:' in e_json.old and 'Prophetes:' in e_json.new
    assert 'Propheres:' in e_json.odr_old and 'Prophetes:' in e_json.odr_new

    e_xml = by_t[('xml',)]
    assert '<hi>Propheres:</hi>' in e_xml.old and '<hi>Prophetes:</hi>' in e_xml.new

    ctx = fixes.Ctx(tmp_path, xml_path)
    rep = fixes.apply(res.entries, ctx, write=False)
    assert rep.counts()['conflict'] == 0 and rep.counts()['pending'] == 2


def test_multitarget_combines_xml_when_verbatim_and_maps_margin_note(tmp_path):
    _, xml_path, _, p115 = _setup_repo(tmp_path)
    orig_st = loc.load_store(tmp_path / 'static/data/odr-original', 'mark')
    odr_st = loc.load_store(tmp_path / 'static/data/odr', 'mark')
    xml_txt = xml_path.read_text()

    # 1) "he came." -> "he cometh." matches verbatim in odr-original AND xml -> combined 3-target entry!
    # 2) Margin note "Luc. 3, 31." -> "Luc. 3, 21." -> maps to 1:1/cr1 in odr-original + odr + xml <note>!
    live = p115.replace('he came.', 'he cometh.').replace('Luc. 3, 31.', 'Luc. 3, 21.')
    rev = {'revid': 5003, 'user': 'HumanEditor', 'timestamp': '2026-11-25T10:00:00Z', 'comment': 'verse + ref'}
    res = fixlive.propose_live_multi(
        115, live, p115, rev,
        orig_store=orig_st, odr_store=odr_st, xml_text=xml_txt,
        book='mark', xml_books=['mark'], taken=set(),
    )
    assert res.unplaced == []
    by_loc = {e.loc: e for e in res.entries}
    assert 'mark 1:1' in by_loc
    assert set(by_loc['mark 1:1'].target) == {'odr-original', 'odr', 'xml'}
    assert 'mark 1:1/cr1' in by_loc
    assert set(by_loc['mark 1:1/cr1'].target) == {'odr-original', 'odr', 'xml'}
    assert by_loc['mark 1:1/cr1'].odr_new == '3, 21.'

    ctx = fixes.Ctx(tmp_path, xml_path)
    rep = fixes.apply(res.entries, ctx, write=False)
    assert rep.counts()['conflict'] == 0


def test_xml_already_matches_skips_redundant_xml_entry(tmp_path):
    _, xml_path, _, p115 = _setup_repo(tmp_path)
    orig_st = loc.load_store(tmp_path / 'static/data/odr-original', 'mark')
    odr_st = loc.load_store(tmp_path / 'static/data/odr', 'mark')
    # Suppose XML ALREADY has Prophetes:
    xml_already = xml_path.read_text().replace('Propheres:', 'Prophetes:')

    live = p115.replace('Propheres:', 'Prophetes:')
    rev = {'revid': 5004, 'user': 'HumanEditor', 'timestamp': '2026-11-25T10:00:00Z'}
    res = fixlive.propose_live_multi(
        115, live, p115, rev,
        orig_store=orig_st, odr_store=odr_st, xml_text=xml_already,
        book='mark', xml_books=['mark'], taken=set(),
    )
    assert all('xml' not in e.target for e in res.entries)
    assert any('XML already matches' in n for n in res.notes)


def test_frozen_page_maps_to_front_xml_and_preserves_pagequality(tmp_path):
    ws, xml_path, p15, _ = _setup_repo(tmp_path)
    # Editor fixes "olde" -> "old" on frozen page 15 (front matter) and upgrades quality level to 4
    p15_live = p15.replace('olde', 'old').replace('level="3" user="ProofreaderA"', 'level="4" user="ValidatorB"')
    rev = {'revid': 6001, 'user': 'ValidatorB', 'timestamp': '2026-11-25T11:00:00Z', 'comment': 'validated + fix'}

    res = fixlive.propose_live_multi(
        15, p15_live, p15, rev,
        orig_store=None, odr_store=None, xml_text=xml_path.read_text(),
        book=None, xml_books=['front'], taken=set(),
    )
    assert res.unplaced == []
    assert len(res.entries) == 1
    e = res.entries[0]
    assert e.book == 'front' and e.target == ('xml',)
    assert 'olde' in e.old and 'old' in e.new


# ---- 4. End-to-End Safe Review & Atomic Ingestion ----

def test_end_to_end_scan_propose_apply_and_fidelity_guard(tmp_path):
    ws, xml_path, p15, p115 = _setup_repo(tmp_path)
    p115_live = p115.replace('Propheres:', 'Prophetes:').replace('Luc. 3, 31.', 'Luc. 3, 21.')
    p15_live = p15.replace('cōmendable.', 'cōmēdable.').replace('level="3" user="ProofreaderA"', 'level="4" user="ValidatorB"')

    manifest = json.loads((ws / 'manifest.json').read_text())
    heads = {
        15: {'revid': 1001, 'parentid': 1000, 'user': 'ValidatorB', 'timestamp': '2026-11-25T11:00:00Z', 'comment': 'macron + validate'},
        115: {'revid': 2001, 'parentid': 2000, 'user': 'EditorA', 'timestamp': '2026-11-25T11:05:00Z', 'comment': 'fix typo & citation'},
    }
    histories = {
        15: [
            {'revid': 1001, 'parentid': 1000, 'user': 'ValidatorB', 'timestamp': '2026-11-25T11:00:00Z', 'comment': 'macron + validate', 'content': p15_live},
            {'revid': 1000, 'parentid': 0, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': 'init', 'content': p15},
        ],
        115: [
            {'revid': 2001, 'parentid': 2000, 'user': 'EditorA', 'timestamp': '2026-11-25T11:05:00Z', 'comment': 'fix typo & citation', 'content': p115_live},
            {'revid': 2000, 'parentid': 0, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': 'init', 'content': p115},
        ],
    }

    # Step 1: Scan & write review bundle
    state_file = tmp_path / 'state.json'
    bundle_dir = tmp_path / 'bundle'
    scan_data, texts = livesync.scan_pages(
        [15, 115], manifest=manifest, state=livesync.load_state(state_file),
        delay=0, repo=tmp_path, fetcher=FakeFetcher(heads, histories),
    )
    livesync.write_scan_bundle(bundle_dir, scan_data, texts)
    assert (bundle_dir / 'report.md').exists()
    assert 'https://en.wikisource.org/w/index.php?diff=2001' in (bundle_dir / 'report.md').read_text()

    # Step 2: Build multi-target proposal queue
    queue_dir = tmp_path / 'queue'
    queue, entries_by_book = livesync.build_proposals(
        bundle_dir, repo=tmp_path, xml_path=xml_path, use_odr=True, use_xml=True,
    )
    livesync.write_proposal_queue(queue_dir, queue, entries_by_book)
    assert set(entries_by_book) == {'front', 'mark'}
    assert (queue_dir / 'review.md').exists()
    assert len(queue['frozen_updates']) == 1

    # Step 3: Dry-run apply must NOT modify data, XML, ledger, or frozen page
    dry = livesync.ingest_queue(
        queue_dir, write=False, update_frozen=True,
        repo=tmp_path, xml_path=xml_path, state_path=state_file,
    )
    assert dry['written'] is False and dry['errors'] == []
    assert 'Propheres:' in (tmp_path / 'static/data/odr-original/mark.json').read_text()
    assert not (ws / 'fixes/mark.jsonl').exists()

    # Step 4: Atomic write apply
    applied = livesync.ingest_queue(
        queue_dir, write=True, update_frozen=True,
        repo=tmp_path, xml_path=xml_path, state_path=state_file,
    )
    assert applied['written'] is True and applied['errors'] == []
    assert applied['xml_modified'] is True

    # Verify all 3 data stores + ledger + frozen page + XML validity + state!
    assert 'Prophetes:' in (tmp_path / 'static/data/odr-original/mark.json').read_text()
    assert 'Luc. 3, 21.' in (tmp_path / 'static/data/odr-original/mark.json').read_text()
    assert 'Prophetes:' in (tmp_path / 'static/data/odr/mark.json').read_text()
    assert 'Luc. 3, 21.' in (tmp_path / 'static/data/odr/mark.json').read_text()

    new_xml = xml_path.read_text()
    assert '<hi>Prophetes:</hi>' in new_xml
    assert '<hi>Luc. 3, 21.</hi>' in new_xml
    assert 'co<g ref="char:cmbAbbrStroke">\u0304</g>me<g ref="char:cmbAbbrStroke">\u0304</g>dable.' in new_xml
    ET.fromstring(new_xml.encode('utf-8'))  # XML must parse cleanly!

    # Frozen page updated and proofread level 4 preserved
    new_p15 = (ws / 'pages/15.wiki').read_text()
    assert 'cōmēdable.' in new_p15
    assert livesync.extract_pagequality(new_p15) == (4, 'ValidatorB')

    # Ledger entries exist and are now a clean no-op when checked via fixes.apply!
    ctx = fixes.Ctx(tmp_path, xml_path)
    for bk in ('front', 'mark'):
        es = fixes.load_ledger(bk, ws / 'fixes')
        assert es
        c = fixes.apply(es, ctx, write=False).counts()
        assert c['pending'] == 0 and c['conflict'] == 0

    # Incremental state marks both pages as accepted so next scan finds nothing!
    st = livesync.load_state(state_file)
    assert st['pages']['15']['status'] == 'accepted' and st['pages']['15']['reviewed_revid'] == 1001
    assert st['pages']['115']['status'] == 'accepted' and st['pages']['115']['reviewed_revid'] == 2001


def test_apply_refuses_unallowed_fidelity_loss(tmp_path):
    """An editor wrongly modernising long-s {{ls}} -> s must be REFUSED by the fidelity gate."""
    ws, xml_path, _, p115 = _setup_repo(tmp_path)
    p115_bad = p115.replace('Phari{{ls}}ees', 'Pharisees')
    manifest = json.loads((ws / 'manifest.json').read_text())
    heads = {115: {'revid': 2002, 'parentid': 2000, 'user': 'Modernizer', 'timestamp': '2026-11-25T12:00:00Z', 'comment': 'modernize s'}}
    histories = {
        115: [
            {'revid': 2002, 'parentid': 2000, 'user': 'Modernizer', 'timestamp': '2026-11-25T12:00:00Z', 'comment': 'modernize s', 'content': p115_bad},
            {'revid': 2000, 'parentid': 0, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': 'init', 'content': p115},
        ]
    }
    bundle_dir = tmp_path / 'b_bad'
    queue_dir = tmp_path / 'q_bad'
    scan_data, texts = livesync.scan_pages([115], manifest=manifest, delay=0, repo=tmp_path, fetcher=FakeFetcher(heads, histories))
    livesync.write_scan_bundle(bundle_dir, scan_data, texts)
    queue, entries_by_book = livesync.build_proposals(bundle_dir, repo=tmp_path, xml_path=xml_path)
    livesync.write_proposal_queue(queue_dir, queue, entries_by_book)

    # Proposal metadata immediately flags the fidelity gate warning
    eid = entries_by_book['mark'][0].id
    assert any('ls shift' in w for w in queue['entry_meta'][eid]['fidelity_warnings'])

    # Ingest refuses to write!
    res = livesync.ingest_queue(queue_dir, write=True, repo=tmp_path, xml_path=xml_path)
    assert res['written'] is False
    assert any('fidelity: ls shift' in err for err in res['errors'])
    assert 'Phariſees' in (tmp_path / 'static/data/odr-original/mark.json').read_text()
    assert not (ws / 'fixes/mark.jsonl').exists()


def test_rh_routes_live_sync():
    import rh
    assert rh.resolve(['live-sync', 'scan', '1-10']) == ('livesync', ['scan', '1-10'])


def test_wikifetch_batching_and_history_pagination(monkeypatch):
    calls = []

    def fake_get(params, retries=5):
        calls.append(params)
        if 'rvlimit' not in params and 'revids' not in params:
            titles = params['titles'].split('|')
            return {
                'query': {
                    'pages': [
                        {
                            'title': t,
                            'revisions': [{
                                'revid': int(t.rsplit('/', 1)[1]) * 10,
                                'parentid': int(t.rsplit('/', 1)[1]) * 10 - 1,
                                'user': 'Sokonok',
                                'timestamp': '2026-11-25T00:00:00Z',
                                'comment': '',
                                'size': 100,
                            }],
                        }
                        for t in titles
                    ]
                }
            }
        if 'revids' in params:
            return {
                'query': {
                    'pages': [{
                        'title': 'Page:1582_Rhemes_New_Testament.pdf/1',
                        'revisions': [{
                            'revid': 77, 'parentid': 0, 'user': 'Sokonok',
                            'timestamp': '2026-11-20T00:00:00Z', 'comment': '',
                            'slots': {'main': {'content': 'old text'}},
                        }],
                    }]
                }
            }
        # Paginated history
        if 'rvcontinue' not in params:
            return {
                'continue': {'rvcontinue': '20261124|90'},
                'query': {
                    'pages': [{
                        'title': params['titles'],
                        'revisions': [
                            {'revid': 95, 'parentid': 90, 'user': 'Human', 'timestamp': '2026-11-25T00:00:00Z', 'comment': 'c2', 'slots': {'main': {'content': 'v2'}}},
                        ],
                    }]
                },
            }
        return {
            'query': {
                'pages': [{
                    'title': params['titles'],
                    'revisions': [
                        {'revid': 90, 'parentid': 80, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': 'c1', 'slots': {'main': {'content': 'v1'}}},
                        {'revid': 80, 'parentid': 0, 'user': 'Sokonok', 'timestamp': '2026-11-23T00:00:00Z', 'comment': 'c0', 'slots': {'main': {'content': 'v0'}}},
                    ],
                }]
            }
        }

    monkeypatch.setattr(wikifetch, 'get', fake_get)
    heads = wikifetch.fetch_heads(list(range(1, 121)), delay=0)
    assert len(heads) == 120
    assert len(calls) == 3  # 50 + 50 + 20

    hist = wikifetch.fetch_history(1, stop_revid=90, delay=0)
    assert [r['revid'] for r in hist] == [95, 90]

    revs = wikifetch.fetch_revids([77], delay=0)
    assert revs[77]['content'] == 'old text'


def test_insertion_widens_context_and_greek_foreign_xml(tmp_path):
    xml_txt = """<?xml version="1.0" encoding="UTF-8"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>
<div n="Mark" type="gospel"><div n="1" type="chapter">
<p><label type="milestone"><seg type="milestoneunit">verse </seg>1</label>
In the Greeke <foreign xml:lang="grc">λόγος</foreign> and he came home.</p>
</div></div></body></text></TEI>"""
    xml_path = tmp_path / 'A16049.xml'
    xml_path.write_text(xml_txt)

    orig_root = tmp_path / 'static/data/odr-original'
    (orig_root / 'mark/annotations').mkdir(parents=True)
    (orig_root / 'mark.json').write_text(json.dumps({
        'book': 'mark', 'intros': [],
        'chapters': [{'chapter': 1, 'summary': 'S.', 'verses': [
            {'verse': 1, 'text': 'In the Greeke λόγος and he came home.'},
        ]}],
    }))
    odr_root = tmp_path / 'static/data/odr'
    (odr_root / 'mark/annotations').mkdir(parents=True)
    (odr_root / 'mark.json').write_text(json.dumps({
        'book': 'mark', 'intros': [],
        'chapters': [{'chapter': 1, 'summary': 'S.', 'verses': [
            {'verse': 1, 'text': 'In the Greek λόγος and he came home.'},
        ]}],
    }))
    orig_st = loc.load_store(orig_root, 'mark')
    odr_st = loc.load_store(odr_root, 'mark')

    before = _page('{{verse|chapter=1|verse=1}}In the Greeke {{lang|grc|λόγος}} and he came home.')
    after = _page('{{verse|chapter=1|verse=1}}In the Greeke {{lang|grc|λόγου}} and he came quickly home.')
    rev = {'revid': 7001, 'user': 'GreekScholar', 'timestamp': '2026-11-25T13:00:00Z', 'comment': 'Greek + insertion'}
    res = fixlive.propose_live_multi(
        115, after, before, rev,
        orig_store=orig_st, odr_store=odr_st, xml_text=xml_txt,
        book='mark', xml_books=['mark'], taken=set(),
    )
    assert res.unplaced == []
    # Every proposed entry passes strict ledger validation (including old not in new!)
    seen = set()
    for e in res.entries:
        assert fixes.validate(e, seen, e.book) == [], (e, fixes.validate(e, seen, e.book))
        seen.add(e.id)
    assert any('<foreign xml:lang="grc">λόγος</foreign>' in e.old and '<foreign xml:lang="grc">λόγου</foreign>' in e.new for e in res.entries)
    ctx = fixes.Ctx(tmp_path, xml_path)
    rep = fixes.apply(res.entries, ctx, write=False)
    assert rep.counts()['conflict'] == 0


def test_unplaced_typography_and_cli_mark_status_and_forbidden_out(tmp_path, capsys):
    ws, xml_path, _, p115 = _setup_repo(tmp_path)
    p115_typo = p115.replace('nothing', "''nothing''")
    rev = {'revid': 8001, 'user': 'TypoEditor', 'timestamp': '2026-11-25T14:00:00Z', 'comment': 'italicize nothing'}

    orig_st = loc.load_store(tmp_path / 'static/data/odr-original', 'mark')
    odr_st = loc.load_store(tmp_path / 'static/data/odr', 'mark')
    res = fixlive.propose_live_multi(
        115, p115_typo, p115, rev,
        orig_store=orig_st, odr_store=odr_st, xml_text=xml_path.read_text(),
        book='mark', xml_books=['mark'], taken=set(),
    )
    assert res.entries == [] and len(res.unplaced) == 1
    u = res.unplaced[0]
    assert u.kind == 'typography' and u.user == 'TypoEditor' and u.diff_url.endswith('diff=8001')

    # Forbidden --out rejected
    assert livesync.main(['scan', '115', '--out', str(tmp_path / 'static/data/bad'), '--repo', str(tmp_path)]) == 2

    # CLI mark + status roundtrip
    state_p = tmp_path / 'live-state.json'
    assert livesync.main(['mark', '115', '--status', 'wikisource-only', '--revid', '8001', '--reason', 'layout', '--state', str(state_p)]) == 0
    assert livesync.main(['status', '--state', str(state_p)]) == 0
    out = capsys.readouterr().out
    assert 'wikisource-only' in out


# ---- 5. Hardening regression tests (Batch 2) ----

def test_classify_catches_sup_size_hws_title_and_fidelity_loss():
    # Dropping {{sup|...}} is substantive typography, not wikisource-only
    a = _page('Grace {{sup|‖}} to you {{sup|c}} here.')
    b = _page('Grace ‖ to you c here.')
    cls = livesync.classify_edit(a, b)
    assert cls.kind == 'substantive' and 'typography' in cls.categories

    # Stripping {{larger|...}} (fidelity feature `size`) is substantive, not wikisource-only
    a2 = _page('{{c|{{larger|CHAP. I.}}}}')
    b2 = _page('{{c|CHAP. I.}}')
    cls2 = livesync.classify_edit(a2, b2)
    assert cls2.kind == 'substantive'
    assert any(f['feature'] == 'size' for f in cls2.fidelity_findings)

    # Corrupting {{hws|...|title=...}} is substantive, not wikisource-only
    a3 = _page('end {{hws|de|de{{ls}}ert.|title=desert.}}')
    b3 = _page('end {{hws|de|de{{ls}}ert.|title=de{{ls}}ert.}}')
    assert livesync.classify_edit(a3, b3).kind == 'substantive'


def test_scan_isolates_interleaved_ignored_revision_into_separate_runs(tmp_path):
    """Sokonok (200) -> Alice (201) -> Sokonok (202 big reformat) -> Bob (203):
    Sokonok's 202 changes must NEVER be attributed to Alice or Bob."""
    ws, xml_path, _, p115 = _setup_repo(tmp_path)
    p200 = p115
    p201 = p200.replace('euident', 'euidēt')  # Alice
    p202 = p201.replace('nothing', 'nought')  # Sokonok edit in between!
    p203 = p202.replace('Propheres:', 'Prophetes:')  # Bob

    manifest = {'115': {'revid': 200, 'status': 'posted'}}
    heads = {115: {'revid': 203, 'parentid': 202, 'user': 'Bob', 'timestamp': '2026-11-25T14:00:00Z', 'comment': 'bob'}}
    histories = {
        115: [
            {'revid': 203, 'parentid': 202, 'user': 'Bob', 'timestamp': '2026-11-25T14:00:00Z', 'comment': 'bob', 'content': p203},
            {'revid': 202, 'parentid': 201, 'user': 'Sokonok', 'timestamp': '2026-11-25T13:00:00Z', 'comment': 'bot', 'content': p202},
            {'revid': 201, 'parentid': 200, 'user': 'Alice', 'timestamp': '2026-11-25T12:00:00Z', 'comment': 'alice', 'content': p201},
            {'revid': 200, 'parentid': 0, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': 'init', 'content': p200},
        ]
    }
    scan, texts = livesync.scan_pages([115], manifest=manifest, delay=0, repo=tmp_path, fetcher=FakeFetcher(heads, histories))
    item = scan['pages'][0]
    assert item['has_interleaved_ignored'] is True
    assert len(item['runs']) == 2
    assert item['runs'][0]['base_revid'] == 200 and item['runs'][0]['head_revid'] == 201
    assert item['runs'][1]['base_revid'] == 202 and item['runs'][1]['head_revid'] == 203

    bundle = tmp_path / 'b_interleaved'
    livesync.write_scan_bundle(bundle, scan, texts)
    queue, by_book = livesync.build_proposals(bundle, repo=tmp_path, xml_path=xml_path)
    all_entries = [e for es in by_book.values() for e in es]
    # Alice's euidēt and Bob's Prophetes: are proposed, but Sokonok's nothing->nought is NOT!
    assert any('euidēt' in str(e.new) for e in all_entries)
    assert any('Prophetes:' in str(e.new) for e in all_entries)
    assert not any('nought' in str(e.new) for e in all_entries)


def test_smallcaps_xml_note_isolation_and_adjacent_edits_conflict_free(tmp_path):
    xml_txt = """<?xml version="1.0" encoding="UTF-8"?>
<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>
<div n="Mark" type="gospel"><div n="1" type="chapter">
<p><label type="milestone"><seg type="milestoneunit">verse </seg>1</label>
The Gospel of IESVS CHRIST,<note n="c" place="margin"><foreign xml:lang="grc">χριστοῦ</foreign></note> the olde man came home.</p>
</div></div></body></text></TEI>"""
    xml_path = tmp_path / 'A16049.xml'
    xml_path.write_text(xml_txt)

    orig_root = tmp_path / 'static/data/odr-original'
    (orig_root / 'mark/annotations').mkdir(parents=True)
    (orig_root / 'mark.json').write_text(json.dumps({
        'book': 'mark', 'intros': [],
        'chapters': [{'chapter': 1, 'summary': 'S.', 'verses': [
            {'verse': 1, 'text': 'The Gospel of <sc>IESVS CHRIST</sc>, the olde man came home.'},
        ]}],
    }))
    odr_root = tmp_path / 'static/data/odr'
    (odr_root / 'mark/annotations').mkdir(parents=True)
    (odr_root / 'mark.json').write_text(json.dumps({
        'book': 'mark', 'intros': [],
        'chapters': [{'chapter': 1, 'summary': 'S.', 'verses': [
            {'verse': 1, 'text': 'The Gospel of Jesus Christ, the old man came home.'},
        ]}],
    }))

    before = _page('{{verse|chapter=1|verse=1}}The Gospel of {{sc|Iesvs Christ}}, {{outside L|\'\'c {{lang|grc|χριστοῦ}}\'\'}} the olde man came home.')
    # Edit 1: small caps Iesvs -> Iesus; Edit 2 & 3: two nearby edits (olde->older, came->cometh)
    after = before.replace('{{sc|Iesvs Christ}}', '{{sc|Iesus Christ}}').replace('olde man came', 'older man cometh')
    rev = {'revid': 9001, 'user': 'Scholar', 'timestamp': '2026-11-26T10:00:00Z'}
    res = fixlive.propose_live_multi(
        115, after, before, rev,
        orig_store=loc.load_store(orig_root, 'mark'),
        odr_store=loc.load_store(odr_root, 'mark'),
        xml_text=xml_txt, book='mark', xml_books=['mark'], taken=set(),
    )
    assert res.unplaced == []
    # Small caps preserves ALL-CAPS in both odr-original and XML
    assert any('odr-original' in e.target and 'IESUS' in e.new for e in res.entries)
    assert any('xml' in e.target and 'IESUS' in e.new for e in res.entries)
    # Every XML snippet has balanced tags and ALL entries apply sequentially with 0 conflicts!
    for e in res.entries:
        if 'xml' in e.target:
            assert not fixlive._xml_tag_sig(e.old), e.old
            assert not fixlive._xml_tag_sig(e.new), e.new
    ctx = fixes.Ctx(tmp_path, xml_path)
    rep = fixes.apply(res.entries, ctx, write=False)
    assert rep.counts()['conflict'] == 0 and rep.counts()['pending'] == len(res.entries)


def test_partial_apply_does_not_mark_page_accepted_and_multibook_is_atomic(tmp_path):
    ws, xml_path, p15, p115 = _setup_repo(tmp_path)
    # Two edits on p115 + one edit on p15
    p115_live = p115.replace('Propheres:', 'Prophetes:').replace('Luc. 3, 31.', 'Luc. 3, 21.')
    p15_live = p15.replace('cōmendable.', 'cōmēdable.')
    manifest = json.loads((ws / 'manifest.json').read_text())
    heads = {
        15: {'revid': 1001, 'parentid': 1000, 'user': 'V', 'timestamp': '2026-11-25T11:00:00Z', 'comment': ''},
        115: {'revid': 2001, 'parentid': 2000, 'user': 'E', 'timestamp': '2026-11-25T11:05:00Z', 'comment': ''},
    }
    histories = {
        15: [{'revid': 1001, 'parentid': 1000, 'user': 'V', 'timestamp': '2026-11-25T11:00:00Z', 'comment': '', 'content': p15_live},
             {'revid': 1000, 'parentid': 0, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': '', 'content': p15}],
        115: [{'revid': 2001, 'parentid': 2000, 'user': 'E', 'timestamp': '2026-11-25T11:05:00Z', 'comment': '', 'content': p115_live},
              {'revid': 2000, 'parentid': 0, 'user': 'Sokonok', 'timestamp': '2026-11-24T00:00:00Z', 'comment': '', 'content': p115}],
    }
    state_p = tmp_path / 'state.json'
    bundle = tmp_path / 'b_part'
    queue_dir = tmp_path / 'q_part'
    scan, texts = livesync.scan_pages([15, 115], manifest=manifest, delay=0, repo=tmp_path, fetcher=FakeFetcher(heads, histories))
    livesync.write_scan_bundle(bundle, scan, texts)
    queue, by_book = livesync.build_proposals(bundle, repo=tmp_path, xml_path=xml_path)
    livesync.write_proposal_queue(queue_dir, queue, by_book)

    # Apply ONLY one entry of p115 via --only -> p115 must NOT be marked accepted in state!
    first_mark_id = by_book['mark'][0].id
    res = livesync.ingest_queue(queue_dir, only_ids=[first_mark_id], write=True, repo=tmp_path, xml_path=xml_path, state_path=state_p)
    assert res['written'] is True
    assert 115 in res['partial_pages']
    assert '115' not in livesync.load_state(state_p)['pages']

    # Multi-book atomicity: tamper with mark proposal so mark conflicts while front is valid -> NOTHING written!
    ws2, xml_path2, p15_2, p115_2 = _setup_repo(tmp_path / 'atomic')
    queue_dir2 = tmp_path / 'atomic/q'
    bundle2 = tmp_path / 'atomic/b'
    scan2, texts2 = livesync.scan_pages([15, 115], manifest=json.loads((ws2 / 'manifest.json').read_text()), delay=0, repo=tmp_path / 'atomic', fetcher=FakeFetcher(heads, histories))
    livesync.write_scan_bundle(bundle2, scan2, texts2)
    q2, by_book2 = livesync.build_proposals(bundle2, repo=tmp_path / 'atomic', xml_path=xml_path2)
    livesync.write_proposal_queue(queue_dir2, q2, by_book2)
    # Break mark's proposal old string so mark conflicts while front would succeed
    m_jsonl = queue_dir2 / 'fixes/mark.jsonl'
    m_jsonl.write_text(m_jsonl.read_text().replace('Propheres:', 'NONEXISTENT:'))
    res2 = livesync.ingest_queue(queue_dir2, write=True, repo=tmp_path / 'atomic', xml_path=xml_path2)
    assert res2['written'] is False and res2['errors']
    assert not (ws2 / 'fixes/front.jsonl').exists()
    assert 'co<g ref="char:cmbAbbrStroke">\u0304</g>mendable.' in xml_path2.read_text()


def test_wikifetch_continue_and_maxlag_error_and_cli_validation(tmp_path, monkeypatch):
    # 1) fetch_heads follows MediaWiki `continue`
    responses = iter([
        {
            'continue': {'rvcontinue': 'tok1'},
            'query': {'pages': [{'title': 'Page:1582_Rhemes_New_Testament.pdf/1', 'revisions': [{'revid': 11, 'parentid': 10, 'user': 'A', 'timestamp': '2026-11-25T00:00:00Z'}]}]},
        },
        {
            'query': {'pages': [{'title': 'Page:1582_Rhemes_New_Testament.pdf/2', 'revisions': [{'revid': 22, 'parentid': 21, 'texthidden': True, 'userhidden': True}]}]},
        },
    ])
    monkeypatch.setattr(wikifetch, 'get', lambda params, retries=5: next(responses))
    heads = wikifetch.fetch_heads([1, 2], delay=0)
    assert heads[1]['revid'] == 11 and heads[2]['revid'] == 22 and heads[2]['user'] == '<hidden>'

    # 2) Unknown CLI flags and missing option values return exit code 2
    assert livesync.main(['apply', str(tmp_path), '--regn']) == 2
    assert livesync.main(['scan', '--out']) == 2
    assert livesync.main(['scan', '1', '--index', '1610_Douai_Old_Testament.pdf', '--update-state']) == 2
    assert fixlive.main([str(tmp_path), '--unknown-flag']) == 2
    assert fixlive.main([str(tmp_path), '--out']) == 2

    # 3) State file rejects mismatched --index
    st_p = tmp_path / 'nt-state.json'
    livesync.save_state(st_p, {'version': 1, 'index': wikifetch.INDEX, 'last_scan': None, 'pages': {}})
    with pytest.raises(ValueError, match='tracks index'):
        livesync.load_state(st_p, index='1610_Douai_Old_Testament.pdf', strict_index=True)

