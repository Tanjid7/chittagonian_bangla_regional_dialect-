# Frozen train / validation / test split

Columns: `standard_bangla`, `chittagonian` (text exactly as in the source files, not NFC-normalised).

| File | Rows | MD5 |
|---|---|---|
| `train_data.csv` | 4,567 (3,065 sentence pairs + 1,502 dictionary entries) | `c16e6da9fb535a17520fc2eb2bced8de` |
| `val_data.csv` | 645 | `7adc8288da4169482bf3797574fe009c` |
| `test_data.csv` | 650 | `abdd183f45c46a0b75ae382ad36ea516` |

Derived from **ChatgaiyyaAlap** (DOI [10.17632/wtms9xbkkw.1](https://doi.org/10.17632/wtms9xbkkw.1)) and **Chattogram sent** (DOI [10.17632/k6hts2ktxw.1](https://doi.org/10.17632/k6hts2ktxw.1)), both CC BY 4.0. Please cite them if you use these files.
Built by `notebooks/00_data_prep.ipynb` (same logic: `scripts/rebuild_splits_from_sources.py`). See the main README, section 3.
