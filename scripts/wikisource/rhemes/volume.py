"""Per-volume configuration loaded from <volume>/volume.json (multi-volume support for 1582 NT & 1609-1610 OT).

Select a non-default volume via RHEMES_VOLUME (e.g. RHEMES_VOLUME=1609-douai-ot-vol1 or a path).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import paths


@dataclass(frozen=True)
class Volume:
    name: str = ''
    index_pdf: str = ''
    page_offset: int = 28
    xml_name: str = ''
    xml_path: Path | None = None
    tk_dir: Path | None = None  # per-page OCR: <book>/<book>-NNN.{jpg,vision.tsv,tess.tsv}
    tk_split: Path | None = None  # per-page Transkribus split (rh.py ocr-split), read by xml-gaps
    xml_gaps_work: Path | None = None  # parent of the rh.py xml-gaps work dirs
    midpage_starts: dict[int, tuple[int, int]] = field(default_factory=dict)
    midpage_resets: frozenset[int] = field(default_factory=frozenset)
    running_overrides: dict[int, str] = field(default_factory=dict)
    nop_pages: frozenset[int] = field(default_factory=frozenset)
    unstarred_refs: bool = False
    render_articles: bool = False
    rh_title_cap: bool = False
    vision_breaks: bool = False  # page breaks to the printed catchword (pagebreaks.refine)
    drop_word_sc: bool = False  # after a drop initial: a capital, then small caps ({{dropinitial|A}}N{{sc|d}})
    live_base: str = ''  # a commit whose pages/ all equal live (rh.py status); move it after each post

    def render_running(self, wiki: int, *, printed: int, verso: str, recto: str, cha: str) -> str | None:
        """Return an overridden {{rh|…}} for `wiki` if configured in running_overrides, else None."""
        spec = self.running_overrides.get(wiki)
        if spec is None:
            return None
        out = (spec
               .replace('{printed}', str(printed))
               .replace('{verso}', verso)
               .replace('{recto}', recto)
               .replace('{cha}', cha))
        return out if out.startswith('{{rh|') else '{{rh|' + out + '}}'


def from_dict(d: dict) -> Volume:
    xp = d.get('xml_path')
    tk = d.get('tk_dir')
    return Volume(
        name=d.get('name', ''),
        index_pdf=d.get('index_pdf', ''),
        page_offset=int(d.get('page_offset', 28)),
        xml_name=d.get('xml_name', ''),
        xml_path=Path(xp).expanduser() if xp else None,
        tk_dir=Path(tk).expanduser() if tk else None,
        tk_split=Path(d['tk_split']).expanduser() if d.get('tk_split') else None,
        xml_gaps_work=Path(d['xml_gaps_work']).expanduser() if d.get('xml_gaps_work') else None,
        midpage_starts={int(k): (int(v[0]), int(v[1])) for k, v in d.get('midpage_starts', {}).items()},
        midpage_resets=frozenset(int(x) for x in d.get('midpage_resets', [])),
        running_overrides={int(k): str(v) for k, v in d.get('running_overrides', {}).items()},
        nop_pages=frozenset(int(x) for x in d.get('nop_pages', [])),
        unstarred_refs=bool(d.get('unstarred_refs', False)),
        render_articles=bool(d.get('render_articles', False)),
        rh_title_cap=bool(d.get('rh_title_cap', False)),
        vision_breaks=bool(d.get('vision_breaks', False)),
        drop_word_sc=bool(d.get('drop_word_sc', False)),
        live_base=str(d.get('live_base', '')),
    )


def load(ws_dir: Path | str | None = None) -> Volume:
    """Load volume.json from `ws_dir` (default: paths.WS). Returns an empty default Volume if absent."""
    base = Path(ws_dir) if ws_dir is not None else paths.WS
    vf = base / 'volume.json'
    if not vf.exists():
        return Volume()
    return from_dict(json.loads(vf.read_text(encoding='utf-8')))
