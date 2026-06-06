import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import json
from backend.services.profiler import profile_csv


def main():
    p = argparse.ArgumentParser()
    p.add_argument("path", help="Path to CSV file to profile")
    p.add_argument("--sample", type=int, default=None, help="Sample limit for rows")
    args = p.parse_args()
    summary = profile_csv(args.path, sample_limit=args.sample)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
