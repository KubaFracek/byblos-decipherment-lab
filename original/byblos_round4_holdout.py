import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
 from byblos_round4_compare import *
# independent ancient inscription, KAI 24 lines 1-10, DEAPS 11464; normalized damaged characters and final letter forms
he='''אנכ כלמו בר חי מלכ גבר על יאדי ובל פעל כנ במה ובל פעל וכנ אב חיא ובל פעל וכנ אח שאל ובל פעל ואנכ כלמו בר תמ מאש פעלת בל פעל הלפנימ כנ בת אבי במתכת מלכמ אדרמ וכל שלח יד ללחמ וכת ביד מלכמ כמאש אכלת זקנ וכמאש אכלת יד ואדר עלי מלכ דננימ ושכר אנכ עלי מלכ אשר עלמת יתנ בש וגבר בסות אנכ כלמו בר חיא ישבת על כסא אבי לפנ המלכמ הלפנימ יתלננ משכבמ כמ כלבמ ואנכ למי כת אב ולמי כת אמ'''
trans=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',"'bgdhwzḥṭyklmnsʿpṣqršt")); h=''.join(trans.get(x,' ') for x in he.translate(str.maketrans('ךםןףץ','כמנפצ')))
print('KAI24 consonants',len(h.replace(' ','')))
# compare independently collected corpus and date test with only truly changed positions
rng=np.random.default_rng(998)
for lang,txt in [('KAI24',[h]),('Phoenician without KAI4',ph[1:]),('KAI24 + Phoenician without KAI4',[h]+ph[1:])]:
 mod=model(txt); print(lang)
 for name,ke in keys.items():
  print(name,[round(score(ke,ar,mod),4) for ar in a])
 # date: three changed positions, not four (G17=t in baseline)
 pos=[ss.index(s) for s in ['D3','E14','E8']]; b=keys['Cartwright']; o=score(keys['Date'],a[1],mod)-score(b,a[1],mod); ge=0; N=10000
 for _ in range(N):
  r=b.copy();r[pos]=rng.integers(len(alphabet),size=3);ge+=score(r,a[1],mod)-score(b,a[1],mod)>=o
 print('date delta d',round(o,4),'p',(ge+1)/(N+1))
