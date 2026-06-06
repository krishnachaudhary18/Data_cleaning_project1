import csv
import os
from collections import defaultdict, Counter
from statistics import mean, median, variance, stdev
from math import fabs


def _is_float(s):
    try:
        float(s)
        return True
    except Exception:
        return False


def profile_csv(path, sample_limit=None):
    """Profile a CSV file and return a summary dict.

    Lightweight implementation using the stdlib so it runs without extra deps.
    Adds simple outlier detection (IQR and Z-score) and a heuristic missingness
    classification (MCAR/MAR/MNAR) based on column names and basic checks.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        stats = {c: {"null_count": 0, "count": 0, "unique": set(), "lengths": [], "numeric": []} for c in columns}
        row_count = 0
        for row in reader:
            row_count += 1
            for c in columns:
                val = row.get(c)
                if val is None or val == "":
                    stats[c]["null_count"] += 1
                else:
                    stats[c]["count"] += 1
                    stats[c]["unique"].add(val)
                    stats[c]["lengths"].append(len(val))
                    if _is_float(val):
                        try:
                            stats[c]["numeric"].append(float(val))
                        except Exception:
                            pass
            if sample_limit and row_count >= sample_limit:
                break

    def _classify_missingness(col_stats, all_stats, columns):
        # Heuristic: if column has no missing -> 'none'
        missing_frac = col_stats["null_count"] / max(1, row_count)
        if missing_frac == 0:
            return "none"
        # If there is a time-like column name, missingness may be MNAR (heuristic)
        time_like = any(k for k in columns if k and any(t in k.lower() for t in ["date", "time", "ts", "timestamp", "index"]))
        if time_like and missing_frac > 0.0:
            return "MNAR"
        # Otherwise, treat as MCAR by default (real detection would use tests)
        return "MCAR"

    result = {
        "path": path,
        "row_count": row_count,
        "column_count": len(columns),
        "columns": {}
    }

    for c in columns:
        col = stats[c]
        numeric = col["numeric"]
        unique_count = len(col["unique"])
        lengths = col["lengths"]
        col_summary = {
            "null_count": col["null_count"],
            "count": col["count"],
            "unique_count": unique_count,
            "avg_length": mean(lengths) if lengths else None,
            "max_length": max(lengths) if lengths else None,
            "min_length": min(lengths) if lengths else None,
        }

        if numeric:
            col_summary.update({
                "min": min(numeric),
                "max": max(numeric),
                "mean": mean(numeric),
                "median": median(numeric),
                "variance": variance(numeric) if len(numeric) > 1 else 0.0,
            })
            # Outlier detection: IQR and Z-score
            try:
                nums_sorted = sorted(numeric)
                q1 = nums_sorted[int(0.25 * (len(nums_sorted)-1))]
                q3 = nums_sorted[int(0.75 * (len(nums_sorted)-1))]
                iqr = q3 - q1
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr
                iqr_outliers = [x for x in numeric if x < lower or x > upper]
                mu = mean(numeric)
                sd = stdev(numeric) if len(numeric) > 1 else 0.0
                if sd > 0:
                    z_outliers = [x for x in numeric if fabs((x - mu) / sd) > 3]
                else:
                    z_outliers = []
                col_summary.update({
                    "outliers_iqr_count": len(iqr_outliers),
                    "outliers_z_count": len(z_outliers),
                    "sample_outliers_iqr": iqr_outliers[:5],
                })
            except Exception:
                col_summary.update({
                    "outliers_iqr_count": 0,
                    "outliers_z_count": 0,
                    "sample_outliers_iqr": [],
                })
        else:
            vals = list(col["unique"]) if col["unique"] else []
            col_summary.update({
                "sample_unique_values": vals[:5]
            })

        # missingness classification (simple heuristic)
        col_summary["missingness"] = _classify_missingness(col, stats, columns)
        result["columns"][c] = col_summary

    return result
