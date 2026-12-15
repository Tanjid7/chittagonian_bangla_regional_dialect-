# Kothon external test set (cleaned)

Derived from **Kothon** by Md. Atique Faisal, Farhan Sadaf, Dipta Chowdhury, H.M. Azrof and Monojit Paul Tanmay
(Mendeley Data, current version 4, DOI [10.17632/2fv6vf9v2z.4](https://doi.org/10.17632/2fv6vf9v2z.4); data article in *Data in Brief*, article 112789, 2026).
Licence: **CC BY 4.0**. Please cite the original dataset if you use these files.

| File | What it is |
|---|---|
| `kothon_clean.csv` | **The external test set used in our study**: 7,993 pairs. Columns `kothon_row` (row number in the original sheet), `chittagonian`, `standard_bangla`. MD5 `ddaac5ae4ce4d30107ad15e9ec300a3c` |
| `kothon_full_nonempty.csv` | all 8,009 non-empty rows before removal |
| `kothon_row_flags.csv` | one row per Kothon row: every overlap check and the reason it was kept or removed |
| `kothon_overlap_report.csv` | summary counts of the checks |
| `kothon_manifest.json` | source file MD5, row counts, rules applied, MD5 of our splits |

Made by `notebooks/05_kothon_prep.ipynb` from `Chittagonian.xlsx` (MD5 `2d794810f6d17504d3d2b36d9c6b0ced`, sheet `Chittagonian_translated`).
We did not record which Mendeley version this file came from (`kothon_manifest.json` says "v3, confirm"); check the MD5 if you download Kothon yourself.
The sentences were not edited; only rows were removed (12 duplicates inside Kothon, 4 overlapping with our train/val/test data).
