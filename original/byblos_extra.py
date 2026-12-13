from byblos_analysis import *
dm=mask(d,'d'); cm=mask(c,'c'); df=[sum(dm[:22],[]),sum(dm[22:],[])]; cf=[sum(cm[:13],[]),sum(cm[13:],[])]
for n in range(7,15):
 print(n,[(g,v) for g,v in grams(df,n).items() if v>1])
for g in [('E23','E7','A21','G13','G1','A10','E7','E23','B8','E18'),('A17','E5','G6','E8','G3','F5','E5','E6'),('G4','E8','B3','D4','A4','G8'),('A14','A18','B8','D3','D4','G6')]:
 print('seq',g)
 for name,rows,split in [('d',dm,22),('c',cm,13)]:
  for start,end in [(0,split),(split,len(rows))]:
   flat=sum(rows[start:end],[]); coords=[(i+1,j+1) for i in range(start,end) for j in range(len(rows[i]))];
   for _,i in positions([flat],g): print(name,coords[i-1],coords[i+len(g)-2],flat[max(0,i-4):i-1],flat[i+len(g)-1:i+len(g)+3])
# held-out shared n-grams against shuffled d; test both simple and pair-preserving Markov surrogate via shuffling outgoing edges? use simple only
rng=random.Random(44); ns=[3,4,5,6]; csets=[set(grams(cf,n)) for n in ns]; obs=[len(s & set(grams(df,n))) for s,n in zip(csets,ns)]; exceed=[0]*4; sums=[0]*4
flat=[x for r in df for x in r if not x.startswith('?')]
for _ in range(5000):
 rng.shuffle(flat); it=iter(flat); sim=[[x if x.startswith('?') else next(it) for x in r] for r in df]; vals=[len(s & set(grams(sim,n))) for s,n in zip(csets,ns)]
 for i,v in enumerate(vals): exceed[i]+=v>=obs[i]; sums[i]+=v
print('cross null',obs,[x/5000 for x in sums],exceed)
# candidate G13 X A10 Y across both
for name,rows in [('c',cf),('d',df)]:
 for r in rows:
  for i in range(len(r)-3):
   if r[i]=='G13' and r[i+2]=='A10': print(name,r[i:i+4])
