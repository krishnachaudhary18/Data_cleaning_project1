#!/usr/bin/env bash
set -euo pipefail
VENV_PATH=".venv"
if [ ! -d "$VENV_PATH" ]; then
  python3 -m venv "$VENV_PATH"
fi
# shellcheck disable=SC1091
. "$VENV_PATH/bin/activate"
python -m pip install --upgrade pip
pip install -r requirements.txt
cat <<'EOF'
Activated virtualenv. Use:
  source .venv/bin/activate
EOF
