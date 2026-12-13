import re, collections as C, math, random
# Sign IDs manually copied from https://www.abjads.org/html/data/text-version-dunand.txt
# uncertain signs retained as barriers, first two disputed IDs in line d1 masked
raw_c='''D2 B8 E6 G8 G8 E8 A3 E14 E7 G17 G13 G17 G8 D3 E8 E15 E22
D3 E14 E8 E7 E18 E6 ?6 B3 G8 G13 B11 A10 G17 E22
E7 F5 E7 E13 F1 G8 E1 D1 F5 A21 G13 B11 A10 E7
D3 B11 E5 D2 A16 A16 E8 D4 G13 B11 A10 E7 D3 B11 D4 D1
G4 E7 G6 D3 E14 B9 A18 E5 G6 E8 E1 E7 E5 D2 E22
F1 G17 B3 A3 E1 G8 D1 B9 B3 D3 A3 G13 B11 A10 G17 E22
E23 B8 E10 E20 E7 E10 E19 E13 E7 G3 D4 B3 E23 B8 E10 E7 G8 G8
G4 E8 A3 G8 G17 A14 A18 B8 D3 D4 G6 E23 B8 E10 E7 E15
D3 E8 E2 E7 D3 B11 E8 D3 H5 A520 G12 A3 E7 G12 E5 G8
E7 G8 E1 G8 D1 B9 B3 D3 A3 G13 B11 A10 G17 E22
G4 D2 E14 G8 E15 E26 B8 E10 E1 A21 D2 B3 B3 A8 G17 A21
E1 E7 A8' E7 A15 E10 D5 A16 E14 ?2 G6 F5 D3 E5 E17 D1
F2 A17 G17 E22 E7 E23 G6 E7 F5 E14 F3 E8 E5 D8 G4 E14
I3 E14 E10 E14 D1 F5 A21 D3 G17 B9 A13
D3 E14 E8 G17 ?9 ?10 E19 E19 E19 E19 E19 E19 E19'''
raw_d='''D2 E23 E18 G7 A9 D3 E11 F3 F5 A21 H6 D9
B8 E7 G6 E8 E6 B5 E8 G3 G17 D2 E11 D2 B5
A12 E1 D2 E11 E6 E5 G8 G4 E8 B3 D4 A4 G8
D4 E14 E8 C2 E6 B5 G12 G3 E7 C2
D3 F5 D3 A6 E7 A17 G17 G3 D3 A6 E7
E6 F5 E14 E18 G3 D2 G17 B13 G1 A16 E8 D4
?7 G1 A10 E7 D3 D9 G8 G8 G6 G4 G13 G1
?1 G3 H6 B13 G1 A16 G7 D6 A15 E7 G6
?8 E8 D4 G13 G1 A10 E7 E6 D1 G3 D2
?3 G7 A4 D3 E11 F3 E5 A5555 D4 E5 E10 B7
E14 E8 G6 E5 A17 E5 G6 E8 G3 F5 E5 E6 D2 B5
A20 D9 G4 E8 B3 B5 A4 F5 E5 F5 C2 D1 F3 E14
B3 E7 C2 A16 A12 C2 A4 E11 A17 E5 G6 E8
G3 F5 E5 E6 E8 A12 F1 G3 E6 A6 F3 A20 G3
D5 A15 A10 E7 F5 D1 E18 D9 D3 A3 G13 G1
A10 G17 E11 E18 B13 G1 F5 A14 A18 B8 D3 D4 G6
E17 B3 D4 E9 F5 G3 E23 B8 E10 G17 G8 G3
D3 E8 G3 G17 B11 D3 A20 C2 A10 G17 E11
?5 G1 D9 G17 G7 A3 D3 E11 F3 F5 D9
D4 E8 G3 A4 G8 D9 D7 A12 G8 G3 D2
B8 D2 E11 C2 A4 E1 E23 E7 A21
G13 G1 A10 E7 E23 B8 E18 F6 B12 A17 E5
B5 E8 F1 G3 G17 D2 E11 F4 E10 G4 E8
B3 D4 A4 G8 D9 G3 G6 G6 E6 B5 E8 E7
E5 G6 E5 E8 D6 D4 G17 E11 E6 B5 E8 E7
D2 B5 A12 E7 D3 A14 E8 G4 E8 B3 G6 A4
G8 E23 E7 A21 G13 G1 A10 E7 E23 B8 E18
B10 H1 D4 E6 B5 E8 E7 B10 H1 D4 A13 G3
A3 G8 E6 B5 E8 E7 A10 E7 F6 E23 D9 G8
A14 E10 A18 G17 D9 E23 B8 E10 G17 G8 G13 G1
E1 A16 B5 A18 E20 E7 E10 E19 E6 D2 B8 A21
E1 E26 B8 E10 B3 A6 E1 G17 G8 E1 E7 A6
G3 E7 A15 E10 D5 E1 A21 G7 B3 G4 B11
D3 A12 E8 D1 A13 E7 E6 B5 B9
A16 A17 E6 D9 E7 D2 E14 G17 B11
D2 E5 E3 E7 E8 E7 A16 D2 A12
A21 E6 E10 A21 F5 E7 B11 B11 F5 E6 D9
E7 E6 B11 B5 G8 E20 E7 D1 E3 G6 G8 G6
D6 G5 B8 E7 D4 G7 D3 E22 D3 G1 F5 G8
G6 E18 E22 F5 E7 E6 B5 E8 G3 E7 D2
E8 G7 C2 A17'''
c=[s.split() for s in raw_c.splitlines()]; d=[s.split() for s in raw_d.splitlines()]
def mask(rows, tablet):
    out=[r.copy() for r in rows]
    if tablet=='d': out[0][1:3]=['?','?']
    if tablet=='c': out[-1][-7:]=['?']*7 # likely numerals
    return out

