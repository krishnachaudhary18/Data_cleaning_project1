import os
import sys
from fastapi import FastAPI, HTTPException

# Make backend.services importable when running uvicorn from project root
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.append(ROOT)

from backend.services.profiler import profile_csv
from backend.services.cleaner import recommend_imputation, exact_duplicates, fuzzy_duplicates, isolation_forest_outliers
from backend.services.autofix import generate_autofix_script

app = FastAPI(title="DataSherlock - Minimal API")
from fastapi.staticfiles import StaticFiles

# Mount static UI
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
if os.path.isdir(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def ui_root():
    return {"ui": "/static/index.html"}


@app.get("/profile")
def profile(path: str):
    try:
        return profile_csv(path)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/clean")
def clean(path: str, impute: str = None, dups: bool = False, fuzzy: str = None, isoforest: bool = False):
    """Run selected cleaner actions and return summaries."""
    out = {}
    try:
        if impute:
            out['impute'] = recommend_imputation(path, impute)
        if dups:
            out['duplicates'] = exact_duplicates(path)
        if fuzzy:
            out['fuzzy'] = fuzzy_duplicates(path, fuzzy)
        if isoforest:
            out['isolation_forest'] = isolation_forest_outliers(path)
        return out
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/autofix")
def autofix(recommendations: list):
    """Accepts a list of recommendation dicts and returns a generated pandas script.

    Recommendation dict example: {"type": "impute", "column": "age", "method": "median"}
    """
    try:
        script = generate_autofix_script(recommendations)
        return {"script": script}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

