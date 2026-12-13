from byblos_analysis import c,d,mask
from collections import Counter,defaultdict
import numpy as np
import re
# Colless's proposed syllabification, not a ground truth. Only lines with unambiguous one-to-one counts retained.
# https://cryptcracker.blogspot.com/2021/01/byblos-syllabic-texts.html
C={1:'ha bu la ni ni ti ru h.i ma tu shu tu ni ba ti mi m',3:"ma 'i ma wi shu ni bi hu 'i 'a ka yi na ma",4:'ba yi li ha ra ra ti ta ka yi na ma ba yi ta hu',5:'pa ma ta ba h.i mu t.u li ta ti bi ma li ha m',6:'shu tu sa ru bi ni hu mu sa ba ru ka yi na tu m',7:'`u bu du wu ma du ga wi ma ya ta sa `u bu du ma ni ni',8:'pa ti ru ni tu si t.u bu ba ta ta `u bu du ma mi',10:'ma ni bi ni hu mu sa ba ru ka yi na tu m',11:"pa ha h.i ni mi t.a bu du 'a ha sa sa nu tu 'a",13:"t.a shi tu m ma `u ta ma 'i h.i lu ti li su pa h.i"}
D={3:'`a bi ha `i la li ni pa ti sa ta ru ni',5:"ba 'i ba nu ma shi tu ya ba nu ma",11:"h.i ti ta li shi li ta ti ya 'i li la ha ki",13:'sa ma mu ra `a mu ru `i shi li ta ti',14:"ya 'i li la ti `a shu ya la nu lu mi ya",15:"da sha na ma 'i hu di 'u ba ru ka wa",17:"tu sa ta ru 'i ya `u bu du tu ni ya",18:'ba ti ya tu yi ba mi mu na tu `i',20:"ta ti ya ru ni 'u h.a `a ni ya ha",24:"sa ta ru ni 'u ya ta ta la ki ti ma",25:'li ta li ti h.a ta tu `i la ki ti ma',26:'ha ki `a ma ba si ti pa ti sa ta ru',27:"ni `u ma 'a ka wa na ma `u bu di",28:'za ku ta la ki ti ma za ku ta zu ya',29:"ru ni la ki ti ma na ma zi `u 'u ni",31:"bi ra ki t.u wu ma du ga la ha bu 'a",32:'bi t.a bu du sa nu bi tu ni bi ma nu',33:"ya ma sha du da bi 'a h.u sa pa yi",36:'ha li pi ma ti ma ra ha `a',37:"'a la du 'a 'i ma yi yi 'i la 'u",38:'ma la yi ki ni wu ma hu pi ta ni ta',39:"h.a wu bu ma ta h.u ba m ba wa 'i ni",40:"ta di m 'i ma la ki ti ya ma ha"}
def aligned(rows, readings):
 out=[]
 for n,st in readings.items():
  a,b=rows[n-1],st.split()
  if len(a)==len(b):out.extend(zip(a,b))
  else: print('excluded length mismatch',n,len(a),len(b))
 return [(a,b) for a,b in out if not a.startswith('?')]
def key(pairs):
 k=defaultdict(Counter)
 for a,b in pairs:k[a][b]+=1
 return k
def score(tr,te):
 k=key(tr); valid=[(s,v) for s,v in te if s in k]; exact=sum(k[s].most_common(1)[0][0]==v for s,v in valid)
 return exact,len(valid)
cp,dp=aligned(c,C),aligned(d,D)
print('aligned',len(cp),len(dp)); print('train c test d',score(cp,dp)); print('train d test c',score(dp,cp)); k=key(cp+dp)
for s in ('G13','B11','G1','A10','G17','E23','B8','E10','E6','B5','E8','E7','H1','B10','D4','D3','E14'):
 print(s,dict(k[s]))
# Test contextual similarity (left/right neighbours) between B11 and G1 after excluding repeated core G13 _ A10.
# Restrict to c vs d to avoid comparing same-text environments; exclude all target core positions.
cm,dm=mask(c,'c'),mask(d,'d')
faces=[[sum(cm[:13],[]),sum(cm[13:],[])],[sum(dm[:22],[]),sum(dm[22:],[])]]
def contexts(fs,s,exclude=True):
 res=Counter()
 for r in fs:
  for i,t in enumerate(r):
   if t!=s:continue
   l=r[i-1] if i else '?'; rr=r[i+1] if i+1<len(r) else '?'
   if exclude and l=='G13' and rr=='A10':continue
   if not l.startswith('?'):res['L',l]+=1
   if not rr.startswith('?'):res['R',rr]+=1
 return res
def overlap(a,b):
 return sum(min(v,b[k]) for k,v in a.items())
a=contexts(faces[0],'B11'); b=contexts(faces[1],'G1'); print('B11 G1 outside anchor',a,b,'overlap',overlap(a,b))
# Enumerate exact repeated sequences around hypothesized formula and compare with alternatives.
for s in ['B11','G1']:
 for f,fs in zip('cd',faces):
  for side,r in enumerate(fs):
   for i,x in enumerate(r):
    if x==s:print('context',s,f,side,i+1,' '.join(r[max(0,i-3):i]),'|',' '.join(r[i+1:i+4]))
