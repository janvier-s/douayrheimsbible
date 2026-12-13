# Ecclesiastes (1610, Vol. 2): what needs a scan (2026-12-12)

The text pass used the Kraken read and A11777.xml only.

## Words

- 7:sum `pænance` (p. 325): Kraken reads `pœenance`; the XML was not matched.
- 7:9 note b `hatful`: the XML reads `hartful`; Kraken unread.
- 2:1 note a `wordlie`, `cofuteth`-type macrons: the XML's `cōfuteth` is in note b only; check note a.
- 11:3 note c: the XML has a gap (`〈…〉 either`).
- Kraken's other findings (`triage.tsv`) are noise or spacing that the XML decides for the data.

## Stars

XML `n="*"` to check against data `star` (odr has `*`, odr-original has none): 4:9a1 mn5, 7:28 note1, 7:30 note1, 8:16 note1, 12:8 note1, 12:14 note1.

## Structure (`diff xml`)

- Margin-note counts differ at 4:3, 4:6, 5:3, 7:2, 7:3, 7:4.
- Note anchors differ at 1:14, 2:1, 4:18, 7:1, 7:21, 8:1, 8:14.
- 10:16 notes were rebuilt from the XML: check their markers in the text.

## Still to run

`rh.py sh-sweep`, `rh.py xml-gaps`.
