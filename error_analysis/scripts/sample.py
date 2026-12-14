# ── How the 100 sentences for the manual (native-speaker) error analysis were sampled ──
# 100 sentences, numpy seed 42, from the 551 test sentences where NOT all four models are exactly right.
# Run from the repository root:  python error_analysis/scripts/sample.py   (writes sample_idx.txt in the current folder)
from load import *
import numpy as np
cand=[i for i in range(len(Rf)) if not all(H[m][i]==Rf[i] for m in MS)]
idx=sorted(np.random.default_rng(42).choice(cand,100,replace=False).tolist())
open('sample_idx.txt','w').write(' '.join(map(str,idx)))
print(len(cand))
for k,i in enumerate(idx):
    print(f'#{k} [{i}] SRC: {S[i]}\n   REF: {Rf[i]}')
    for m,ab in zip(MS,['N','T','M','B']):
        print(f'   {ab}: {"=" if H[m][i]==Rf[i] else H[m][i]}')
