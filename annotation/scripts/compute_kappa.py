# ── Inter-annotator agreement (Cohen's kappa) for the v8 manual error analysis ──
# Usage (from annotation/):
#   python scripts/compute_kappa.py annotator_A.csv annotator_B.csv
# Files may be .xlsx or .csv. model_key.csv is read from annotation/. Results are written to annotation/agreement/.
# Writes: agreement_summary.csv, disagreements_for_adjudication.csv, per_model_counts.csv (next to the key).
# v9 (14 Dec 2026): exclusion = identical ignoring spaces (149); per-code kappa over all 400 outputs;
# disagreement list also counts different code sets (73 items, was 58).
# Needs only pandas + numpy (+ openpyxl for .xlsx). Kappa is computed here directly (same formula as
# sklearn.metrics.cohen_kappa_score). 95% CIs: bootstrap over the 100 SOURCE SENTENCES (each sentence's
# 4 outputs are resampled together, because they are not independent), 2000 resamples, seed 42.
import sys, os, re, unicodedata
import numpy as np, pandas as pd

STATUS = {"exact", "ok", "error", "ref"}
CODES = ["OMI", "ADD", "LEX", "MOR", "UNT", "PRN", "NEG", "ORD", "REP", "HAL", "OTH"]
ORDER = {c: i for i, c in enumerate(["HAL", "NEG", "OMI", "LEX", "UNT", "ADD", "MOR", "PRN", "ORD", "REP", "OTH"])}
# collapse to the 6 codes of the old (v5) annotation, for comparison with the earlier study
TO_V5 = {"PRN": "MOR", "NEG": "OTH", "ORD": "OTH", "REP": "OTH", "HAL": "OTH"}
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(path):
    df = pd.read_excel(path, dtype=str) if path.lower().endswith((".xlsx", ".xls")) else \
         pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    df = df.fillna("").rename(columns=lambda c: c.strip())
    for c in ["status", "categories", "primary_category", "reference_wrong"]:
        df[c] = df[c].astype(str).str.strip()
    df["status"] = df.status.str.lower()
    df["reference_wrong"] = df.reference_wrong.str.lower()
    df["categories"] = df.categories.str.upper().map(lambda s: "+".join(x for x in re.split(r"[+,;/\s]+", s) if x))
    df["primary_category"] = df.primary_category.str.upper()
    df["item_id"] = df.item_id.astype(float).astype(int)
    return df.set_index("item_id").sort_index()

def check(df, name):
    probs = []
    for i, r in df.iterrows():
        cats = [c for c in r.categories.split("+") if c]
        if r.status not in STATUS: probs.append((i, f"status '{r.status}'"))
        if r.reference_wrong not in {"yes", "no"}: probs.append((i, f"reference_wrong '{r.reference_wrong}'"))
        if r.status == "error":
            if not cats: probs.append((i, "error without categories"))
            bad = [c for c in cats if c not in CODES]
            if bad: probs.append((i, f"unknown code(s) {bad}"))
            if r.primary_category not in cats: probs.append((i, f"primary '{r.primary_category}' not in categories"))
        elif cats or r.primary_category: probs.append((i, "categories filled but status is not error"))
    print(f"{name}: {len(df)} rows, {len(probs)} problem(s)")
    for i, p in probs[:30]: print(f"   item {i}: {p}")
    if len(probs) > 30: print(f"   ... {len(probs)-30} more")
    return probs

def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if len(a) == 0: return np.nan
    labs = np.union1d(a, b)
    po = (a == b).mean()
    pe = sum((a == l).mean() * (b == l).mean() for l in labs)
    return np.nan if pe == 1 else (po - pe) / (1 - pe)

def boot_ci(a, b, groups, n=2000, seed=42):
    a, b, g = np.asarray(a), np.asarray(b), np.asarray(groups)
    ug = np.unique(g); idx = {k: np.where(g == k)[0] for k in ug}
    rng = np.random.default_rng(seed); ks = []
    for _ in range(n):
        s = np.concatenate([idx[k] for k in rng.choice(ug, len(ug), replace=True)])
        ks.append(kappa(a[s], b[s]))
    ks = np.array(ks); ks = ks[~np.isnan(ks)]
    return (np.percentile(ks, 2.5), np.percentile(ks, 97.5)) if len(ks) else (np.nan, np.nan)

def primary(df):  # fall back to the severity order if primary is missing/invalid
    out = []
    for _, r in df.iterrows():
        cats = [c for c in r.categories.split("+") if c in ORDER]
        out.append(r.primary_category if r.primary_category in cats else (min(cats, key=ORDER.get) if cats else ""))
    return pd.Series(out, index=df.index)

