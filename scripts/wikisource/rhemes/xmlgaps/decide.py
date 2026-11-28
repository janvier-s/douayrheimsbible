"""decide.py fill.json key.tsv dec.tsv out.json : readings -> letters per gap row."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fill as F
G = {g['id']: g for g in json.load(open(sys.argv[1]))}
key = {l.split('\t')[0]: l.split('\t')[1] for l in open(sys.argv[2]) if l.strip()}
out, manual, defer, bad = [], [], [], []
for l in open(sys.argv[3]):
    if not l.strip(): continue
    k, r = l.rstrip('\n').split('\t', 1)
    g = G[key[k]]
    if r == '?':
        defer.append(g['id']); continue
    if r.startswith('!'):
        manual.append({'id': g['id'], 'book': g['book'], 'pb': g['pb'], 'tok': g['tok'], 'L': g['L'][-3:], 'R': g['R'][:3], 'note': r[1:]}); continue
    tok = g['tok']
    m = F.tok_re(tok).fullmatch(r)
    if not m:
        rx0 = F.tok_re(tok).pattern.replace(r'(\S\u0304?)', r'(\S\u0304?|\u0304)')
        m = re.fullmatch(rx0, r)
    if not m:
        # allow a 1-letter gap that is empty in the print
        rx = F.tok_re(tok).pattern.replace(r'(\S̄?)', r'(\S̄?|)')
        m = re.fullmatch(rx, r)
    if not m:
        bad.append((k, tok, r)); continue
    out.append({'id': g['id'], 'tok': tok, 'gm': g['gm'], 'gaps': g['gaps'], 'letters': list(m.groups()), 'reading': r, 'how': 'scan'})
json.dump({'fills': out, 'manual': manual, 'defer': defer}, open(sys.argv[4], 'w'), ensure_ascii=False, indent=0)
print(len(out), 'fills', len(manual), 'manual', len(defer), 'deferred', len(bad), 'bad')
for b in bad: print('  bad', b)
