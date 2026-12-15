# Data licences

The MIT licence in `LICENSE` covers **only our code** (notebooks and scripts).
All data in this repository is derived from third-party datasets and **keeps their original licence**.
All three are released under **Creative Commons Attribution 4.0 International (CC BY 4.0)**,
https://creativecommons.org/licenses/by/4.0/ . You may share and adapt them if you give credit,
link to the licence, and say what was changed.

| Our files | Derived from | Licence | What we changed |
|---|---|---|---|
| `data/train_data.csv`, `val_data.csv`, `test_data.csv` | ChatgaiyyaAlap (Chowdhury, Remal, Noori, Pasha, Islam; Mendeley Data v1, 2024; DOI 10.17632/wtms9xbkkw.1) and Chattogram sent (Chowdhury, Uddin, Hoque, Ullah; Mendeley Data v1; DOI 10.17632/k6hts2ktxw.1) | CC BY 4.0 | Kept only the Chittagonian and Standard Bangla columns; removed empty cells and leading/trailing spaces; merged the two datasets and removed duplicate Chittagonian sentences; split into train/val/test; added ChatgaiyyaAlap dictionary entries to train. Text itself was not edited. |
| `kothon/*.csv` | Kothon (Faisal, Sadaf, Chowdhury, Azrof, Tanmay; Mendeley Data; current version 4, DOI 10.17632/2fv6vf9v2z.4) | CC BY 4.0 | Used only `Chittagonian.xlsx`; kept only the Chittagonian and Standard Bangla columns; added the original row number; flagged and removed 16 rows (duplicates and overlap with our data). Text itself was not edited. |
| Sentences inside `results/**/preds_*.csv`, `annotation/*.csv`, `error_analysis/automatic/*` | same as above | CC BY 4.0 | Source and reference sentences are copied next to model outputs and labels. |

Model outputs, scores and the human annotations (labels and notes) were made by us.

The original releases are **not** copied here. Download them from their Mendeley Data pages:
- ChatgaiyyaAlap: https://doi.org/10.17632/wtms9xbkkw.1
- Chattogram sent: https://doi.org/10.17632/k6hts2ktxw.1
- Kothon: https://doi.org/10.17632/2fv6vf9v2z.4 (data article: Data in Brief, article 112789, 2026, https://doi.org/10.1016/j.dib.2026.112789)

The pre-trained models (mT5, BanglaT5, NLLB-200, Bangla-BERT) have their own licences; see their Hugging Face model cards.
