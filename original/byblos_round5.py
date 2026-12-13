import contextlib,io,math,random,itertools,collections as C
import numpy as np
from byblos_analysis import c,d,mask
from byblos_language_test import ph,ug,alphabet,idx,mp,model,score,arrays,replace
with contextlib.redirect_stdout(io.StringIO()):
 from byblos_round4 import k,faces
# Conservative manual crosswalk from figures 23a, 26a-b and 29 of Vita & Zamora 2018.
# Consonants only. Visual correspondence is not proof of inherited sound.
hoch={'A12':'ʿ','D3':'b','D5':'d','A10':'n','E1':'b','E3':'ʿ','E19':'g','E6':'l','F6':'d','G6':'k','D4':'t','A16':'r','B3':'s'}
morenz={'D3':'b','D5':'ḥ','B5':'k','E20':'l','C2':'m','A10':'n','A12':'ʿ','A16':'r','A15':'š','G17':'t','B9':'s','E3':'q'}
# Only use unambiguous or relatively clear visual matches. A10/D3 etc still hypothetical.
def cons(s):
 if s.startswith('sh'):return 'š'
 if s.startswith('h.'):return 'ḥ'
 if s.startswith('t.'):return 'ṭ'
 if s.startswith('`'):return 'ʿ'
 if s.startswith("'"):return "'"
 return s[0] if s[0] in idx else None
co={s:cons(v.most_common(1)[0][0]) for s,v in k.items() if v}; co={s:v for s,v in co.items() if v in idx}
common=sorted(set(mp)&set(co)); ids={s:i for i,s in enumerate(common)}
base={s:mp[s] for s in common}; baal=base|{'G13':'b','B11':'ʿ','G1':'ʿ','A10':'l','G17':'t','E23':'g','B8':'b','E10':'l'}
keys={'Cartwright':base,'Baalat':baal,'Colless':co,'Cartwright+Hoch':base|hoch,'Cartwright+Morenz':base|morenz,'Colless+Hoch':co|hoch,'Colless+Morenz':co|morenz}
# Continuous readable segments, unknown signs are barriers. Fixed common sign coverage.
def segs(fs,allowed):return [list(g) for r in fs for ok,g in itertools.groupby(r,key=lambda x:x in allowed) if ok]
ars=[arrays(segs(fs,ids),lambda s:ids[s]) for fs in faces]
rng=np.random.default_rng(501); N=3000
print('ICONOGRAPHIC ANCHORS',hoch,morenz,sep='\n')
for lang,txt in [('Phoenician',ph),('Ugaritic',ug)]:
 m=model(txt);print('\n',lang)
 for name,ka in keys.items():
  a=np.array([idx[ka[s]] for s in common]); print(name, [round(score(a,ar,m),5) for ar in ars])
 # same-sign randomization, same multiset of proposed phonemes (shuffle only changed positions)
 for old,new in [('Cartwright','Cartwright+Hoch'),('Colless','Colless+Hoch'),('Cartwright','Cartwright+Morenz'),('Colless','Colless+Morenz')]:
  a=np.array([idx[keys[old][s]] for s in common]); b=np.array([idx[keys[new][s]] for s in common]); changed=np.flatnonzero(a!=b)
  obs=sum(score(b,ar,m)-score(a,ar,m) for ar in ars)/2
  if len(changed)<2:continue
  null=[]
  for i in range(N):
   x=a.copy();x[changed]=rng.permutation(b[changed]);null.append(sum(score(x,ar,m)-score(a,ar,m) for ar in ars)/2)
  print('anchor',old,new,'changed',len(changed),'delta',round(obs,5),'p',round((1+sum(x>=obs-1e-12 for x in null))/(N+1),4))
# Independent word-level scoring (not character n-grams); dynamic-programming best segmentation.
# Unknown character penalty fixed BEFORE scoring; real held-out controls and reverse text.
def words(t):return [''.join(x for x in w.lower().translate(replace) if x in idx) for w in t.split()]
def dictionary(txt):
 f=C.Counter(w for t in txt for w in words(t) if len(w)>=2); total=sum(f.values());return {w:math.log2((v+.25)/(total+.25*len(f))) for w,v in f.items()}
def bestseg(s,dic,pen=5.5):
 n=len(s); dp=[-1e9]*(n+1);dp[0]=0;prev=[None]*(n+1)
 for i in range(n):
  if dp[i]-pen>dp[i+1]:dp[i+1]=dp[i]-pen;prev[i+1]=(i,'?'+s[i])
  for j in range(i+2,min(n,i+12)+1):
   w=s[i:j]
   if w in dic and dp[i]+dic[w]>dp[j]:dp[j]=dp[i]+dic[w];prev[j]=(i,w)
 out=[];j=n
 while j: i,w=prev[j];out.append(w);j=i
 return dp[n],list(reversed(out))
def lexscore(strings,dic):
 vals=[bestseg(s,dic) for s in strings];n=sum(map(len,strings));return sum(v for v,_ in vals)/n,sum(len(w) for _,ws in vals for w in ws if not w.startswith('?'))/n
