# Chittagonian → Standard Bangla Machine Translation Benchmark

This repository has the code, data splits, model predictions, scores and human error annotations for our study on translating the **Chittagonian dialect** into **Standard Bangla**.

> **Paper:** in preparation. TODO: add title, authors, venue and link when it is published.

We fine-tune four pre-trained models on the **same** frozen train / validation / test split, decode them in the **same** way (beam search 4, max length 64) and score them with the **same** metrics (sacreBLEU, chrF, ROUGE-L, BERTScore) after Unicode NFC normalisation:

| Model | Hugging Face ID |
|---|---|
| mT5-Small | `google/mt5-small` |
| BanglaT5 | `csebuetnlp/banglat5` |
| NLLB-200 (distilled, 600M) | `facebook/nllb-200-distilled-600M` |
| Bangla-BERT2BERT | encoder-decoder built from `sagorsarker/bangla-bert-base` |

We also test the two best models on an **external** test set (Kothon, 7,993 sentence pairs from a different source).

---

## 1. Main results

### Internal test set (650 sentence pairs, NFC-normalised, seed 42)

| Model | BLEU [95% CI] | chrF | ROUGE-L | BERTScore F1 | Exact match | Zero-shot BLEU | Best epoch |
|---|---|---|---|---|---|---|---|
| NLLB-200 | **79.32** [76.72, 81.75] | **90.17** | **90.39** | **98.33** | 62.9% | 2.74 | 4 |
| BanglaT5 | 77.94 [75.51, 80.35] | 88.86 | 90.14 | 98.21 | 61.4% | 0.06 | 6 |
| mT5-Small | 66.71 [63.85, 69.51] | 82.65 | 84.74 | 97.24 | 46.6% | 0.01 | 9 |
| Bangla-BERT2BERT | 43.76 [40.61, 46.92] | 59.16 | 74.97 | 94.62 | 22.0% | 0.00 | 7 |
| Copy the input (baseline) | 4.00 | 32.18 | – | – | – | – | – |

Sources: `results/internal_test/all_results_v5.csv` (notebook 99) and `results/extra_checks/pairwise_bootstrap_nfc_output.txt` (exact match, copy baseline).

**Is NLLB-200 really better than BanglaT5?** Paired bootstrap (1,000 resamples), two-sided p-values:

| Comparison | BLEU difference | p (two-sided) | chrF difference | p (two-sided) |
|---|---|---|---|---|
| NLLB-200 vs BanglaT5 | +1.37 | 0.19 (not significant) | +1.31 | 0.014 |
| every other pair | – | 0.002 | – | 0.002 |

So on the internal test set the two best models are **very close**: the BLEU difference is not significant, and the chrF difference is small. The other differences are clear.

### External test set: Kothon (7,993 sentence pairs, NFC-normalised)

| Model | BLEU [95% CI] | chrF [95% CI] |
|---|---|---|
| BanglaT5 | **35.36** [34.63, 36.06] | **67.61** [67.10, 68.11] |
| NLLB-200 | 29.42 [28.70, 30.10] | 64.00 [63.45, 64.52] |
| Copy the input (baseline) | 17.82 | 54.63 |

BanglaT5 − NLLB-200: BLEU +5.95, chrF +3.60, both p = 0.002 (two-sided, 1,000 resamples, the smallest p this test can give).
**The ranking reverses on the external data.** Both checkpoints were checked before this test: re-translating the internal test set gave 100% identical outputs and matching file hashes (`results/kothon/checkpoint_verification_summary.csv`).

Scores are much lower on Kothon because its sentences are longer (mean 7.4 vs 5.4 words) and come from a different source and annotators. See `results/extra_checks/kothon_checks_output.txt` for length groups.

---

## 2. What is in this repository

```
data/                 frozen train / val / test split + data_manifest.json (MD5 fingerprints)
notebooks/            Kaggle notebooks, run in this order: 00 → 01-04 → 99 ; then 05 → 06 ; 07 = CPU tokenizer check
results/
  internal_test/      predictions (preds_*.csv), scores, loss histories, run_config_*.json, charts
    nfc_rescored/     scores after NFC normalisation (the numbers above) + raw-vs-NFC comparison
    raw_unnormalized_backup/  scores before NFC normalisation (kept for transparency)
    per_model_run_files/      loss plots, trainer logs and checkpoint hashes from the model notebooks
  kothon/             Kothon predictions, scores, bootstrap CIs, paired test, checkpoint checks
  extra_checks/       outputs of the scripts in scripts/
kothon/               Kothon external test set after our cleaning (see section 4)
error_analysis/       automatic error analysis on all 650 test sentences + scripts
annotation/           human error annotation by two native speakers (400 outputs) + agreement
scripts/              helper scripts (rebuild the split, all-pairs bootstrap, dictionary overlap, Kothon checks)
```