def main(pa, pb):
    key = pd.read_csv(os.path.join(HERE, "model_key.csv"), encoding="utf-8-sig").set_index("item_id").sort_index()
    A, B = load(pa), load(pb)
    assert set(A.index) == set(B.index) == set(key.index), "item_id sets differ between files / key"
    A, B = A.loc[key.index], B.loc[key.index]
    pa_, pb_ = check(A, "Annotator A"), check(B, "Annotator B")
    g = key.sample_id.values
    # Outputs identical to the reference apart from spacing (NFC, all whitespace removed). This is the
    # guideline definition of "exact": 149 outputs (147 identical character for character + 2 that differ
    # only by a space, items 175 and 306); both annotators labelled exactly these 149 as exact.
    sq = lambda t: re.sub(r"\s+", "", unicodedata.normalize("NFC", t))
    triv = np.array([sq(p) == sq(r) for p, r in zip(A.prediction, A.reference)])
    print(f"outputs identical to reference: {int(key.output_equals_reference_NFC.astype(str).str.lower().eq('true').sum())} "
          f"character for character, {int(triv.sum())} ignoring spaces (excluded below)")
    oc = lambda s: np.where(s == "error", "error", "not_error")   # exact/ok/ref -> not_error
    rows = []
    def add(name, a, b, grp, note=""):
        a, b = np.asarray(a), np.asarray(b)
        lo, hi = boot_ci(a, b, grp)
        rows.append(dict(measure=name, n=len(a), agreement_pct=round(100 * (a == b).mean(), 1) if len(a) else np.nan,
                         kappa=round(kappa(a, b), 3), ci95_low=round(lo, 3), ci95_high=round(hi, 3), note=note))
    add("status (exact/ok/error/ref)", A.status, B.status, g)
    add("outcome (error vs not)", oc(A.status), oc(B.status), g, "ref counted as not_error")
    m = ~triv
    add("status, excluding outputs identical to reference (ignoring spaces)", A.status[m], B.status[m], g[m])
    add("outcome, excluding outputs identical to reference (ignoring spaces)", oc(A.status)[m], oc(B.status)[m], g[m])
    add("reference_wrong (yes/no)", A.reference_wrong, B.reference_wrong, g)
    both = (A.status == "error").values & (B.status == "error").values
    PA, PB = primary(A), primary(B)
    add("primary_category (both said error)", PA[both], PB[both], g[both])
    add("primary_category collapsed to v5 6 codes", PA[both].replace(TO_V5), PB[both].replace(TO_V5), g[both],
        "PRN->MOR; NEG/ORD/REP/HAL->OTH")
    # Error codes are multi-label (an output can have several), so each code is scored separately as
    # present/absent over ALL 400 outputs (as in the paper). Code sets are also compared directly.
    for c in CODES:
        ha = A.categories.map(lambda s: c in s.split("+")); hb = B.categories.map(lambda s: c in s.split("+"))
        add(f"code {c} present (all outputs)", ha.astype(int), hb.astype(int), g,
            f"A used {int(ha.sum())}, B used {int(hb.sum())}")
    setA = A.categories.map(lambda s: frozenset(x for x in s.split("+") if x))
    setB = B.categories.map(lambda s: frozenset(x for x in s.split("+") if x))
    jac = [len(a & b) / len(a | b) for a, b in zip(setA[both], setB[both])]
    rows.append(dict(measure="identical code set (both said error)", n=int(both.sum()),
                     agreement_pct=round(100 * float(np.mean([a == b for a, b in zip(setA[both], setB[both])])), 1),
                     kappa=np.nan, ci95_low=np.nan, ci95_high=np.nan, note=f"mean Jaccard {np.mean(jac):.3f}"))
    res = pd.DataFrame(rows)
    pd.set_option("display.width", 200); pd.set_option("display.max_columns", 20)
    print("\n", res.to_string(index=False))
    res.to_csv(os.path.join(HERE, "agreement", "agreement_summary.csv"), index=False, encoding="utf-8-sig")

    # disagreements for a joint adjudication meeting (contains model names -> do NOT send to annotators)
    # any disagreement: outcome, full code set, primary code or reference flag
    dis = (A.status != B.status) | (setA != setB) | (both & (PA != PB)) | (A.reference_wrong != B.reference_wrong)
    out = key.join(A[["chittagonian", "reference", "prediction"]])
    for t, D, P in [("A", A, PA), ("B", B, PB)]:
        out[f"status_{t}"] = D.status; out[f"categories_{t}"] = D.categories
        out[f"primary_{t}"] = P; out[f"refwrong_{t}"] = D.reference_wrong; out[f"note_{t}"] = D.note
    out[dis].to_csv(os.path.join(HERE, "agreement", "disagreements_for_adjudication.csv"), encoding="utf-8-sig")
    print(f"\n{int(dis.sum())} items with any disagreement (outcome: {int((A.status != B.status).sum())}) "
          "-> disagreements_for_adjudication.csv (NOT adjudicated)")
    ra = set(key.sample_id[A.reference_wrong == "yes"]); rb = set(key.sample_id[B.reference_wrong == "yes"])
    print(f"sentences with a reference flagged wrong: A {len(ra)}, B {len(rb)}, both {len(ra & rb)}, "
          f"at least one {len(ra | rb)} (of 100)")

    # per-model outcome counts for each annotator
    pm = []
    for t, D in [("A", A), ("B", B)]:
        ct = pd.crosstab(key.model, D.status); ct.insert(0, "annotator", t); pm.append(ct)
    pm = pd.concat(pm).reset_index()
    print("\nStatus per model:\n", pm.to_string(index=False))
    pm.to_csv(os.path.join(HERE, "agreement", "per_model_counts.csv"), index=False, encoding="utf-8-sig")
    if pa_ or pb_:
        print("\nNOTE: fix the problems listed above (or ask the annotator) before reporting these numbers.")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python scripts/compute_kappa.py <annotator_A file> <annotator_B file>")
    main(sys.argv[1], sys.argv[2])
