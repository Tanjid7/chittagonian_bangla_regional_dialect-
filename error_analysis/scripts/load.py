import pandas as pd, re, unicodedata as u
MS=['NLLB-200','BanglaT5','mT5-Small','Bangla-BERT2BERT']
import os, sys
R=os.environ.get('PREDS_DIR', 'results/internal_test/')   # folder with preds_*.csv (run from the repository root)
def rd(tag,m): return pd.read_csv(f'{R}preds_{tag}_{m}.csv',keep_default_na=False)
d={m:rd('finetuned',m) for m in MS}
z={m:rd('zeroshot',m) for m in MS}
src=d['NLLB-200'].chittagonian.tolist(); ref=d['NLLB-200'].reference.tolist()
for m in MS:
    for D in (d,z):
        assert D[m].chittagonian.tolist()==src and D[m].reference.tolist()==ref, m
P={m:d[m].prediction.tolist() for m in MS}; Z={m:z[m].prediction.tolist() for m in MS}
nf=lambda s:u.normalize('NFC',str(s)).strip()
S=[nf(s) for s in src]; Rf=[nf(r) for r in ref]; H={m:[nf(p) for p in P[m]] for m in MS}; HZ={m:[nf(p) for p in Z[m]] for m in MS}
PUN=re.compile(r'[।॥,;:!?\.\'"“”‘’\-–—()\[\]]')
def tok(s): return PUN.sub(' ',s).split()
