# ── Rebuilds data/train_data.csv, val_data.csv, test_data.csv from the public source files ──
# Same logic as notebooks/00_data_prep.ipynb (Cells 2-3), without Kaggle. Use it to check that the
# published split really comes from the public releases (the MD5s are printed at the end).
#
# Usage (from the repository root):
#   python scripts/rebuild_splits_from_sources.py  <Dataset_Chittagong_2.0.csv>  <dictionary.csv>  <Chattogram sent CSV>  [out_dir]
#   - Dataset_Chittagong_2.0.csv and dictionary.csv: ChatgaiyyaAlap, Mendeley Data, DOI 10.17632/wtms9xbkkw.1
#   - Chattogram sent CSV (columns Bengali | Chattogram | English | Sentiment): Mendeley Data, DOI 10.17632/k6hts2ktxw.1
# Expected MD5: train c16e6da9fb535a17520fc2eb2bced8de | val 7adc8288da4169482bf3797574fe009c | test abdd183f45c46a0b75ae382ad36ea516
import sys, os, hashlib
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

CA_PATH, DICT_PATH, CS_PATH = sys.argv[1:4]
OUT = sys.argv[4] if len(sys.argv) > 4 else 'rebuilt_splits'
os.makedirs(OUT, exist_ok=True)

def sanitize(df):
    """NaN -> str -> 'nan' -> strip -> empty (same order as notebook 00). Does NOT dedup."""
    df = df.dropna(subset=['standard_bangla', 'chittagonian']).copy()
    for c in ['standard_bangla', 'chittagonian']:
        df[c] = df[c].astype(str); df = df[df[c] != 'nan']; df[c] = df[c].str.strip(); df = df[df[c].str.len() > 0]
    return df

def load_pairs(path, sb, ct):
    d = pd.read_csv(path); d.columns = [str(c).strip() for c in d.columns]
    return d[[sb, ct]].rename(columns={sb: 'standard_bangla', ct: 'chittagonian'})

ca = sanitize(load_pairs(CA_PATH, 'বাংলা', 'চট্টগ্রাম'))
cs = sanitize(load_pairs(CS_PATH, 'Bengali', 'Chattogram'))
merged = pd.concat([ca, cs], ignore_index=True)
merged = merged.drop_duplicates(subset=['chittagonian'], keep='first').reset_index(drop=True)
print(f'ChatgaiyyaAlap {len(ca)} rows | Chattogram sent {len(cs)} rows | merged after Chittagonian-side dedup {len(merged)}')

# notebook 00 writes the merged file and reads it back (this round trip is part of the logic)
merged.to_csv(os.path.join(OUT, 'final_merged_chittagonian.csv'), index=False)
main_df = sanitize(pd.read_csv(os.path.join(OUT, 'final_merged_chittagonian.csv')))
main_df = main_df.drop_duplicates(subset=['chittagonian']).reset_index(drop=True)
dict_df = sanitize(load_pairs(DICT_PATH, 'বাংলা', 'চট্টগ্রাম'))

def gsplit(df, test_size):
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=42)
                  .split(df, groups=df['standard_bangla']))
    return df.iloc[tr].reset_index(drop=True), df.iloc[te].reset_index(drop=True)

train_df, temp_df = gsplit(main_df, 0.30)
val_df, test_df = gsplit(temp_df, 0.50)
hold_c = set(val_df.chittagonian) | set(test_df.chittagonian)
hold_s = set(val_df.standard_bangla) | set(test_df.standard_bangla)
dict_df = dict_df[~dict_df.chittagonian.isin(hold_c) & ~dict_df.standard_bangla.isin(hold_s)]
dict_df = dict_df.drop_duplicates(subset=['chittagonian'])
dict_df = dict_df[~dict_df.chittagonian.isin(set(train_df.chittagonian))]
final_train = pd.concat([train_df, dict_df], ignore_index=True).sample(frac=1, random_state=42).reset_index(drop=True)
print(f'train = {len(train_df)} sentence pairs + {len(dict_df)} dictionary entries')

for name, d in [('train', final_train), ('val', val_df), ('test', test_df)]:
    p = os.path.join(OUT, f'{name}_data.csv'); d.to_csv(p, index=False)
    print(f'{name:<5} {len(d):>5} rows  MD5 {hashlib.md5(open(p, "rb").read()).hexdigest()}')
