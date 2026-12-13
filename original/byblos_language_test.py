import numpy as np,json
from byblos_analysis import c,d,mask
from itertools import groupby
# Ancient text excerpts KAI 4, KAI 14; KTU 1.3 II, 1.4 V-VII, 1.6 II/VI.
ph=["bt zbny yḥmlk mlk gbl h't ḥwy kl mplt hbtm 'l y'rk bʿlšmm wbʿlt gbl wmpḥrt 'l gbl qdšm ymt yḥmlk wšntw ʿl gbl k mlk ṣdq wmlk yšr lpn 'l gbl qdšm h'", "byrḥ bl bšnt ʿsr w'rbʿ lmlky mlk 'šmnʿzr mlk ṣdnm bn mlk tbnt mlk ṣdnm dbr mlk 'šmnʿzr mlk ṣdnm l'mr ngzlt bl ʿty bn msk ymm 'zrm ytm bn 'lmt wškb 'nk bḥlt z wbqbr z", "škb z 'l ykn lm mškb 't rp'm w'l yqbr bqbr w'l ykn lm bn wzrʿ tḥtnm wysgrnm h'lnm hqdšm 't mmlkt 'dr 'š mšl bnm lqṣtnm 'yt mmlkt 'm 'dm h' 'š yptḥ ʿlt mškb z 'm 'š yš' 'yt ḥlt z w'yt zrʿ mmlt h' 'm 'dmm hmt 'l ykn lm šrš lmṭ wpr lmʿl wt'r bḥym tḥt šmš k 'nk nḥn ngzlt bl ʿty bn ms", "mlk tbnt mlk ṣdnm bn bn mlk 'šmnʿzr mlk ṣdnm w'my 'mʿštrt khnt ʿštrt rbtn hmlkt bt mlk 'šmnʿzr mlk ṣdnm 'm bnn 'yt bt", "'š bnn bt l'šmn šr qdš ʿn ydll bhr wyšbny šmm 'drm w'nḥn 'š bnn btm l'ln ṣdnm bṣdn 'rṣ ym bt lbʿl ṣdn wbt lʿštrt šm bʿl wʿd ytn ln 'dn mlkm 'yt d'r wypy 'rṣt dgn h'drt 'š bšd šrn lmdt ʿṣmt 'š pʿlt wyspnnm ʿlt gbl 'rṣ lknnm lṣdnm lʿlm qnmy 't kl mmlkt wkl 'dm 'l yptḥ ʿlty w'l yʿr ʿlty w'l yʿmsn bmškb z w'l yš' 'yt ḥlt mškby lm ysgrnm"]
ug=["whn 'nt tmtḫṣn bʿmq tṯtql bn qrytm tmḫṣ lỉm ḥpym tṯmṣ l'im šmm tḥtpn r'išm kṯr ṯšr 'l 'nh kpdm tḫtb kp km 'arbm kp mhr km gzrm ri'šm tḥthn tḥt-h kpm t'ṣrn b-ḫgr-h tk'in brk bdm ṣmdm 'nk bm'at mhr 'ap 'nt tb lbht-h tštql 'ilht lhkl-h wl tšb' tmtḫṣn bʿmq tṯtql bn qrytm tḫṭb ks'at l'alynm ṯlḥnt lṣb'im hdm l'ǧzrm m'id tmtḫṣ wtʿn tšytql wtdy ymlu kbdh bṣḥq lb 'nt šmḫt kbd 'nt tnṣr tk'in brk bdm ṣmdm 'nk bm'at mhr 'ady tšb' tmtḫṣn bbht tšytql bn ṯlḥnt ym'ṣi dm ṣmdm bbht tšpk šlm mn kpm tṭhṣ 'nt ydh btlt 'nt 'uṣb'th-h tṭhṣ dm ṣmdm byd-h m'at mhr b'uṣb'th-h", "ybn bt lbʿl km 'ilm wḥẓr kbn 'aṯrt 'arzm dlbnm ybl šrynm 'adrm yšt 'išt bbhtm nblt bhklm hn ym wṯn t'ikl 'išt bhtm ṯlṯ rbʿ ym t'ikl 'išt bhtm ḫmš ṯdṯ ym t'ikl 'išt bhtm mk bšbʿ ymm tphn 'išt bhtm nhlt bhklm thpk ksp lrqm ḫrṣ thpk llbnt yšmḫ 'al'iyn bʿl bty bnyt ksp hkly ḥrṣ ytb 'al'iyn bʿl mtk mlk la mlk drkth la drkth 'arṣ 'al 'ašlḥ bn 'il mt 'udd ydd 'il ǧzr yq'ar mt bnpšh ydd byrtm hh k 'ank 'amlk l'ilm ydšn 'ilm wanšm ydšbʿ hmlt 'arṣ", "ymm l'irḫm 'irḫm l'ušn't btlt 'nt tṯ'a-nn km lb 'alp bʿgl-h km lb ṯ'at b'imr-h km lb 'nt 'aṯr bʿl t'aḫd mt bn 'ilm bḥrb tbqʿ-nn bmṭr tdry-nn b'išt tšrp-nn brḥm tṭḥn-nn bšd tdrʿ-nn ṣprm t'ikl š'ir-h 'ǧnpm tklynn mnth bšbʿ šnt y'ny mt bn 'ilm l'al'iyn bʿl yša gh wyṣḥ 'lk bʿl bḫrb bq'tny bmṭr drytny b'išt šrptny brḥm ṭḥntny bšd dr'tny tn 'aḥd 'aḫk w'aklh 'ap 'ibr d'aṣpy 'z mt 'z bʿl yngḥn km rumm 'z mt 'z bʿl yṯtḳn km bṯnm 'z mt 'z bʿl ymsḫn km ssmm mt ql bʿl ql l'ln šmm tṣḥ lmt šmʿ 'il mt bn 'ilm 'ik ttḥ 'm 'al'iyn bʿl 'ik yšmʿk ṯr 'abk 'il ly'assy skkm dbt-k lyhtpk ks'a mlk-k lyṯbr ḫṭ mṯpṭ-k gyr mt bn 'ilm y'irra ydd 'il ǧzr yṯb bʿl lksi mlk-h lnḥt lkḥt drkth"]
alphabet="'bgdhwzḥṭyklmnsʿpṣqršt"; A=len(alphabet); idx={x:i for i,x in enumerate(alphabet)}
replace=str.maketrans({'ʾ':"'",'ṯ':'t','ḏ':'d','ḫ':'ḥ','ǧ':'ʿ','ġ':'ʿ','ẓ':'ṣ','ḳ':'q','ỉ':"'",'a':"'",'i':"'",'u':"'"})
groups={'h':'E7','ḥ':'E8 A14 A18 A13 D1','w':'G8 I3 B11 E20 A520 G5','k':'E22 E5 G1 E11 E23 B10','t':'G6 G17 H6 A5555','r':'D3 E6 A16 F3 E13','m':'B13 G3 E14 E1 E2 B12','l':'D4 D2 D6 D8 D7','š':'F5 D9 A21 G12 E26 F4','b':'F1 G13 A15 C2 A20 H1','d':'B3 E15 D5 E17 E18 F2','ṣ':'G4 E9','p':'B8 B9 B7','n':'A10 E10 A3 A9 A4 A6','g':'E19 B5 H5','s':'G7 F6','ʿ':'A17 A12 E3',"'":"A8 A8'"}
mp={s:x for x,ss in groups.items() for s in ss.split()}; signs=sorted(mp); si={s:i for i,s in enumerate(signs)}; key=np.array([idx[mp[s]] for s in signs]); alt=key.copy()
for s,x in {'G13':'b','B11':'ʿ','G1':'ʿ','A10':'l','G17':'t','E23':'g','B8':'b','E10':'l'}.items():alt[si[s]]=idx[x]
def segments(rows,cut):return [list(g) for face in [sum(rows[:cut],[]),sum(rows[cut:],[])] for valid,g in groupby(face,key=lambda x:x in si) if valid]
def arrays(segs,mapper=lambda x:si[x]):return [np.array([[mapper(x) for x in s[i:i+n]] for s in segs for i in range(len(s)-n+1)],dtype=int).reshape(-1,n) for n in (1,2,3)]
C=arrays(segments(mask(c,'c'),13)); D=arrays(segments(mask(d,'d'),22))
def corpus(txt):return [[x for x in t.lower().translate(replace) if x in idx] for t in txt]
def model(txt):
 ar=arrays(corpus(txt),lambda x:idx[x]); out=[]
 for n,aa in enumerate(ar,1):
  co=np.full((A,)*n,0.5); np.add.at(co,tuple(aa.T),1); out.append(np.log2(co/co.sum(axis=-1,keepdims=True)))
 return out
