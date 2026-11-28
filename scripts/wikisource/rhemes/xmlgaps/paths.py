"""Paths shared by the xmlgaps modules. They come from the volume (RHEMES_VOLUME, default the 1609 OT vol. 1):
its books.json, and the XML named by xml_path in its volume.json. Environment variables override them:

ODR_OT_XML   the EEBO-TCP XML (A11777.xml in the original-douay-rheims-ot repo)
ODR_TK_SPLIT the per-page Transkribus split made by `rh.py ocr-split` (one dir per book, <book>-NNN.tsv/.jpg)
ODR_OT_OCR   the per-page Vision/Tesseract OCR (<book>/<book>-NNN.<engine>.tsv)
"""
import os

from .. import paths as P
from .. import volume as V

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = str(P.REPO)
DATA = str(P.DATA)
VOLUME_DIR = P.volume_dir(os.environ.get('RHEMES_VOLUME') or '1609-douai-ot-vol1')
VOLUME = V.load(VOLUME_DIR)
BOOKS_JSON = str(VOLUME_DIR / 'books.json')
EXPLAINED = str(VOLUME_DIR / 'xml-gaps-explained.tsv')
PAGE_OFFSET = VOLUME.page_offset
PAGEMAPS = os.path.join(HERE, 'pagemaps')
XML = (os.environ.get('ODR_OT_XML') or (str(VOLUME.xml_path) if VOLUME.xml_path else '')
       or os.path.join(os.path.dirname(os.path.dirname(REPO)), 'original-douay-rheims-ot', 'A11777.xml'))
TK = os.environ.get('ODR_TK_SPLIT') or os.path.expanduser('~/facsimiles/transkribus-ot/split')
OCR = os.environ.get('ODR_OT_OCR') or os.path.expanduser('~/facsimiles/transkribus-ot/pages')
WORK = os.path.expanduser('~/facsimiles/xml-gaps-ot')