def grams(rows,n):
    return C.Counter(tuple(r[i:i+n]) for r in rows for i in range(len(r)-n+1) if not any(x.startswith('?') for x in r[i:i+n]))
def positions(rows,g):
    return [(j+1,i+1) for j,r in enumerate(rows) for i in range(len(r)-len(g)+1) if tuple(r[i:i+len(g)])==g]

def summary(rows):
    f=grams(rows,1); N=sum(f.values()); H=-sum(v/N*math.log2(v/N) for v in f.values()); print('tokens total, known, types, entropy, IC',sum(map(len,rows)),N,len(f),H,sum(v*(v-1) for v in f.values())/(N*(N-1))); print(f.most_common(12))

def stat(rows):
    return tuple(sum(v*(v-1)//2 for v in grams(rows,n).values()) for n in (2,3,4,5,6))
def perm_test(rows, B=5000):
    rng=random.Random(42); flat=[x for r in rows for x in r if not x.startswith('?')]; obs=stat(rows); counts=[0]*len(obs); totals=[0]*len(obs); maxs=[0]*len(obs)
    for _ in range(B):
        rng.shuffle(flat); it=iter(flat); sim=[[x if x.startswith('?') else next(it) for x in r] for r in rows]; vals=stat(sim)
        for i,v in enumerate(vals): counts[i]+=v>=obs[i]; totals[i]+=v; maxs[i]=max(maxs[i],v)
    print('observed',obs,'null mean',[round(t/B,3) for t in totals],'null max',maxs,'p',[(x+1)/(B+1) for x in counts])

if __name__=='__main__':
    print('c'); cm=mask(c,'c'); summary(cm); print('d'); dm=mask(d,'d'); summary(dm); print('d repetitions within lines'); perm_test(dm)
    for n in (3,4,5,6,7,8):
        print('n=',n)
        for g,v in grams(dm,n).most_common(10):
            if v>1: print(' '.join(g),v,positions(dm,g))
    # continuous text, but break at uncertain positions; do not join faces
    df=[sum(dm[:22],[]),sum(dm[22:],[])]; cf=[sum(cm[:13],[]),sum(cm[13:],[])]; print('d continuous'); perm_test(df)
    for n in (4,5,6,7,8,9):
        overlap=grams(df,n).keys() & grams(cf,n).keys(); print('cross',n,[(g,grams(df,n)[g],grams(cf,n)[g]) for g in sorted(overlap)])
    for g,v in grams(df,6).most_common(10):
        if v>1: print('6gram',g,v)
    for g in [('G13','G1','A10'),('G13','B11','A10'),('E6','B5','E8','E7'),('E23','B8','E10'),('G13','G1','A10','E7','E23','B8','E18')]:
        print('context',g)
        for name,rows in [('c',cf),('d',df)]:
            for k,i in positions(rows,g):
                r=rows[k-1]; j=i-1; print(name,k,i,' '.join(r[max(0,j-3):j]),'|',' '.join(g),'|',' '.join(r[j+len(g):j+len(g)+4]))
