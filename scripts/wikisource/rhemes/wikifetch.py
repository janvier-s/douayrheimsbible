"""Fetch live Page: wikitext and revision metadata from en.wikisource.

usage: rh.py fetch FIRST-LAST OUT_DIR [--index Index_title.pdf] [--delay S]
Writes OUT_DIR/<n>.wiki (live text), OUT_DIR/revs.json ({n: {revid, user, timestamp, comment}})
and prints which pages differ from wikisource/1582-rhemes-nt/pages. Read-only, no login needed.
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import paths, text

API = 'https://en.wikisource.org/w/api.php'
UA = 'douay-rheims-wikisource-tools/0.1 (page proofreading helper)'
ROOT = paths.WS
INDEX = '1582_Rhemes_New_Testament.pdf'
BATCH_SIZE = 50


def get(params, retries=5):
    """Read-only MediaWiki API GET with polite retry/backoff, HTTP 429 Retry-After handling, and maxlag."""
    q = {**params, 'format': 'json', 'formatversion': 2, 'maxlag': 5}
    url = API + '?' + urllib.parse.urlencode(q)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.load(r)
            if isinstance(data, dict) and data.get('error', {}).get('code') == 'maxlag':
                if attempt == retries - 1:
                    return data
                time.sleep(3 * (attempt + 1))
                continue
            return data
        except urllib.error.HTTPError as e:
            if attempt == retries - 1 or (e.code != 429 and e.code < 500):
                raise
            ra = e.headers.get('Retry-After') if e.headers else None
            wait = float(ra) if (ra and ra.isdigit()) else 5 * (attempt + 1)
            time.sleep(min(wait, 60))
        except (ConnectionResetError, urllib.error.URLError, TimeoutError):
            if attempt == retries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def fetch(nums, index=INDEX, delay=0.5, batch_size=25):
    """Batch-fetch latest revision content + metadata for page numbers `nums`."""
    out = {}
    for i in range(0, len(nums), batch_size):
        chunk = nums[i:i + batch_size]
        titles = '|'.join(f'Page:{index}/{n}' for n in chunk)
        d = get({
            'action': 'query',
            'prop': 'revisions',
            'rvprop': 'ids|content|timestamp|user|comment',
            'rvslots': 'main',
            'titles': titles,
        })
        for p in d.get('query', {}).get('pages', []):
            n = int(p['title'].rsplit('/', 1)[1])
            if 'missing' in p or not p.get('revisions'):
                out[n] = None
                continue
            r = p['revisions'][0]
            out[n] = {
                'text': r['slots']['main']['content'],
                'revid': r['revid'],
                'parentid': r.get('parentid', 0),
                'user': r['user'],
                'timestamp': r['timestamp'],
                'comment': r.get('comment', ''),
            }
        if delay and i + batch_size < len(nums):
            time.sleep(delay)
    return out


def fetch_heads(nums, index=INDEX, delay=0.2, batch_size=BATCH_SIZE):
    """Fast metadata-only batch scan of latest revision per page (50 titles/request).

    Returns {page_num: None | {revid, parentid, user, timestamp, comment, size}}.
    """
    out = {}
    for i in range(0, len(nums), batch_size):
        chunk = nums[i:i + batch_size]
        titles = '|'.join(f'Page:{index}/{n}' for n in chunk)
        d = get({
            'action': 'query',
            'prop': 'revisions',
            'rvprop': 'ids|timestamp|user|comment|size',
            'titles': titles,
        })
        for p in d.get('query', {}).get('pages', []):
            n = int(p['title'].rsplit('/', 1)[1])
            if 'missing' in p or not p.get('revisions'):
                out[n] = None
                continue
            r = p['revisions'][0]
            out[n] = {
                'revid': r['revid'],
                'parentid': r.get('parentid', 0),
                'user': r['user'],
                'timestamp': r['timestamp'],
                'comment': r.get('comment', ''),
                'size': r.get('size', 0),
            }
        if delay and i + batch_size < len(nums):
            time.sleep(delay)
    return out


def fetch_history(page, index=INDEX, stop_revid=0, since=None, limit=50, max_revs=200, delay=0.2):
    """Fetch revision history (newest first) with content for one page down to stop_revid.

    Includes the revision matching stop_revid (when reached) so callers have the `before` baseline.
    """
    title = f'Page:{index}/{page}'
    revs = []
    rvcontinue = None
    while len(revs) < max_revs:
        params = {
            'action': 'query',
            'prop': 'revisions',
            'rvprop': 'ids|user|timestamp|comment|content',
            'rvslots': 'main',
            'rvlimit': min(limit, max_revs - len(revs)),
            'titles': title,
        }
        if rvcontinue:
            params['rvcontinue'] = rvcontinue
        d = get(params)
        pages = d.get('query', {}).get('pages', [])
        if not pages or 'missing' in pages[0]:
            return []
        batch = pages[0].get('revisions', [])
        if not batch:
            break
        reached_stop = False
        for r in batch:
            content = r.get('slots', {}).get('main', {}).get('content', '')
            item = {
                'revid': r['revid'],
                'parentid': r.get('parentid', 0),
                'user': r['user'],
                'timestamp': r['timestamp'],
                'comment': r.get('comment', ''),
                'content': content,
            }
            revs.append(item)
            if stop_revid and r['revid'] <= stop_revid:
                reached_stop = True
                break
            if since and r['timestamp'] < since:
                reached_stop = True
                break
        if reached_stop or 'continue' not in d or 'rvcontinue' not in d['continue']:
            break
        rvcontinue = d['continue']['rvcontinue']
        if delay:
            time.sleep(delay)
    return revs


def fetch_revids(revids, delay=0.2, batch_size=25):
    """Fetch content + metadata for specific revision IDs. Returns {revid: {revid, parentid, user, timestamp, comment, content}}."""
    ids = [int(r) for r in revids if int(r) > 0]
    out = {}
    for i in range(0, len(ids), batch_size):
        chunk = ids[i:i + batch_size]
        d = get({
            'action': 'query',
            'prop': 'revisions',
            'rvprop': 'ids|user|timestamp|comment|content',
            'rvslots': 'main',
            'revids': '|'.join(str(x) for x in chunk),
        })
        for p in d.get('query', {}).get('pages', []):
            for r in p.get('revisions', []):
                out[r['revid']] = {
                    'revid': r['revid'],
                    'parentid': r.get('parentid', 0),
                    'user': r['user'],
                    'timestamp': r['timestamp'],
                    'comment': r.get('comment', ''),
                    'content': r.get('slots', {}).get('main', {}).get('content', ''),
                }
        if delay and i + batch_size < len(ids):
            time.sleep(delay)
    return out


norm = text.pagequality_blank_user


def _parse_pages(spec):
    nums = []
    for part in spec.split(','):
        if '-' in part:
            a, b = map(int, part.split('-', 1))
            nums.extend(range(a, b + 1))
        else:
            nums.append(int(part))
    return nums


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    index = INDEX
    delay = 0.5
    pos = []
    it = iter(argv)
    for a in it:
        if a == '--index':
            index = next(it)
        elif a == '--delay':
            delay = float(next(it))
        else:
            pos.append(a)
    if len(pos) < 2:
        print(__doc__)
        return 2
    nums = _parse_pages(pos[0])
    out = Path(pos[1])
    out.mkdir(parents=True, exist_ok=True)
    live = fetch(nums, index=index, delay=delay)
    revs, differ = {}, []
    for n, v in live.items():
        if v is None:
            print(f'{n}: not on Wikisource yet')
            continue
        (out / f'{n}.wiki').write_text(v['text'])
        revs[n] = {k: v[k] for k in ('revid', 'parentid', 'user', 'timestamp', 'comment')}
        if index == INDEX:
            ours = ROOT / 'pages' / f'{n}.wiki'
            if ours.exists() and norm(ours.read_text()) != norm(v['text']):
                differ.append(n)
    (out / 'revs.json').write_text(json.dumps(revs, indent=1))
    print(f'{len(revs)} live pages fetched; {len(differ)} differ from ours: {differ}')
    return 0
