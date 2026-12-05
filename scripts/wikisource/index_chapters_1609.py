"""indexfix.py <index.raw> <out>: set every Chapters: link of the 1609 Index to the page holding {{Chapter|N|…}}."""
import re,json,sys
src,out=sys.argv[1:]; P='wikisource/1609-douai-ot-vol1/pages'
raw=open(src).read().split('\n')
books=json.load(open('wikisource/1609-douai-ot-vol1/books.json'))
heads={}
for b,c in books.items():
    if not (isinstance(c,dict) and 'first' in c): continue
    for n in range(c['first'],c['last']+1):
        for m in re.finditer(r'\{\{Chapter\|(\d+)\|',open(f'{P}/{n}.wiki').read()): heads.setdefault(b,{}).setdefault(int(m[1]),n)
alias={'iob':'job','iosue':'josue'}
cur=None; ch=[]
for i,l in enumerate(raw):
    m=re.match(r"'''(.+?)'''",l)
    if m: k=m[1].lower().replace(' ','-'); cur=alias.get(k,k); continue
    if 'Chapters:' in l:
        if cur not in heads: print('no heads for',cur); continue
        def f(m):
            want=heads[cur].get(int(m[2]))
            if want is None: print('missing',cur,m[2]); return m[0]
            if want!=int(m[1]): ch.append((cur,m[2],m[1],want))
            return f'[[Page:1609 Doway Old Testament.pdf/{want}|{m[2]}]]'
        new=re.sub(r'\[\[Page:1609 Doway Old Testament\.pdf/(\d+)\|(\d+)\]\]',f,l)
        have={int(x) for x in re.findall(r'\|(\d+)\]\]',l)}
        if have!=set(heads[cur]):
            print('rebuild',cur,'missing',sorted(set(heads[cur])-have))
            links=' · '.join(f'[[Page:1609 Doway Old Testament.pdf/{heads[cur][c]}|{c}]]' for c in sorted(heads[cur]))
            new=re.sub(r'Chapters: .*?(\}\}\s*)$',lambda m:'Chapters: '+links+m[1],l)
        raw[i]=new
        n_links=len(re.findall(r'\|\d+\]\]',l))
        if n_links!=len(heads[cur]): print('count',cur,n_links,len(heads[cur]))
open(out,'w').write('\n'.join(raw))
print(len(ch),'changed'); print([c for c in ch if c[3]<int(c[2])][:6])
