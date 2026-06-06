import argparse
import json

from backend.services.profiler import profile_csv
from backend.services.cleaner import (
    recommend_imputation,
    exact_duplicates,
    fuzzy_duplicates,
    isolation_forest_outliers,
)


def main():
    p = argparse.ArgumentParser(prog="datasherlock", description="DataSherlock CLI")
    sub = p.add_subparsers(dest="cmd")

    sp = sub.add_parser("profile", help="Profile a CSV file")
    sp.add_argument("path", help="Path to CSV file")
    sp.add_argument("--sample", type=int, default=None, help="Sample limit for rows")

    sc = sub.add_parser("clean", help="Run cleaner utilities")
    sc.add_argument("path", help="Path to CSV file")
    sc.add_argument("--impute", metavar="COL", help="Recommend imputation for column")
    sc.add_argument("--dups", action="store_true", help="Find exact duplicates")
    sc.add_argument("--fuzzy", metavar="COL", help="Find fuzzy duplicate pairs for column")
    sc.add_argument("--isoforest", action="store_true", help="Run isolation forest outlier detection")

    args = p.parse_args()
    if args.cmd == "profile":
        res = profile_csv(args.path, sample_limit=args.sample)
        print(json.dumps(res, indent=2))
    elif args.cmd == "clean":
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
    else:
        p.print_help()


if __name__ == "__main__":
    main()
