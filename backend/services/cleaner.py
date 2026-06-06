import os
from collections import Counter
from statistics import mean, median
import difflib

try:
    import pandas as pd
except Exception:
    pd = None

try:
    from sklearn.ensemble import IsolationForest
except Exception:
    IsolationForest = None


def recommend_imputation(path, column, sample_limit=None):
    """Recommend imputation method for a given column in CSV file.

    Returns a dict with recommendation and rationale.
    """
    # Prefer pandas if available for full-featured behavior
    if pd is not None:
        df = pd.read_csv(path, nrows=sample_limit)
        if column not in df.columns:
            raise KeyError(column)
        ser = df[column]
        missing_frac = ser.isna().mean()
        dtype = str(ser.dtype)
        if pd.api.types.is_numeric_dtype(ser):
            if missing_frac < 0.05:
                rec = "mean"
            elif missing_frac < 0.3:
                rec = "median"
            else:
                rec = "knn"
        else:
            top = ser.mode().iloc[0] if not ser.mode().empty else None
            rec = "mode" if top is not None else "ffill"
        return {"column": column, "missing_frac": float(missing_frac), "dtype": dtype, "recommendation": rec}

    # Fallback: lightweight CSV parsing without pandas (helps when native DLLs are blocked)
    import csv

    if not os.path.exists(path):
        raise FileNotFoundError(path)

    def _is_float(s):
        try:
            float(s)
            return True
        except Exception:
            return False

    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        if column not in (reader.fieldnames or []):
            raise KeyError(column)
        total = 0
        missing = 0
        samples = []
        numeric_count = 0
        for i, row in enumerate(reader):
            if sample_limit and i >= sample_limit:
                break
            total += 1
            val = row.get(column)
            if val is None or val == "":
                missing += 1
            else:
                samples.append(val)
                if _is_float(val):
                    numeric_count += 1

    missing_frac = missing / max(1, total)
    dtype = "numeric" if numeric_count > 0 and numeric_count >= len(samples) / 2 else "text"
    if dtype == "numeric":
        if missing_frac < 0.05:
            rec = "mean"
        elif missing_frac < 0.3:
            rec = "median"
        else:
            rec = "knn"
    else:
        rec = "mode" if samples else "ffill"

    return {"column": column, "missing_frac": float(missing_frac), "dtype": dtype, "recommendation": rec}


def exact_duplicates(path, subset=None):
    # Try pandas first
    if pd is not None:
        df = pd.read_csv(path)
        # If no subset specified, ignore identifier-like columns (e.g., 'id', 'user_id') to match CSV fallback
        use_subset = subset
        if use_subset is None:
            cols = list(df.columns)
            candidate_cols = [c for c in cols if not (c and (c.lower() == 'id' or c.lower().endswith('_id')))]
            if candidate_cols:
                use_subset = candidate_cols
        dup = df[df.duplicated(subset=use_subset, keep=False)]
        return {"duplicate_count": len(dup), "examples": dup.head(5).to_dict(orient="records")}

    # Fallback: CSV-based duplicate detection
    import csv

    if not os.path.exists(path):
        raise FileNotFoundError(path)

    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if subset is None:
        # Heuristic: ignore identifier-like columns (e.g., 'id', 'user_id')
        fieldnames = rows[0].keys() if rows else []
        candidate_cols = [c for c in fieldnames if not (c and (c.lower() == 'id' or c.lower().endswith('_id')))]
        if candidate_cols:
            keys = [tuple((col, r.get(col)) for col in candidate_cols) for r in rows]
        else:
            # consider entire row for duplicates
            keys = [tuple(sorted(r.items())) for r in rows]
    else:
        keys = []
        for r in rows:
            k = tuple((col, r.get(col)) for col in subset)
            keys.append(k)

    from collections import defaultdict
    idxs = defaultdict(list)
    for i, k in enumerate(keys):
        idxs[k].append(i)

    dup_examples = []
    dup_count = 0
    for k, locs in idxs.items():
        if len(locs) > 1:
            dup_count += len(locs)
            for li in locs[:5]:
                dup_examples.append(rows[li])

    return {"duplicate_count": dup_count, "examples": dup_examples}


def fuzzy_duplicates(path, column, threshold=0.9):
    # Try pandas first for convenience
    if pd is not None:
        df = pd.read_csv(path)
        if column not in df.columns:
            raise KeyError(column)
        vals = df[column].dropna().astype(str).unique().tolist()
        pairs = []
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                s = difflib.SequenceMatcher(None, vals[i], vals[j]).ratio()
                if s >= threshold:
                    pairs.append({"a": vals[i], "b": vals[j], "score": s})
        return {"pairs": pairs}

    # Fallback: lightweight CSV-based fuzzy matching
    import csv

    if not os.path.exists(path):
        raise FileNotFoundError(path)

    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        if column not in (reader.fieldnames or []):
            raise KeyError(column)
        vals = []
        for row in reader:
            v = row.get(column)
            if v is not None and v != "":
                vals.append(str(v))
    vals = list(dict.fromkeys(vals))  # preserve order, dedupe
    pairs = []
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            s = difflib.SequenceMatcher(None, vals[i], vals[j]).ratio()
            if s >= threshold:
                pairs.append({"a": vals[i], "b": vals[j], "score": s})
    return {"pairs": pairs}


def isolation_forest_outliers(path, columns=None, contamination=0.05):
    # Prefer scikit-learn + pandas if available
    if pd is not None and IsolationForest is not None:
        df = pd.read_csv(path)
        if columns is None:
            columns = df.select_dtypes(include=["number"]).columns.tolist()
        if not columns:
            return {"outlier_count": 0, "examples": []}
        subset = df[columns].dropna()
        model = IsolationForest(contamination=contamination, random_state=42)
        preds = model.fit_predict(subset)
        outliers = subset[preds == -1]
        return {"outlier_count": len(outliers), "examples": outliers.head(5).to_dict(orient="records")}

    # Fallback: simple IQR-based outlier detection using CSV parsing
    import csv
    from math import fabs

    if not os.path.exists(path):
        raise FileNotFoundError(path)

    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        rows = list(reader)

    # Determine numeric columns heuristically if none provided
    if columns is None:
        columns = []
        for c in fieldnames:
            nums = []
            for r in rows:
                v = r.get(c)
                try:
                    if v is not None and v != "":
                        nums.append(float(v))
                except Exception:
                    nums = []
                    break
            if nums:
                columns.append(c)

    if not columns:
        return {"outlier_count": 0, "examples": []}

    outlier_rows = []
    for c in columns:
        nums = []
        for r in rows:
            v = r.get(c)
            try:
                if v is not None and v != "":
                    nums.append(float(v))
            except Exception:
                pass
        if not nums:
            continue
        nums_sorted = sorted(nums)
        q1 = nums_sorted[int(0.25 * (len(nums_sorted)-1))]
        q3 = nums_sorted[int(0.75 * (len(nums_sorted)-1))]
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        for r in rows:
            v = r.get(c)
            try:
                if v is not None and v != "":
                    fv = float(v)
                    if fv < lower or fv > upper:
                        outlier_rows.append(r)
            except Exception:
                pass

    # unique examples
    unique_examples = []
    seen = set()
    for r in outlier_rows:
        tup = tuple(sorted(r.items()))
        if tup not in seen:
            seen.add(tup)
            unique_examples.append(r)
    return {"outlier_count": len(unique_examples), "examples": unique_examples[:5]}
