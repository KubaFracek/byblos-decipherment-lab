from byblos_analysis import *
from itertools import groupby
from statistics import mean
from collections import defaultdict, Counter
from random import Random

def segments(rows, cut):
 return [list(g) for face in [sum(rows[:cut],[]),sum(rows[cut:],[])] for valid,g in groupby(face,key=lambda x:not x.startswith('?')) if valid]
C=segments(mask(c,'c'),13); D=segments(mask(d,'d'),22)
def euler_shuffle(s,rng):
 adj=defaultdict(list)
 for a,b in zip(s,s[1:]): adj[a].append(b)
 for a in adj:rng.shuffle(adj[a])
 stack=[s[0]]; out=[]
 while stack:
  a=stack[-1]
  if adj[a]:stack.append(adj[a].pop())
  else:out.append(stack.pop())
 return out[::-1]
def repeats(segs,n):return sum(v*(v-1)//2 for v in grams(segs,n).values())
ns=range(3,9); obs=[repeats(D,n) for n in ns]; csets=[set(grams(C,n)) for n in ns]; cross=[len(s&set(grams(D,n))) for s,n in zip(csets,ns)]; rng=Random(431); sims=[]; cs=[]
for i in range(10000):
 x=[euler_shuffle(s,rng) for s in D]
 if i==0:assert grams(x,2)==grams(D,2)
 sims.append([repeats(x,n) for n in ns]); cs.append([len(s&set(grams(x,n))) for s,n in zip(csets,ns)])
for i,n in enumerate(ns):
 a=[v[i] for v in sims]; b=[v[i] for v in cs]; print(n,obs[i],round(mean(a),4),max(a),(1+sum(v>=obs[i] for v in a))/10001,cross[i],round(mean(b),4),max(b),(1+sum(v>=cross[i] for v in b))/10001)
# exact positions and continuations (avoid interpreting context as words)
for name,rows,cut in [('c',mask(c,'c'),13),('d',mask(d,'d'),22)]:
 for start,end in [(0,cut),(cut,len(rows))]:
  s=sum(rows[start:end],[]); coords=[(i+1,j+1) for i in range(start,end) for j in range(len(rows[i]))]
  for pattern in [('E23','B8','E10'),('G13',),('B10','H1','D4'),('E6','B5','E8'),('G7','C2','A17')]:
   for _,i in positions([s],pattern):
    p=i-1; print(name,coords[p], ' '.join(s[max(0,p-3):p]),'|',' '.join(pattern),'|',' '.join(s[p+len(pattern):p+len(pattern)+4]))
