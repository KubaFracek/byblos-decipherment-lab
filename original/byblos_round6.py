import numpy as np, collections as C, itertools, contextlib, io
from scipy.special import gammaln
from byblos_analysis import c,d,mask
from byblos_language_test import ph,ug,idx,alphabet,mp,model,score,arrays,replace
with contextlib.redirect_stdout(io.StringIO()):
 from byblos_round4 import k,faces
rng=np.random.default_rng(42)
texts=[[list(g) for r in fs for ok,g in itertools.groupby(r,lambda x:not x.startswith('?')) if ok] for fs in faces]; vocab=sorted(set(sum(sum(texts,[]),[]))); V=len(vocab); ids={s:i for i,s in enumerate(vocab)}; X=[[np.array([ids[x] for x in r]) for r in ts] for ts in texts]
print('DATA', [sum(map(len,t)) for t in texts],V,flush=True)
def alt(ts):
 out=C.defaultdict(set); stem=C.defaultdict(set)
 for r in ts:
  for i in range(len(r)-2):stem[tuple(r[i:i+2])].add(r[i+2])
 for s,ends in stem.items():
  for a,b in itertools.combinations(sorted(ends),2):out[a,b].add(s)
 return out
def astat(ts):
 a,b=map(alt,ts);return max((min(len(a[p]),len(b[p])) for p in a.keys()&b.keys()),default=0)
def euler(r):
 adj=C.defaultdict(list)
 for a,b in zip(r,r[1:]):adj[a].append(b)
 for v in adj.values():rng.shuffle(v)
 path=[];st=[r[0]]
 while st:
  if adj[st[-1]]:st.append(adj[st[-1]].pop())
  else:path.append(st.pop())
 return path[::-1]
a,b=map(alt,texts); shared=sorted(a.keys()&b.keys(),key=lambda p:(min(len(a[p]),len(b[p])),len(a[p])+len(b[p]),p),reverse=True)
print('KOBER pairs',len(shared));
for p in shared[:5]:print(p,sorted(a[p]),sorted(b[p]))
obs=astat(texts);null=[astat([[euler(r) for r in ts] for ts in texts]) for i in range(1000)];print('KOBER max min',obs,'null mean',np.mean(null),'p',(1+sum(x>=obs for x in null))/1001,flush=True)
f=[np.bincount(np.concatenate(t),minlength=V) for t in X]
def logm(x,a):return gammaln(V*a)-gammaln(x.sum()+V*a)+np.sum(gammaln(x+a)-gammaln(a))
for a in [.1,.5,1,2]:print('BAYES log10 BF common/separate',a,(logm(f[0]+f[1],a)-logm(f[0],a)-logm(f[1],a))/np.log(10))
pairs=lambda ts:np.array([(a,b) for r in ts for a,b in zip(r,r[1:])])
def baselines(tr,te):
 f=np.bincount(np.concatenate(tr),minlength=V)+.5;u=f/f.sum();p=np.zeros((V,V));np.add.at(p,tuple(pairs(tr).T),1);p=(p+5*u)/(p.sum(1,keepdims=True)+5)
 return [-np.log2(u[np.concatenate(te)]).mean(),(-np.log2(p[tuple(pairs(te).T)]).sum()-sum(np.log2(u[r[0]]) for r in te))/sum(map(len,te))]
def fb(r,pi,T,E,back=False):
 b=E[:,r].T;n=len(r);q=np.zeros_like(b);z=np.zeros(n);q[0]=pi*b[0];z[0]=q[0].sum();q[0]/=z[0]
 for i in range(1,n):q[i]=(q[i-1]@T)*b[i];z[i]=q[i].sum();q[i]/=z[i]
 ll=np.log(z).sum()
 if not back:return ll
 w=np.ones_like(b)
 for i in range(n-2,-1,-1):w[i]=T@(b[i+1]*w[i+1])/z[i+1]
 g=q*w;g/=g.sum(1,keepdims=True);xi=np.einsum('ti,ij,tj->ij',q[:-1],T,(b[1:]*w[1:])/z[1:,None]);return ll,g,xi
for i in [0,1]:
 tr,te=X[i],X[1-i];print('HMM train',i,'baselines',baselines(tr,te))
 for S in [2,3,4]:
  fit=[]
  for seed in range(3):
   rr=np.random.default_rng(200+seed);pi=rr.dirichlet(np.ones(S));T=rr.dirichlet(np.ones(S),size=S);E=rr.dirichlet(np.ones(V),size=S)
   for ep in range(20):
    p=np.ones(S)*.5;t=np.ones((S,S))*.5;e=np.ones((S,V))*.3
    for r in tr:
     ll,g,xi=fb(r,pi,T,E,True);p+=g[0];t+=xi
     for j in range(S):np.add.at(e[j],r,g[:,j])
    pi=p/p.sum();T=t/t.sum(1,keepdims=True);E=e/e.sum(1,keepdims=True)
   val=lambda ts:-sum(fb(r,pi,T,E) for r in ts)/sum(map(len,ts))/np.log(2)
   fit.append((val(tr),val(te),E.copy()))
  best=min(fit,key=lambda x:x[0]);print('HMM',S,'train/test bits',best[:2],'state top',[[vocab[z] for z in np.argsort(e)[-5:][::-1]] for e in best[2]])
print('HMM done',flush=True)
from byblos_language_test import C as AC,D as AD,key as base
AR=[AC,AD];A=len(alphabet);mod=model(ph[:-1]);identity=np.arange(A)
for i in [0,1]:
 tr,te=AR[i],AR[1-i];runs=[]
 for seed in range(3):
  rr=np.random.default_rng(55+seed);pop=[identity.copy()]+[rr.permutation(A) for _ in range(39)]
  def fitness(p):return score(p[base],tr,mod)
  for gen in range(65):
   elite=sorted(pop,key=fitness,reverse=True)[:8];pop=elite.copy()
   while len(pop)<40:
    p,q=elite[rr.integers(8)],elite[rr.integers(8)];a,b=sorted(rr.choice(A+1,2,replace=False));child=np.full(A,-1);child[a:b]=p[a:b];rest=[x for x in q if x not in child];child[child<0]=rest;x,y=rr.choice(A,2,replace=False);child[x],child[y]=child[y],child[x];pop.append(child)
  p=max(pop,key=fitness);runs.append((fitness(p),score(p[base],te,mod),p))
 best=max(runs,key=lambda v:v[0]);print('GENETIC train',i,'baseline',score(base,tr,mod),score(base,te,mod),'best',best[:2],'test range',[r[1] for r in runs])
print('GENETIC done',flush=True)
freq=C.Counter(AC[0].flatten());groups=[]
for j,n in freq.most_common():
 if base[j] not in groups:groups.append(base[j])
 if len(groups)==6:break
for i in [0,1]:
 out=[]
 for perm in itertools.permutations(groups):
  p=np.arange(A);p[groups]=perm;a=p[base];out.append((score(a,AR[i],mod),score(a,AR[1-i],mod),perm))
 best=max(out,key=lambda x:x[0]);print('BRUTE',i,'groups',[alphabet[g] for g in groups],'best',best[:2],'baseline',score(base,AR[i],mod),score(base,AR[1-i],mod),'test percentile',sum(r[1]<=best[1] for r in out)/len(out))
print('END',flush=True)
