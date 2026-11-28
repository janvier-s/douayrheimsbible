"""The page guard: a body that is not its own page's text fails generation (2 Paralipomenon
899-952 were posted one page off after the scan ordering dropped scan 011, Nov 2026)."""
from rhemes.align import page_number_shifts, page_shifts

WORDS = [f'word{chr(97 + i % 26)}{chr(97 + i // 26)}x' for i in range(26 * 20)]


def scan(k):
    return ' '.join(WORDS[k * 40:(k + 1) * 40])


def test_page_shifts_clean():
    scans = [scan(k) for k in range(6)]
    assert page_shifts(scans, scans) == []


def test_page_shifts_flags_body_of_next_page():
    scans = [scan(k) for k in range(6)]
    bodies = scans[:3] + [scan(4), scan(5)] + [scan(5)]
    bad = page_shifts(bodies, scans)
    assert [(n, d) for n, _, d, _ in bad] == [(3, 1), (4, 1)]


def test_page_shifts_ignores_short_pages():
    assert page_shifts(['a b c'], ['d e f']) == []


def head(n, body='text'):
    return f'{n} CHAP. II. GENESIS\n{body}\n'


def test_page_number_shifts_clean_and_unread():
    printed = list(range(100, 110))
    scans = [head(p) if p % 3 else head('') for p in printed]  # a third unread
    assert page_number_shifts(scans, printed) == []


def test_page_number_lone_misread_passes():
    printed = list(range(100, 110))
    scans = [head(p) for p in printed]
    scans[4] = head(105)
    assert page_number_shifts(scans, printed) == []


def test_page_number_dropped_scan_fails():
    printed = list(range(100, 110))
    real = [p for p in printed + [110] if p != 103]  # scan of p. 103 dropped: later scans move up
    scans = [head(p) for p in real][:len(printed)]
    assert page_number_shifts(scans, printed) == [(3, 1, 7)]


def test_page_number_run_across_unread_heads():
    printed = list(range(100, 106))
    scans = [head(100), head(102), head(''), head(104), head(''), head(106)]
    assert page_number_shifts(scans, printed) == [(1, 1, 3)]
