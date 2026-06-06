from backend.services.autofix import generate_autofix_script


def test_generate_autofix_script():
    recs = [
        {"type": "impute", "column": "age", "method": "median"},
        {"type": "drop_duplicates", "subset": ["id"]},
        {"type": "outlier", "column": "age", "method": "iqr"},
    ]
    script = generate_autofix_script(recs)
    assert "df.to_csv('data_cleaned.csv'" in script
    assert "fillna" in script or "KNNImputer" in script
