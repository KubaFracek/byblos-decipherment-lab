from byblos_language_test import *
# Exclude ALL windows touching signs whose values were changed. This measures only unchanged key and is identical by construction.
# More useful: exclude exact occurrences of proposed names, preserving other contexts for changed signs.
patterns=[['G13','B11','A10','G17'],['G13','G1','A10','G17'],['E23','B8','E10']]
def redact(segs):
 out=[]; count=0
 for s in segs:
  hit=set()
  for p in patterns:
   for j in range(len(s)-len(p)+1):
    if s[j:j+len(p)]==p:hit.update(range(j,j+len(p)));count+=1
  out.extend(list(g) for k,g in groupby(range(len(s)),lambda i:i not in hit) if k for g in [[s[i] for i in g]])
 return arrays(out),count
for name,rows,cut in [('c',mask(c,'c'),13),('d',mask(d,'d'),22)]:
 ar,n=redact(segments(rows,cut)); print(name,'redacted',n,'remaining',len(ar[0]))
 for lng,txt in [('Phoenician without KAI4',ph[1:]),('Ugaritic',ug)]:
  m=model(txt); print(lng,'orig',perm_test(key,ar,m),'anchors',perm_test(alt,ar,m))
  # Matched changes: random assignments to the same 6 modified signs, while all other signs stay fixed.
  changed=np.flatnonzero(key!=alt); v=score(alt,ar,m)-score(key,ar,m); null=[]
  for _ in range(5000):
   k=key.copy(); k[changed]=rng.integers(A,size=len(changed)); null.append(score(k,ar,m)-score(key,ar,m))
  print('delta',round(v,5),'matched random edits p',round((1+sum(x>=v for x in null))/5001,5),'mean',round(float(np.mean(null)),5))
# Key agreement between independently optimized tablets.
with open('/mnt/data/byblos_language_keys.json') as f: res=json.load(f)
for name in ['Phoenician','Ugaritic']:
 a=res[name+' d->c']['mapping']; b=res[name+' c->d']['mapping']; agree=[s for s in signs if a[s]==b[s]]; print(name,'agreement',len(agree),'of',len(signs),agree)
# print unsegmented direct anchor key outputs to inspect whether coherent text results
for name,rows in [('c',c),('d',d)]:
 print(name,'anchor transliteration')
 for i,r in enumerate(rows):print(i+1,' '.join(alphabet[alt[si[s]]] if s in si else '?' for s in r))