### Notebooks

| Notebook | What it does | GPU? |
|---|---|---|
| `00_data_prep` | Merges the two source corpora, removes duplicates, makes the grouped 70/15/15 split, adds the dictionary to train only, writes `data_manifest.json`. Checks the split is byte-identical to `data/`. | No |
| `01_mT5-Small` … `04_Bangla-BERT2BERT` | One model each: zero-shot test, fine-tuning, test-set predictions and scores. Stops if the split fingerprint does not match. | Yes (T4) |
| `99_aggregate_results` | Collects all result files, re-scores everything after NFC normalisation, bootstrap CIs, significance tests, charts, LaTeX table. | No |
| `05_kothon_prep` | Loads Kothon, removes rows that overlap with our data (5 fixed rules), writes `kothon_clean.csv`. | No |
| `06_kothon_eval` | Re-loads the fine-tuned BanglaT5 and NLLB-200 checkpoints, verifies them, translates Kothon, scores it. | Yes |
| `07_tokenizer_diagnostic_cpu` | Post-hoc check of the Bangla-BERT2BERT tokenizer setting on all training and validation inputs and targets (no training). Output: `tokenizer_diagnostic_trainval.json` in the repository root. | No |

---

## 3. Data (internal train / val / test)

The split is built from **two public datasets**, both on Mendeley Data under **CC BY 4.0**:

| Dataset | Authors | DOI | What we use |
|---|---|---|---|
| ChatgaiyyaAlap: A Dataset for Conversion from Chittagonian Dialect to Standard Bangla (v1, 2024) | S. Chowdhury, D. R. A. Remal, S. R. H. Noori, S. T. Pasha, A. Islam | [10.17632/wtms9xbkkw.1](https://doi.org/10.17632/wtms9xbkkw.1) | sentence pairs + word dictionary |
| Chattogram sent: A Multilingual Sentiment Dataset for Chattogram, Bengali, and English (v1) | M. H. Chowdhury, M. Uddin, M. A. F. Hoque, M. A. Ullah | [10.17632/k6hts2ktxw.1](https://doi.org/10.17632/k6hts2ktxw.1) | `Chattogram` and `Bengali` columns only |

How the split was made (`notebooks/00_data_prep.ipynb`, also `scripts/rebuild_splits_from_sources.py`):

1. Clean both files (drop empty cells, strip spaces), put them together (ChatgaiyyaAlap first) and keep only the first copy of each Chittagonian sentence → **4,360 pairs** (4,007 from ChatgaiyyaAlap, 353 new ones from Chattogram sent; the two datasets share most of their pairs).
2. Split 70 / 15 / 15 with `GroupShuffleSplit(random_state=42)`, **grouped by the Standard Bangla sentence**, so the same target sentence never appears in two splits.
3. Add the ChatgaiyyaAlap dictionary (1,502 word pairs after removing any that touch val/test) to **train only**.

| Split | Rows | MD5 of the CSV |
|---|---|---|
| train | 4,567 (3,065 sentence pairs + 1,502 dictionary entries) | `c16e6da9fb535a17520fc2eb2bced8de` |
| val | 645 | `7adc8288da4169482bf3797574fe009c` |
| test | 650 | `abdd183f45c46a0b75ae382ad36ea516` |

Zero overlap between splits on both sides, also after NFC normalisation (`data/data_manifest.json`). We re-ran this on the public releases and got the same three files byte for byte.

Columns: `standard_bangla`, `chittagonian`. The text is stored **as released** (not NFC-normalised); normalisation happens only at scoring time.

---

## 4. External test set: Kothon

> Faisal, M. A., Sadaf, F., Chowdhury, D., Azrof, H. M., & Tanmay, M. P. *Kothon: A Large-Scale Dataset for Machine Translation of the Chittagonian and Sylheti Dialects into Standard Bangla.* Mendeley Data, version 4 (8 May 2026), DOI [10.17632/2fv6vf9v2z.4](https://doi.org/10.17632/2fv6vf9v2z.4). Licence: CC BY 4.0.
> Data article: *Data in Brief*, article 112789 (2026), DOI [10.1016/j.dib.2026.112789](https://doi.org/10.1016/j.dib.2026.112789).

We used only `Chittagonian.xlsx` (sheet `Chittagonian_translated`; columns `Chittagonian Dialect` → `Standard Bangla`). Kothon was **never used for training or model selection**.

**Version note:** our copy of `Chittagonian.xlsx` has MD5 `2d794810f6d17504d3d2b36d9c6b0ced` and 8,009 rows. We did not record which Mendeley version it came from. If you download Kothon yourself, check the MD5; a different version may give slightly different numbers.

**Changes we made (as required by CC BY 4.0):** we kept only the Chittagonian and Standard Bangla columns, added the original row number (`kothon_row`), and removed 16 rows by fixed rules: 12 duplicate Chittagonian sentences inside Kothon, 2 that also appear in our splits (after NFC), and 2 that match our splits after removing punctuation and spaces. Result: **7,993 pairs** (`kothon/kothon_clean.csv`, MD5 `ddaac5ae4ce4d30107ad15e9ec300a3c`). Every decision is listed row by row in `kothon/kothon_row_flags.csv`.

To rebuild it yourself: download Kothon from Mendeley, attach `Chittagonian.xlsx` and the split to `notebooks/05_kothon_prep.ipynb`.

---

## 5. Human error annotation

Two **native Chittagonian speakers** independently labelled the same **400 outputs** (100 test sentences × 4 models). They worked blind: the sheets show no model names, and each annotator saw the items in a different random order.

| File | What it is |
|---|---|
| `annotation/annotator_A.csv`, `annotator_B.csv` | the two annotators' labels (status, error codes, primary error, "reference wrong", notes) |
| `annotation/model_key.csv` | which model produced each `item_id` |
| `annotation/INSTRUCTIONS_for_annotators.md` | the instructions they received (11 error codes, English + Bangla) |
| `annotation/agreement/` | Cohen's kappa, per-model counts, and the list of items they disagree on |
| `annotation/scripts/compute_kappa.py` | re-computes everything in `agreement/` |
| `error_analysis/scripts/sample.py` | how the 100 sentences were sampled (seed 42, from the 551 sentences where not all models are exactly right) |

Agreement (95% CI from a bootstrap over the 100 sentences, 2,000 resamples, seed 42). The labels are the annotators' **original, unadjudicated** labels.

| Measure | Items | Agreement | Cohen's kappa [95% CI] |
|---|---|---|---|
| Status (exact / ok / error / reference wrong) | 400 | 95.0% | 0.92 [0.87, 0.96] |
| Status, without the 149 outputs identical to the reference apart from spacing* | 251 | 92.0% | 0.79 [0.68, 0.89] |
| "Reference wrong" flag (yes/no) | 400 | 93.0% | 0.66 [0.39, 0.87] |
| Primary error type (both said "error") | 189 | 88.4% | 0.84 [0.78, 0.91] |

\* 147 outputs are identical to the reference character for character and 2 more differ only by a space (items 175 and 306). The guidelines count all 149 as *exact*, and both annotators labelled exactly these 149 as exact. They are left out of the second row because they make agreement look higher.

Error codes are **multi-label** (one output can have several codes), so each code is scored separately as present/absent over all 400 outputs (per-code kappa in `agreement_summary.csv`; e.g. OMI 0.87, LEX 0.86, UNT 0.93, MOR 0.62, HAL 0.19). On the 189 outputs both called errors, the full code sets are identical for 77.8% (mean Jaccard 0.84).

The annotators flagged a wrong reference in 10 (A) and 13 (B) of the 100 sentences: 8 sentences by both, 15 by at least one.

**No adjudication.** The annotators disagree on **73** of the 400 outputs in at least one of: status, set of error codes, primary code or "reference wrong" flag (20 of them on status). These are listed in `annotation/agreement/disagreements_for_adjudication.csv` and were **not adjudicated**. (An earlier version of this README said 58; that count ignored differences in secondary error codes.) Counts per model are therefore reported for each annotator separately (`per_model_counts.csv`).

The automatic error analysis of all 650 test sentences (length groups, omissions/additions, copied dialect words, zero-shot behaviour) is in `error_analysis/automatic/`; re-create it with `python error_analysis/scripts/auto.py <output_folder>/`.

---

## 6. How to reproduce

All runs used **Kaggle, one Tesla T4 GPU**, Python 3.13, torch 2.11.0 and the library versions in `requirements.txt` (recorded in every `run_config_*.json`). Each model ran in its own notebook session.

1. **Split (optional).** Use `data/` directly, or download the two source datasets, attach them to `00_data_prep` and run it. Save its output as a Kaggle dataset named `chittagonian-splits`.
2. **Models.** Attach `chittagonian-splits` to notebooks `01`–`04` and run each one (GPU T4, Internet on). Each writes a `results_<model>…zip`.
3. **Aggregate.** Put all result files into one Kaggle dataset (we called it `aggregate-dataset`), set `RESULTS_DATASET` in Cell 2 of `99_aggregate_results` to its path, and run it (CPU is enough).
4. **Kothon.** Download Kothon, attach it with the split to `05_kothon_prep` (CPU). Then attach the split, the `05` output and the fine-tuned checkpoints of BanglaT5 and NLLB-200 to `06_kothon_eval` (GPU).
5. **Extra checks** (any computer, `pip install -r requirements.txt`; run from the repository root):

```bash
python scripts/pairwise_bootstrap_nfc.py                 # all model pairs, exact match, copy baseline
python scripts/kothon_checks.py                          # Kothon length groups and other checks
python scripts/dictionary_overlap.py <path/to/dictionary.csv>
python scripts/rebuild_splits_from_sources.py <Dataset_Chittagong_2.0.csv> <dictionary.csv> <Chattogram sent CSV>
cd annotation && python scripts/compute_kappa.py annotator_A.csv annotator_B.csv
```

We ran these scripts on the files in this repository before release; their outputs match the files in `results/extra_checks/` and `annotation/agreement/`.

**Hyperparameters** (all: max 10 epochs, early stopping patience 3 on validation loss, best checkpoint by validation loss, effective batch size 8, seed 42):

| Model | Learning rate | Warm-up | Batch × grad. accum. | fp16 |
|---|---|---|---|---|
| mT5-Small | 2e-4 | none | 8 × 1 | no |
| BanglaT5 | 2e-4 | none | 8 × 1 | no |
| NLLB-200 | 5e-5 | 10% | 2 × 4 | yes |
| Bangla-BERT2BERT | 5e-5 | 10% | 8 × 1 | no |

GPU kernels were not forced to be deterministic, so a re-run can differ slightly in the last digits.

---

## 7. Things to know before using the numbers

- **Unicode (NFC).** About 43% of the test references write য় / ড় as one character, while all models write them as two characters. They look the same but raw string metrics count them as different. We therefore score after NFC normalisation. Raw scores are kept in `results/internal_test/raw_unnormalized_backup/` and `nfc_rescored/old_vs_nfc_scores.csv`.
- **File names ending in `_v5`** (`all_results_v5.csv`, `significance_v5.csv`, `results_table_v5.tex`) are only the names the notebooks use. The content is the final run on the split above.
- **`significance_v5.csv` gives one-sided p-values** (notebook 99). The two-sided values in section 1 come from `scripts/pairwise_bootstrap_nfc.py`, which uses the same resamples.
- **Zero-shot BERTScore is empty for BanglaT5 and Bangla-BERT2BERT.** Their zero-shot outputs are mostly empty or broken text, and BERTScore could not be computed on them, so the cell is left blank (never filled in by hand).
- **Bangla-BERT2BERT tokenizer** (setting used: no lower-casing, accents kept) gives 7.0% unknown tokens on the first 500 test inputs, and only 54.8% of them survive a tokenize/detokenize round trip (`run_config_Bangla-BERT2BERT.json`). The setting was first chosen on these test inputs; notebook `07` shows the same setting is chosen on training and validation data (`tokenizer_diagnostic_trainval.json`). The probe in `07` shows that the nukta letters য়/ড়/ঢ় are **not** turned into unknown tokens; the unknown tokens come from words containing the virama (্). So the tokenizer does not explain the model's low recall of nukta words; that cause is still open.
- **Training platform:** all four models were trained on Kaggle (one T4 GPU). The run files of BanglaT5 and NLLB-200 record this; for mT5-Small and Bangla-BERT2BERT the run files record only the GPU type, and the platform is confirmed by the authors.
- **No model weights** are included (they are large). The SHA-256 hashes of the BanglaT5 and NLLB-200 checkpoints are in `results/internal_test/run_config_*.json`.
- Some run files contain the Kaggle paths where we stored checkpoints. They are only records; you need your own paths.

---

## 8. Licence

- **Code** (notebooks and scripts): **MIT License**, see [`LICENSE`](LICENSE).
- **Data keeps its original licence.** The files in `data/` and `kothon/`, and the source/reference sentences inside the prediction and annotation files, are derived from ChatgaiyyaAlap, Chattogram sent and Kothon, all **CC BY 4.0**. If you use them, cite the original datasets (section 3 and 4). Details: [`DATA_LICENSES.md`](DATA_LICENSES.md).
- The models we fine-tuned have their own licences (see their Hugging Face pages).

## 9. How to cite

TODO: add the paper citation (BibTeX) once it is published. Please also cite the three datasets above.