# Test lexicon trained on other reference passages, true controls as sanity check.
for lang,txt in [('Phoenician',ph),('Ugaritic',ug)]:
 dic=dictionary(txt[:-1]); true=''.join(words(txt[-1])); print('\nLEX',lang,'dictionary',len(dic),'true control',lexscore([true],dic),'reverse',lexscore([true[::-1]],dic))
 for name,ka in keys.items():
  out=[]
  for fs in faces:
   ss=[''.join(ka[s] for s in seg) for seg in segs(fs,ids)]; out.append((tuple(round(x,4) for x in lexscore(ss,dic)),tuple(round(x,4) for x in lexscore([s[::-1] for s in ss],dic))))
  print(name,out)
# Test whether proposed allographs improve held-out prediction of ACTUAL unmerged next signs.
# Collapse only the previous sign, retain same output space; hierarchical smoothing.
# Exclude every occurrence of target formula with 2 signs either side to avoid circularity.
patterns=[('bird-name',('G7',None,'D3','E11','F3'),('A3','A4','A9')),('Baalat',('G13',None,'A10'),('B11','G1'))]
flat=[r for fs in faces for r in fs]; symbols=sorted({x for r in flat for x in r if not x.startswith('?')}); V=len(symbols)
def clean(r,pat,group):
 r=r.copy(); bad=set()
 for i in range(len(r)-len(pat)+1):
  if all((r[i+j] in group if x is None else r[i+j]==x) for j,x in enumerate(pat)):
   bad.update(range(max(0,i-2),min(len(r),i+len(pat)+2)))
 for i in bad:r[i]='?'
 return r
def pairs(r):return [(x,y) for x,y in zip(r,r[1:]) if x in symbols and y in symbols]
def eval_group(folds,g):
 def cls(x):return '@' if x in g else x
 diff=0;n=0
 for j,test in enumerate(folds):
  tr=sum([p for i,p in enumerate(folds) if i!=j],[]); freq=C.Counter(y for _,y in tr); total=sum(freq.values()); old=C.Counter(tr); ot=C.Counter(x for x,y in tr);new=C.Counter((cls(x),y) for x,y in tr);nt=C.Counter(cls(x) for x,y in tr)
  for x,y in test:
   if x not in g:continue
   prior=(freq[y]+.5)/(total+.5*V);p=(old[x,y]+5*prior)/(ot[x]+5);q=(new[cls(x),y]+5*prior)/(nt[cls(x)]+5);diff+=math.log2(q/p);n+=1
 return diff/n if n else 0,n
for label,pat,g in patterns:
 print('\nGROUP',label,g)
 for exc in (False,True):
  ff=[clean(r,pat,g) if exc else r for r in flat]; folds=[pairs(r) for r in ff]; folds += [pairs(r[::-1]) for r in []] # forward only
  obs,n=eval_group(folds,g); rev,nn=eval_group([pairs(r[::-1]) for r in ff],g)
  print('exclude anchor',exc,'forward bits/event',round(obs,4),'n',n,'backward',round(rev,4),'n',nn)
print('\nPARTIAL NEW INSCRIPTION e: visually secure subset from fig. 13. Unknown signs intentionally not filled.')
print('line1 A17 B3 ? E4 ? ? A17 ?; line2 ? E3 E18 ?; line3 E19 x5 (numeral hypothesis)')
# External (non-peer-reviewed) hypothesis: d has phrase-rich lines 1–30 and a different coda 31–41.
# Replicate on independent Dunand transcriptions. Count coverage by exact repeated 3..6-grams within lines.
def repeat_coverage(rows,minn=3,maxn=6):
 ng=C.Counter(tuple(r[i:i+n]) for r in rows for n in range(minn,maxn+1) for i in range(len(r)-n+1) if not any(x.startswith('?') for x in r[i:i+n]))
 out=[]
 for r in rows:
  hit=set()
  for n in range(minn,maxn+1):
   for i in range(len(r)-n+1):
    if ng[tuple(r[i:i+n])]>1:hit.update(range(i,i+n))
  out.append((len(hit),sum(not x.startswith('?') for x in r)))
 return np.array(out)
print('\nCODA hypothesis externally specified split after line 30:')
rng=np.random.default_rng(2026)
for n in (3,4,5):
 ar=repeat_coverage(mask(d,'d'),n,6)
 rate=lambda z: z[:,0].sum()/z[:,1].sum()
 obs=rate(ar[:30])-rate(ar[30:]); vals=[]
 for _ in range(10000):
  b=ar[rng.permutation(len(ar))];vals.append(rate(b[:30])-rate(b[30:]))
 print('minimum',n,'coverage body/coda',round(rate(ar[:30]),4),round(rate(ar[30:]),4),'p',round((1+sum(x>=obs-1e-12 for x in vals))/10001,5),'counts',ar[:30].sum(0),ar[30:].sum(0))
