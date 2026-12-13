import numpy as np, collections as C, itertools, contextlib, io, torch
from torch import nn
from byblos_analysis import c,d,mask
from byblos_language_test import ph,ug,idx,alphabet,mp,model,score,arrays,replace
with contextlib.redirect_stdout(io.StringIO()):
 from byblos_round4 import k,faces
rng=np.random.default_rng(42);torch.set_num_threads(1)
texts=[[list(g) for r in fs for ok,g in itertools.groupby(r,lambda x:not x.startswith('?')) if ok] for fs in faces];vocab=sorted(set(sum(sum(texts,[]),[])));V=len(vocab);ids={s:i for i,s in enumerate(vocab)};X=[[np.array([ids[x] for x in r]) for r in ts] for ts in texts];pairs=lambda ts:np.array([(a,b) for r in ts for a,b in zip(r,r[1:])]);
# GNN: reconstruct held-out edges from graph, evaluate full other tablet. Train same graph subset for baselines.
class Net(nn.Module):
 def __init__(self):
  super().__init__();self.enc=nn.Linear(3*V,32);self.out=nn.Linear(32,V)
 def forward(self,P,Q):
  z=torch.cat([torch.eye(V),P,Q],dim=1);return self.out(torch.relu(self.enc(z)))
for i in [0,1]:
 tr,te=pairs(X[i]),pairs(X[1-i]);res=[]
 for seed in range(5):
  rr=np.random.default_rng(seed);torch.manual_seed(seed);perm=rr.permutation(len(tr));g,labels=tr[perm[:int(.7*len(tr))]],tr[perm[int(.7*len(tr)):]];ct=np.zeros((V,V));np.add.at(ct,tuple(g.T),1);prior=(np.bincount(g[:,1],minlength=V)+.5);prior/=prior.sum();base=(ct+5*prior)/(ct.sum(1,keepdims=True)+5); P=torch.tensor(ct/np.maximum(1,ct.sum(1,keepdims=True)),dtype=torch.float32); Q=torch.tensor(ct.T/np.maximum(1,ct.T.sum(1,keepdims=True)),dtype=torch.float32);net=Net();opt=torch.optim.AdamW(net.parameters(),lr=.025,weight_decay=.05); x,y=torch.tensor(labels.T,dtype=torch.long)
  for ep in range(80):
   opt.zero_grad();out=net(P,Q);loss=nn.functional.cross_entropy(out[x],y);loss.backward();opt.step()
  with torch.no_grad():pred=net(P,Q).softmax(1).numpy();pred=.75*pred+.25*prior
  res.append([-np.log2(prior[te[:,1]]).mean(),-np.log2(base[tuple(te.T)]).mean(),-np.log2(pred[tuple(te.T)]).mean()])
 print('GNN train',i,'mean',np.mean(res,axis=0),'runs',res,flush=True)
# candidate paleographic priors transcribed earlier; compare on reserved reference passage, not genuinely new tablets

def cons(s):
 for a,b in [('sh','š'),('h.','ḥ'),('t.','ṭ'),('`','ʿ'),("'","'")]:
  if s.startswith(a):return b
 return s[0]
co={s:cons(v.most_common(1)[0][0]) for s,v in k.items()};co={s:v for s,v in co.items() if v in idx}
hoch={'A12':'ʿ','D3':'b','D5':'d','A10':'n','E1':'b','E3':'ʿ','E19':'g','E6':'l','F6':'d','G6':'k','D4':'t','A16':'r','B3':'s'};morenz={'D3':'b','D5':'ḥ','B5':'k','E20':'l','C2':'m','A10':'n','A12':'ʿ','A16':'r','A15':'š','G17':'t','B9':'s','E3':'q'}
common=sorted(set(mp)&set(co));si={s:i for i,s in enumerate(common)}; A=len(alphabet)
keys={'Cartwright':mp,'Colless':co,'Colless+Hoch':co|hoch,'Colless+Morenz':co|morenz,'Cartwright+Hoch':mp|hoch,'Cartwright+Morenz':mp|morenz,'Baalat':mp|{'G13':'b','B11':'ʿ','G1':'ʿ','A10':'l','G17':'t','E23':'g','B8':'b','E10':'l'}}
segments=[[[si[x] for x in g] for r in ts for ok,g in itertools.groupby(r,lambda x:x in si) if ok] for ts in texts];AR=[arrays(ts,lambda x:x) for ts in segments];kk={n:np.array([idx[v[s]] for s in common]) for n,v in keys.items()}
for lang,ref in [('PH',ph),('UG',ug)]:
 m=model(ref[-1:]);print('PALEO',lang,[(n,*(round(score(a,t,m),4) for t in AR)) for n,a in kk.items()])
print('PALEO agreements',[(s,hoch[s]) for s in sorted(hoch.keys()&morenz.keys()) if hoch[s]==morenz[s]],'conflicts',[(s,hoch[s],morenz[s]) for s in sorted(hoch.keys()&morenz.keys()) if hoch[s]!=morenz[s]],flush=True)
# Lexical matches min 3 consonants, remove words shared between samples; independent calibration on true text.
def words(t):return [''.join(x for x in w.lower().translate(replace) if x in idx) for s in t for w in s.split()]
lex=[set(w for w in words(t[:-1]) if len(w)>=3) for t in [ph,ug]];lex=[lex[0]-lex[1],lex[1]-lex[0]]
def coverage(strings,dic):
 hits=0;n=0;ws=C.Counter();lens=set(map(len,dic))
 for st in strings:
  dp=[0]*(len(st)+1);path=[None]*(len(st)+1)
  for j in range(1,len(st)+1):
   dp[j]=dp[j-1];path[j]=(j-1,None)
   for l in lens:
    if j>=l and st[j-l:j] in dic and dp[j-l]+l>dp[j]:dp[j]=dp[j-l]+l;path[j]=(j-l,st[j-l:j])
  j=len(st)
  while j:
   j,w=path[j]
   if w:ws[w]+=1
  hits+=dp[-1];n+=len(st)
 return hits/n,ws
def decode(segs,key):return [''.join(alphabet[key[x]] for x in s) for s in segs]
for label,dic,ref in zip(['PH','UG'],lex,[ph,ug]):
 print('LEX',label,len(dic),'true held-out',coverage([''.join(words(ref[-1:]))],dic)[0]);
 for n,a in kk.items():print(n,[coverage(decode(t,a),dic)[0] for t in segments])
 a=kk['Colless+Hoch'];obs,ws=coverage(decode(segments[1],a),dic);null=[coverage(decode(segments[1],rng.permutation(A)[a]),dic)[0] for _ in range(500)];print('LEX fixed Colless+Hoch d',obs,'p',(1+sum(x>=obs for x in null))/501,'words',ws)
print('END')
