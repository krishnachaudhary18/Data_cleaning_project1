import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import json
from backend.services.cleaner import recommend_imputation, exact_duplicates, fuzzy_duplicates, isolation_forest_outliers


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", help="Path to CSV file")
    p.add_argument("--impute", metavar="COL", help="Recommend imputation for column")
    p.add_argument("--dups", action="store_true", help="Find exact duplicates")
    p.add_argument("--fuzzy", metavar="COL", help="Find fuzzy duplicate pairs for column")
    p.add_argument("--isoforest", action="store_true", help="Run isolation forest outlier detection")
    args = p.parse_args()
    out = {}
    if args.impute:
        out["impute"] = recommend_imputation(args.path, args.impute)
    if args.dups:
        out["duplicates"] = exact_duplicates(args.path)
    if args.fuzzy:
        out["fuzzy"] = fuzzy_duplicates(args.path, args.fuzzy)
    if args.isoforest:
        out["isolation_forest"] = isolation_forest_outliers(args.path)
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
