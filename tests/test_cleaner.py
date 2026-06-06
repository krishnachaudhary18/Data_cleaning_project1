import json
from pathlib import Path
from backend.services.cleaner import recommend_imputation, exact_duplicates


def test_recommend_imputation_and_duplicates(tmp_path):
    data = """id,name,age\n1,Alice,30\n2,Alice,30\n3,Bob,\n4,Carol,25\n"""
    p = tmp_path / "data.csv"
    p.write_text(data)
    im = recommend_imputation(str(p), "age")
    assert "recommendation" in im
    dups = exact_duplicates(str(p))
    assert dups["duplicate_count"] >= 1
