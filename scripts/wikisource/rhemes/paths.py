"""Where things are. Every module takes its paths from here, so moving a file or switching
volumes (via RHEMES_VOLUME) never breaks one."""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = REPO / 'scripts/wikisource'
RH = HERE / 'rh.py'


def facsimiles_dir() -> Path:
    """Resolve the facsimiles root (RHEMES_FACSIMILES env var, else ~/Data/21.03-facsimiles or ~/facsimiles)."""
    env = os.environ.get('RHEMES_FACSIMILES')
    if env:
        return Path(env).expanduser()
    moved = Path.home() / 'Data/21.03-facsimiles'
    return moved if moved.exists() else Path.home() / 'facsimiles'


FACSIMILES = facsimiles_dir()


def volume_dir(name: str | None = None) -> Path:
    """Resolve the active volume directory (RHEMES_VOLUME env var, default wikisource/1582-rhemes-nt)."""
    v = name or os.environ.get('RHEMES_VOLUME') or 'wikisource/1582-rhemes-nt'
    p = Path(v)
    if p.is_absolute():
        return p
    return (REPO / p) if '/' in v else (REPO / 'wikisource' / v)


WS = volume_dir()
try:
    WS_REL = WS.relative_to(REPO)
except ValueError:
    WS_REL = Path('wikisource') / WS.name
PAGES = WS / 'pages'
MANIFEST = WS / 'manifest.json'
BOOKS_JSON = WS / 'books.json'
VOLUME_JSON = WS / 'volume.json'
ORNAMENTS = WS / 'ornaments.json'
RECONCILE = WS / 'reconcile'
DATA = REPO / 'static/data/odr-original'
DATA_ODR = REPO / 'static/data/odr'
FIXES = WS / 'fixes'
LIVE_STATE = WS / 'live-edits-state.json'
