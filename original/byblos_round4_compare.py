import numpy as np
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
 from byblos_round4 import k,faces
from byblos_language_test import mp,idx,alphabet,ph,ug,model,score,arrays,corpus
from itertools import groupby
# Normalize Colless consonants to the comparative alphabet, vowel-only signs excluded.
def consonant(s):
 if s.startswith('sh'):return 'š'
 if s.startswith('h.'):return 'ḥ'
 if s.startswith('t.'):return 'ṭ'
 if s.startswith('`'):return 'ʿ'
 if s.startswith("'"):return "'"
 return s[0] if s[0] in idx else None
co={s:consonant(v.most_common(1)[0][0]) for s,v in k.items() if v}
common={s for s in co if co[s] in idx and s in mp}
ss=sorted(common); si={s:i for i,s in enumerate(ss)}
base={s:mp[s] for s in ss}; baal=base|{'G13':'b','B11':'ʿ','G1':'ʿ','A10':'l','G17':'t','E23':'g','B8':'b','E10':'l'}
date=base|{'D3':'b','E14':'š','E8':'n','G17':'t'}
keys={name:np.array([idx[m[s]] for s in ss]) for name,m in [('Cartwright',base),('Baalat',baal),('Colless',co),('Date',date)]}
a=[]
for fs in faces:
 seg=[list(g) for r in fs for valid,g in groupby(r,key=lambda x:x in si) if valid]; a.append(arrays(seg,lambda s:si[s]))
print('common signs',len(ss),'n-grams',[[len(x) for x in ar] for ar in a]); rng=np.random.default_rng(42); N=5000
for lang,txt in [('Phoenician',ph),('Ugaritic',ug)]:
 mod=model(txt)
 print(lang)
 for name,ke in keys.items():
  vals=[]
  for ar in a:
   ob=score(ke,ar,mod); null=np.array([score(rng.permutation(len(alphabet))[ke],ar,mod) for i in range(N)]); vals.append((round(ob,4),round((1+(null>=ob).sum())/(N+1),4)))
  print(name,vals)
 # Test date anchor by randomizing same 4 values (independent of date position masked from corpus)
 # Only c last line excluded; d entire tablet.
 positions=[ss.index(s) for s in ['D3','E14','E8','G17']]; ar=a[1]; b=keys['Cartwright']; o=score(keys['Date'],ar,mod)-score(b,ar,mod); ge=0
 for _ in range(N):
  r=b.copy();r[positions]=rng.integers(len(alphabet),size=4); ge+=score(r,ar,mod)-score(b,ar,mod)>=o
 print('date anchor improvement d',round(o,4),'p',(ge+1)/(N+1))
