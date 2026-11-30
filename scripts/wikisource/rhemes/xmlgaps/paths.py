"""Paths shared by the xmlgaps modules. They come from the volume (RHEMES_VOLUME, default the 1609 OT vol. 1):
its books.json, and in its volume.json xml_path (the EEBO-TCP XML), tk_split (the per-page Transkribus split),
tk_dir (the per-page Vision/Tesseract OCR) and xml_gaps_work (the work dirs). Environment variables override them:

ODR_OT_XML   the EEBO-TCP XML (A11777.xml in the original-douay-rheims-ot repo, both tomes)
ODR_TK_SPLIT the per-page Transkribus split made by `rh.py ocr-split` (one dir per book, <book>-NNN.tsv/.jpg)
ODR_OT_OCR   the per-page Vision/Tesseract OCR (<book>/<book>-NNN.<engine>.tsv)
ODR_XML_GAPS_WORK  the parent of the per-run work dirs
A path the volume does not give is '' (the stage that needs it fails on it).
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
XML = os.environ.get('ODR_OT_XML') or (str(VOLUME.xml_path) if VOLUME.xml_path else '')
TK = os.environ.get('ODR_TK_SPLIT') or (str(VOLUME.tk_split) if VOLUME.tk_split else '')
OCR = os.environ.get('ODR_OT_OCR') or (str(VOLUME.tk_dir) if VOLUME.tk_dir else '')
WORK = os.environ.get('ODR_XML_GAPS_WORK') or (str(VOLUME.xml_gaps_work) if VOLUME.xml_gaps_work else '')
