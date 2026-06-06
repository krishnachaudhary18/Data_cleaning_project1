import os
import json
from backend.services.profiler import profile_csv


def test_profile_csv(tmp_path):
    data = """id,name,age\n1,Alice,30\n2,Bob,\n3,Carol,25\n"""
    p = tmp_path / "sample.csv"
    p.write_text(data)
    res = profile_csv(str(p))
    assert res["row_count"] == 3
    assert res["column_count"] == 3
    assert "age" in res["columns"]
    # missingness field present
    assert "missingness" in res["columns"]["age"]
