import os
import sys
from pathlib import Path

# The suite tests the default (1582 NT) volume; the paths bind at import, so an exported
# RHEMES_VOLUME (left over from posting an OT book) would fail ~55 tests. OT tests set it per call.
os.environ.pop('RHEMES_VOLUME', None)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def pytest_configure(config):
    config.addinivalue_line('markers', 'slow: golden regeneration of a whole book (needs the OCR under ~/facsimiles)')
