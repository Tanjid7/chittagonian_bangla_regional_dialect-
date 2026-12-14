# ── Automatic error analysis on all 650 test sentences (NFC), from the saved predictions ──
# Run from the repository root:  python error_analysis/scripts/auto.py /tmp/ea_out/
# Writes: length_buckets_NFC_test650.csv, edit_profile_NFC_test650.csv, top_words.json, nllb_vs_banglat5.json, zeroshot_behaviour.csv
from load import *
import sacrebleu, difflib, numpy as np, json, collections, os, sys
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
n=len(Rf); L=np.array([len(tok(s)) for s in S])
bk=lambda k:'1-3' if k<=3 else '4-5' if k<=5 else '6-7' if k<=7 else '8+'
B=np.array([bk(k) for k in L]); rng=np.random.default_rng(42)
rows=[]
for b in ['1-3','4-5','6-7','8+']:
    idx=np.where(B==b)[0]; row={'src_len_bucket':b,'n':len(idx)}
    for m in MS:
        h=[H[m][i] for i in idx]; r=[Rf[i] for i in idx]
        row[m+'_BLEU']=round(sacrebleu.corpus_bleu(h,[r]).score,2)
        bs=[]
        for _ in range(1000):
            j=rng.integers(0,len(idx),len(idx)); bs.append(sacrebleu.corpus_bleu([h[k] for k in j],[[r[k] for k in j]]).score)
        row[m+'_BLEU_CI95']=f'[{np.percentile(bs,2.5):.1f}, {np.percentile(bs,97.5):.1f}]'
        row[m+'_chrF']=round(sacrebleu.corpus_chrf(h,[r]).score,2)
        row[m+'_exact%']=round(np.mean([a==c for a,c in zip(h,r)])*100,1)
    rows.append(row)
lb=pd.DataFrame(rows); lb.to_csv(OUT+'length_buckets_NFC_test650.csv',index=False); print(lb.T)
RV=set(w for r in Rf for w in tok(r))
NEG={'না','নি','নেই','নাই','নয়'}
NUK=set('ড়ঢ়য়়')
prof=[];top={}
for m in MS:
    om=ad=sb=reft=hypt=rep=copy=reord=sh=lo=neg=0; omw=collections.Counter(); cw=collections.Counter()
    nk=[0,0]; nn=[0,0]
    for s,r,h in zip(S,Rf,H[m]):
        st,rt,ht=tok(s),tok(r),tok(h); reft+=len(rt); hypt+=len(ht)
        for op,i1,i2,j1,j2 in difflib.SequenceMatcher(a=rt,b=ht,autojunk=False).get_opcodes():
            if op=='delete': om+=i2-i1; omw.update(rt[i1:i2])
            elif op=='insert': ad+=j2-j1
            elif op=='replace':
                k=min(i2-i1,j2-j1); sb+=k; om+=max(0,(i2-i1)-k); ad+=max(0,(j2-j1)-k)
        if any(ht[i]==ht[i+1] for i in range(len(ht)-1)) and not any(rt[i]==rt[i+1] for i in range(len(rt)-1)): rep+=1
        c=[w for w in ht if w in st and w not in RV]
        if c: copy+=1; cw.update(c)
        if ht!=rt and sorted(ht)==sorted(rt): reord+=1
        sh+=len(ht)<len(rt); lo+=len(ht)>len(rt)
        neg+=(len(NEG&set(rt))>0)!=(len(NEG&set(ht))>0)
        hs=collections.Counter(ht)
        for w in rt:
            t=nk if (set(w)&NUK) else nn
            t[1]+=1
            if hs[w]>0: t[0]+=1; hs[w]-=1
    prof.append({'model':m,'ref_words':reft,'hyp_words':hypt,'omitted_per100':round(om/reft*100,1),'added_per100':round(ad/reft*100,1),
      'substituted_per100':round(sb/reft*100,1),'sent_shorter_than_ref':sh,'sent_longer_than_ref':lo,'sent_with_new_repetition':rep,
      'sent_with_copied_dialect_word':copy,'sent_pure_reorder':reord,'sent_negation_mismatch':neg,
      'recall_words_with_nukta%':round(nk[0]/nk[1]*100,1),'nukta_words':f'{nk[0]}/{nk[1]}','recall_words_without_nukta%':round(nn[0]/nn[1]*100,1),'non_nukta_words':f'{nn[0]}/{nn[1]}'})
    top[m]={'top_omitted':omw.most_common(15),'top_copied_dialect':cw.most_common(15)}
