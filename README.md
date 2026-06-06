<!-- CI badges for repository -->
[![CI](https://github.com/krishnachaudhary18/Data_cleaning_project1/actions/workflows/ci.yml/badge.svg)](https://github.com/krishnachaudhary18/Data_cleaning_project1/actions/workflows/ci.yml)
[![Docker Image](https://github.com/krishnachaudhary18/Data_cleaning_project1/actions/workflows/publish-docker.yml/badge.svg)](https://github.com/krishnachaudhary18/Data_cleaning_project1/actions/workflows/publish-docker.yml)
[![PyPI](https://img.shields.io/pypi/v/datasherlock.svg)](https://pypi.org/project/datasherlock)

DataSherlock AI - Minimal Starter

This repository is a minimal starter for the DataSherlock AI implementation plan.


Quick start (Windows PowerShell):

1. Create a virtualenv and install dependencies:

```powershell
.
\scripts\setup_env.ps1
```

CI

This repository includes a GitHub Actions workflow at `.github/workflows/ci.yml` that runs the test suite on push and pull requests.

2. Run the CLI profiler on a CSV:

```powershell
python scripts/run_profiler.py sample.csv
```

3. Run the FastAPI app (optional):

```powershell
uvicorn backend.api.main:app --reload
```

Notes

- The code includes lightweight fallbacks so many operations work without `pandas` or `scikit-learn`. If `pandas`/`sklearn` are available, the code will use them automatically for richer behavior.
- On some Windows machines Application Control policies may block native DLLs used by `pandas`/`numpy`. If you see errors like:

	"DLL load failed while importing np_datetime: An Application Control policy has blocked this file"

	then either ask IT to allowlist the virtualenv site-packages folder or run the tools in WSL / a Linux environment.

Files of interest

- `backend/services/profiler.py` — CSV profiler (stdlib only)
- `backend/services/cleaner.py` — cleaner utilities (pandas preferred; fallback CSV implementations included)
- `backend/services/autofix.py` — generates pandas scripts from recommendations
- `scripts/run_profiler.py`, `scripts/run_cleaner.py` — CLI runners (these now add the project root to `sys.path` so they can be run directly)

Example: run the cleaner tools

```powershell
python scripts/run_cleaner.py sample.csv --impute age --dups
```

Installable CLI

You can install the project in editable mode to get a `datasherlock` console script:

```powershell
pip install -e .
datasherlock profile sample.csv
datasherlock clean sample.csv --impute age --dups
```

Docker (recommended for consistent environment)

Build and run the test image (Linux container):

```bash
docker build -t datasherlock:latest .
docker run --rm datasherlock:latest
```

Or with docker-compose (bind-mounts current directory):

```bash
docker compose up --build --abort-on-container-exit
```

Running inside Docker avoids Windows-specific Application Control issues with native wheels.

Production image

Build a smaller production image (multi-stage) and run the FastAPI app:

```bash
docker build -f Dockerfile.prod -t datasherlock:prod .
docker run -p 8000:8000 --rm datasherlock:prod
```

The service will be available at `http://localhost:8000`.

Publishing Docker images

You can automatically publish Docker images to GitHub Container Registry when you create a tag (e.g., `v1.0.0`). The repository includes a workflow at `.github/workflows/publish-docker.yml` which builds multi-arch images from `Dockerfile.prod` and pushes to `ghcr.io/<owner>/datasherlock` using the repository's `GITHUB_TOKEN`.

To enable publishing to GHCR for your repository, ensure `GITHUB_TOKEN` has `packages: write` permission (default for GitHub Actions) and that packages are enabled for the repository.

Once the workflow runs on tag push, you'll have images like `ghcr.io/<owner>/datasherlock:latest` and `ghcr.io/<owner>/datasherlock:<sha>` available in your GitHub Packages.

Release steps

Use the included release scripts to create a git tag and (optionally) a GitHub release via the `gh` CLI.

POSIX (macOS/Linux):

```bash
./scripts/release.sh v1.0.0
```

Windows PowerShell:

```powershell
.\scripts\release.ps1 -Version v1.0.0
```

The scripts will push the tag to `origin`. If the GitHub CLI (`gh`) is installed and authenticated, they will also create a GitHub Release entry.

If you'd like, I can:
- Add more examples to `README.md`.
- Create a small CLI wrapper that sets up the venv and runs tests.
- Improve fallback behavior for additional edge cases.

Demo

There is a small demo dataset at `datasets/sample.csv` and an example script at `examples/demo.py` showing common usage:

```bash
python examples/demo.py
```

This will print a profiling summary, a recommendation for the `age` column, and detected duplicates for the sample dataset.

Notebook demo

There is also a Jupyter notebook demo at `notebooks/demo.ipynb` that runs the same examples. Open it with Jupyter Lab or Notebook and run the cells.

Publish to PyPI

The repository includes a GitHub Actions workflow at `.github/workflows/publish-pypi.yml` that builds `sdist` and `wheel` and publishes to PyPI when you push a tag (e.g., `v1.0.0`).

To enable publishing:

1. Create a PyPI API token (on https://pypi.org) with the desired scope.
2. Add a repository secret named `PYPI_API_TOKEN` containing the token.
3. Push a git tag (e.g., `git tag v1.0.0 && git push origin v1.0.0`).

The workflow will run and publish the package to PyPI.

Create a Release (GitHub)

You can create a GitHub release by tagging the repository. The project includes a workflow at `.github/workflows/release-on-tag.yml` that will run when you push tags like `v1.0.0`.

Quick helper scripts are provided in the `scripts/` folder:

- `scripts/create_release.sh` — Tag and push on POSIX systems.
- `scripts/create_release.ps1` — Tag and push on Windows PowerShell.

Example:

```bash
# POSIX
./scripts/create_release.sh v1.0.0

# PowerShell (Windows)
./scripts/create_release.ps1 -Tag v1.0.0
```

The workflow will build the distributions, create a GitHub Release, and attach a `dist.zip` containing built artifacts.
