"""Paths shared by the xmlgaps scripts. Override with environment variables when the defaults do not fit.

ODR_OT_XML   the EEBO-TCP XML of the 1609 OT vol. 1 (A11777.xml in the original-douay-rheims-ot repo)
ODR_TK_SPLIT the per-page Transkribus split made by `rh.py ocr-split` (one dir per book, <book>-NNN.tsv/.jpg)
ODR_OT_OCR   the per-page Vision/Tesseract OCR (<book>/<book>-NNN.<engine>.tsv)
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
DATA = os.path.join(REPO, 'static', 'data', 'odr-original')
BOOKS_JSON = os.path.join(REPO, 'wikisource', '1609-douai-ot-vol1', 'books.json')
PAGEMAPS = os.path.join(HERE, 'pagemaps')
XML = os.environ.get('ODR_OT_XML') or os.path.join(os.path.dirname(os.path.dirname(REPO)), 'original-douay-rheims-ot', 'A11777.xml')
TK = os.environ.get('ODR_TK_SPLIT') or os.path.expanduser('~/facsimiles/transkribus-ot/split')
OCR = os.environ.get('ODR_OT_OCR') or os.path.expanduser('~/facsimiles/transkribus-ot/pages')
