"""Simple demo script showing profiler and cleaner usage."""
import sys
from pathlib import Path
# Ensure project root is on sys.path so imports work when running this file directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json
from backend.services.profiler import profile_csv
from backend.services.cleaner import recommend_imputation, exact_duplicates


def run_demo():
    p = "datasets/sample.csv"
    print("Profiling:")
    prof = profile_csv(p)
    print(json.dumps(prof, indent=2))

    print("\nRecommendation for 'age':")
    rec = recommend_imputation(p, "age")
    print(json.dumps(rec, indent=2))

    print("\nExact duplicates:")
    dups = exact_duplicates(p)
    print(json.dumps(dups, indent=2))


if __name__ == "__main__":
    run_demo()
