import pandas as pd, unicodedata as u, numpy as np
from sacrebleu.metrics import BLEU, CHRF
N=lambda s: u.normalize('NFC',str(s)).strip()
# ── Extra checks on the Kothon external evaluation (length groups, copy baseline, sentence-level wins) ──
# Run from the repository root:  python scripts/kothon_checks.py
K='results/kothon/kothon_clean/'
P={m:pd.read_csv(f'{K}{m}/seed42_retrain/preds_kothon_clean_{m}.csv',keep_default_na=False) for m in ['BanglaT5','NLLB-200']}
a,b=P['BanglaT5'],P['NLLB-200']
print('same rows/order', (a.chittagonian==b.chittagonian).all(), (a.reference==b.reference).all(), len(a))
src=[N(x) for x in a.chittagonian]; ref=[N(x) for x in a.reference]
H={m:[N(x) for x in d.prediction] for m,d in P.items()}
for m,h in H.items():
    print(m,'BLEU %.2f chrF %.2f'%(BLEU().corpus_score(h,[ref]).score,CHRF().corpus_score(h,[ref]).score),
      'exact %.2f'%(100*np.mean(np.array(h)==np.array(ref))),'empty',sum(x=='' for x in h),
      'output==source %d'%sum(x==s for x,s in zip(h,src)))
print('copy BLEU %.2f chrF %.2f'%(BLEU().corpus_score(src,[ref]).score,CHRF().corpus_score(src,[ref]).score))
print('identical outputs T5=NLLB', sum(x==y for x,y in zip(H['BanglaT5'],H['NLLB-200'])))
print('src==ref rows', sum(s==r for s,r in zip(src,ref)))
n=np.array([len(s.split()) for s in src])
print('src mean %.2f median %d max %d'%(n.mean(),np.median(n),n.max()), 'ref mean %.2f'%np.mean([len(r.split()) for r in ref]))
print('rows >14 words (internal train max):',(n>14).sum(), ' >12 (test max):',(n>12).sum())
bk=[(1,3),(4,5),(6,7),(8,10),(11,14),(15,99)]
for lo,hi in bk:
    idx=np.where((n>=lo)&(n<=hi))[0]
    r=[ref[i] for i in idx]
    out=[f'{lo}-{hi} n={len(idx)}']
    for m in H:
        h=[H[m][i] for i in idx]
        out.append(f"{m} BLEU {BLEU().corpus_score(h,[r]).score:.1f} chrF {CHRF().corpus_score(h,[r]).score:.1f}")
    print(' | '.join(out))
# length ratio
for m in H:
    hl=np.array([len(x.split()) for x in H[m]]); rl=np.array([len(x.split()) for x in ref])
    print(m,'hyp words',hl.sum(),'ref words',rl.sum(),'ratio %.3f'%(hl.sum()/rl.sum()),'shorter sents',(hl<rl).sum())
# precomposed in Kothon clean
PRE=set('ড়ঢ়য়')
print('kothon refs raw with precomposed', sum(any(c in PRE for c in x) for x in a.reference), 'changed by NFC', sum(N(x)!=str(x).strip() for x in a.reference))
# sentence chrF wins
from sacrebleu.metrics import CHRF as C
c=C(); w=[0,0,0]
for x,y,r in zip(H['BanglaT5'],H['NLLB-200'],ref):
    sx=c.sentence_score(x,[r]).score; sy=c.sentence_score(y,[r]).score
    w[0 if sx>sy else 1 if sy>sx else 2]+=1
print('sentence chrF wins T5/NLLB/tie',w)
