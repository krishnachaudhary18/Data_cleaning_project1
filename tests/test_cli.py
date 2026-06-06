import json
import subprocess
import sys


def run_cli(args):
    return subprocess.check_output([sys.executable, "-m", "backend.cli"] + args, text=True)


def test_profile_cli(tmp_path):
    data = """id,name,age
1,Alice,30
2,Bob,
3,Carol,25
"""
    p = tmp_path / "sample.csv"
    p.write_text(data)
    out = run_cli(["profile", str(p)])
    res = json.loads(out)
    assert res["row_count"] == 3
    assert res["column_count"] == 3
    assert "age" in res["columns"]


def test_clean_cli(tmp_path):
    data = """id,name,age
1,Alice,30
2,Alice,30
3,Bob,
4,Carol,25
"""
    p = tmp_path / "data.csv"
    p.write_text(data)
    out = run_cli(["clean", str(p), "--impute", "age", "--dups"]) 
    res = json.loads(out)
    assert "impute" in res
    assert "duplicates" in res