pf=pd.DataFrame(prof); pf.to_csv(OUT+'edit_profile_NFC_test650.csv',index=False); print(pf.T)
json.dump(top,open(OUT+'top_words.json','w'),ensure_ascii=False,indent=1)
for m in MS: print(m,top[m])
a,b=H['NLLB-200'],H['BanglaT5']
ca=np.array([sacrebleu.sentence_chrf(x,[r]).score for x,r in zip(a,Rf)]); cb=np.array([sacrebleu.sentence_chrf(x,[r]).score for x,r in zip(b,Rf)])
cmp={'identical_outputs':sum(x==y for x,y in zip(a,b)),'NLLB_better':int((ca>cb+1e-9).sum()),'T5_better':int((cb>ca+1e-9).sum()),'same_chrF':int((abs(ca-cb)<1e-9).sum()),
 'both_exact':sum(x==r and y==r for x,y,r in zip(a,b,Rf)),'only_NLLB_exact':sum(x==r and y!=r for x,y,r in zip(a,b,Rf)),'only_T5_exact':sum(y==r and x!=r for x,y,r in zip(a,b,Rf))}
orc=[x if p>=q else y for x,y,p,q in zip(a,b,ca,cb)]
cmp['oracle_BLEU']=round(sacrebleu.corpus_bleu(orc,[Rf]).score,2); cmp['oracle_chrF']=round(sacrebleu.corpus_chrf(orc,[Rf]).score,2)
cmp['no_model_exact']=sum(all(H[m][i]!=Rf[i] for m in MS) for i in range(n)); cmp['all4_exact']=sum(all(H[m][i]==Rf[i] for m in MS) for i in range(n))
cmp['all4_identical']=sum(len({H[m][i] for m in MS})==1 for i in range(n))
for bb in ['1-3','4-5','6-7','8+']:
    ix=B==bb; cmp[f'len{bb}_NLLB_better']=int((ca[ix]>cb[ix]+1e-9).sum()); cmp[f'len{bb}_T5_better']=int((cb[ix]>ca[ix]+1e-9).sum())
# two-sided paired bootstrap NLLB - T5
d={'BLEU':[],'chrF':[]}; rng=np.random.default_rng(42)
for _ in range(1000):
    ix=rng.integers(0,n,n); r=[Rf[i] for i in ix]; x=[a[i] for i in ix]; y=[b[i] for i in ix]
    d['BLEU'].append(sacrebleu.corpus_bleu(x,[r]).score-sacrebleu.corpus_bleu(y,[r]).score)
    d['chrF'].append(sacrebleu.corpus_chrf(x,[r]).score-sacrebleu.corpus_chrf(y,[r]).score)
for k,v in d.items():
    v=np.array(v); cmp[f'boot_{k}_mean_diff']=round(v.mean(),2); cmp[f'boot_{k}_CI95']=str(np.percentile(v,[2.5,97.5]).round(2).tolist())
    cmp[f'boot_{k}_p_one_sided']=round(float((v<=0).mean()),3); cmp[f'boot_{k}_p_two_sided']=round(float(min(1,2*min((v<=0).mean(),(v>=0).mean()))),3)
json.dump(cmp,open(OUT+'nllb_vs_banglat5.json','w'),indent=1); print(cmp)
# zero-shot behaviour
zs=[]
for m in MS:
    h=HZ[m]; c=collections.Counter(h)
    zs.append({'model':m,'empty':sum(x=='' for x in h),'identical_to_source':sum(x==s for x,s in zip(h,S)),'has_extra_id':sum('extra_id' in x for x in h),
     'distinct_outputs':len(c),'most_common_output':c.most_common(1)[0][0][:60],'most_common_count':c.most_common(1)[0][1],
     'mean_words':round(np.mean([len(tok(x)) for x in h]),2),'non_bangla_script_outputs':sum(bool(x) and not any('ঀ'<=ch<='৿' for ch in x) for x in h)})
zf=pd.DataFrame(zs); zf.to_csv(OUT+'zeroshot_behaviour.csv',index=False); print(zf.T)
print('copy-source NFC BLEU',round(sacrebleu.corpus_bleu(S,[Rf]).score,2),'chrF',round(sacrebleu.corpus_chrf(S,[Rf]).score,2),'src==ref',sum(s==r for s,r in zip(S,Rf)))
print('bucket n', collections.Counter(B))
