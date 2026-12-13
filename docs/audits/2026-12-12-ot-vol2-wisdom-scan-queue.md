# Wisdom (1610, Vol. 2): what needs a scan (2026-12-12)

The text pass used the Kraken read and A11777.xml only. The XML's verse marks run out of step with the data in chapter 1
(and elsewhere), so words were compared as whole streams (`my_tools/xmlstream_ot.py`).

## Words (XML differs, Kraken unread)

- 3:1 note a `Where` (XML `vvhere`); 3:12 note d, 9:13 note d, 17:2 note a, 17:3 note 1: `w` where the XML has `vv`.
- 4:19 note c `without`; 14:15 annotation `English` (XML `Engliſh`).
- 11:15 note f `deliuer of the whole people` (read `deliuerer`?).
- 14:7 note d `whoſe death` (XML `whole`).

## Structure

- 3:14 note 1: odr has `*`, odr-original none (check XML `n="*"`).
- 10:10 note 1 (`Iacob.`): odr has none.
- Verse marks in chapter 1; margin-note counts and anchors (`diff xml`).

## Still to run

`rh.py sh-sweep`, `rh.py xml-gaps`.