def score(k,ar,mod):return sum(w*float(np.mean(m[tuple(k[a].T)])) for w,a,m in zip((.15,.35,.5),ar,mod))
rng=np.random.default_rng(814)
def perm_test(k,ar,mod,N=5000):
 obs=score(k,ar,mod); vals=np.array([score(rng.permutation(A)[k],ar,mod) for _ in range(N)])
 return round(obs,4),round(float(vals.mean()),4),round((1+(vals>=obs).sum())/(N+1),5)
def optimize(train,test,mod,base,restarts=12,steps=2500):
 allres=[]
 for j in range(restarts):
  p=rng.permutation(A) if j else np.arange(A); v=score(p[base],train,mod); best=(v,p.copy())
  for i in range(steps):
   x,y=rng.choice(A,2,replace=False); p[x],p[y]=p[y],p[x]; nv=score(p[base],train,mod); temp=.18*(1-i/steps)+.005
   if nv>=v or rng.random()<np.exp((nv-v)/temp):v=nv
   else:p[x],p[y]=p[y],p[x]
   if v>best[0]:best=(v,p.copy())
  allres.append((best[0],score(best[1][base],test,mod),best[1]))
 return max(allres,key=lambda v:v[0]),allres
if __name__=='__main__':
 print('Known signs',len(signs),'alphabet',A,'windows',[(len(x),len(y)) for x,y in zip(C,D)],flush=True); report={}
 for name,txt in [('Phoenician',ph),('Ugaritic',ug)]:
  mod=model(txt); print('\n',name,'corpus consonants',sum(map(len,corpus(txt))),flush=True)
  for label,k in [('Cartwright',key),('strict anchors',alt)]:print(label,'c',perm_test(k,C,mod),'d',perm_test(k,D,mod),flush=True)
  m2=model(txt[:-1]); true=arrays(corpus(txt[-1:]),lambda x:idx[x]); print('positive control',perm_test(np.arange(A),true,m2),flush=True)
  for lab,tr,te in [('d->c',D,C),('c->d',C,D)]:
   (a,b,p),res=optimize(tr,te,mod,key); print(lab,'train/test',round(a,4),round(b,4),'test baseline',round(score(key,te,mod),4),'key',''.join(alphabet[i] for i in p),flush=True)
   print('restarts within .02 of best',sum(x>=a-.02 for x,_,_ in res),'test range',round(min(y for _,y,_ in res),4),round(max(y for _,y,_ in res),4),flush=True)
   report[name+' '+lab]={'train':a,'test':b,'mapping':{s:alphabet[p[key[si[s]]]] for s in signs},'train_scores':[x for x,_,_ in res],'test_scores':[y for _,y,_ in res]}
 with open('/mnt/data/byblos_language_keys.json','w') as f:json.dump(report,f,ensure_ascii=False,indent=2)
