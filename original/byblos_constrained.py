from byblos_language_test import *
# Fix the two putative proper names; test whether the remaining assignments converge.
fixed={si[s] for s in ['G13','B11','G1','A10','G17','E23','B8','E10']}
free=np.array([i for i in range(len(signs)) if i not in fixed]);
# Fit by swapping sound values of two non-anchor signs. This preserves the number of signs per consonant.
def fit(tr,te,m,starts=10,steps=4000):
 res=[]
 for j in range(starts):
  k=alt.copy(); k[free]=rng.permutation(k[free]) if j else k[free]; v=score(k,tr,m); best=(v,k.copy())
  for i in range(steps):
   x,y=rng.choice(free,2,replace=False)
   if k[x]==k[y]:continue
   k[x],k[y]=k[y],k[x]; nv=score(k,tr,m); temp=.09*(1-i/steps)+.003
   if nv>=v or rng.random()<np.exp((nv-v)/temp):v=nv
   else:k[x],k[y]=k[y],k[x]
   if v>best[0]:best=v,k.copy()
  res.append((best[0],score(best[1],te,m),best[1]))
 return max(res,key=lambda t:t[0]),res
out={}
for lang,txt in [('Phoenician',ph),('Ugaritic',ug)]:
 m=model(txt); print(lang,flush=True); runs=[]
 for label,tr,te in [('d->c',D,C),('c->d',C,D)]:
  (v,h,k),rr=fit(tr,te,m); runs.append(k); print(label,'fit',round(v,5),'heldout',round(h,5),'fixed baseline',round(score(alt,te,m),5),'test range',round(min(t[1] for t in rr),5),round(max(t[1] for t in rr),5),flush=True)
  out[lang+' '+label]={'key':{s:alphabet[k[si[s]]] for s in signs},'train':v,'test':h}
 # agreement on 69 free signs; restrict to signs present in both tablets
 common=set(C[0].ravel())&set(D[0].ravel())-fixed
 print('agreement free all',sum(runs[0][free]==runs[1][free]),len(free),'common free',sum(runs[0][i]==runs[1][i] for i in common),len(common),flush=True)
 for r in d[26:30]: print(' '.join(alphabet[runs[0][si[s]]] if s in si else '?' for s in r),flush=True)
with open('/mnt/data/byblos_constrained_keys.json','w') as f:json.dump(out,f,ensure_ascii=False,indent=2)
