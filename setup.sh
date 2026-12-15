#!/usr/bin/env bash
#
# GreenShift development environment bootstrapper.
# Safe to run repeatedly from any working directory.
#
# Usage:
#   bash setup.sh
#   bash setup.sh --skip-frontend
#   bash setup.sh --help

set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$SCRIPT_DIR"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
VENV_DIR="$BACKEND_DIR/.venv"
SKIP_FRONTEND=false

log() {
  printf '\n[GreenShift] %s\n' "$*"
}

fail() {
  printf '\n[GreenShift] ERROR: %s\n' "$*" >&2
  exit 1
}

usage() {
  cat <<'USAGE'
GreenShift Google Cloud Shell setup

Usage:
  bash setup.sh                 Set up Python and frontend dependencies
  bash setup.sh --skip-frontend Set up only the Python backend
  bash setup.sh --help          Show this help

The script creates backend/.venv and installs backend/requirements.txt.
It runs npm ci in frontend/ using the committed package-lock.json.
It does not install OS packages, configure AWS credentials, or deploy AWS
resources. Those steps are intentionally kept separate from environment setup.
USAGE
}

for arg in "$@"; do
  case "$arg" in
    --skip-frontend)
      SKIP_FRONTEND=true
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      fail "Unknown option: $arg (use --help for usage)."
      ;;
  esac
done

[[ -d "$BACKEND_DIR" ]] || fail "Backend directory not found: $BACKEND_DIR"
[[ -f "$BACKEND_DIR/requirements.txt" ]] || fail "Missing backend/requirements.txt."
[[ -d "$FRONTEND_DIR" ]] || fail "Frontend directory not found: $FRONTEND_DIR"

command -v python3 >/dev/null 2>&1 || fail "Python 3 is required. Open a standard (non-ephemeral) Google Cloud Shell session and check that python3 is available."

PYTHON_VERSION="$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:3])))')"
python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' \
  || fail "Python 3.10 or newer is required; found $PYTHON_VERSION."

log "Using Python $PYTHON_VERSION"

# Recreate the virtual environment only when it is missing or unusable.
if [[ ! -x "$VENV_DIR/bin/python" ]] || ! "$VENV_DIR/bin/python" -c 'import sys' >/dev/null 2>&1; then
  if [[ -e "$VENV_DIR" ]]; then
    log "Existing virtual environment is unusable; recreating it."
    rm -rf "$VENV_DIR"
  else
    log "Creating backend virtual environment."
  fi
  python3 -m venv "$VENV_DIR"
fi

log "Installing backend dependencies."
"$VENV_DIR/bin/python" -m pip install --upgrade pip
"$VENV_DIR/bin/python" -m pip install -r "$BACKEND_DIR/requirements.txt"

if [[ "$SKIP_FRONTEND" == false ]]; then
  command -v node >/dev/null 2>&1 || fail "Node.js is required for the frontend. Google Cloud Shell normally includes Node.js. Start a standard Cloud Shell session or install a supported Node.js release (20.19+ or 22.12+) and rerun this script."
  command -v npm >/dev/null 2>&1 || fail "npm is required for the frontend. Install Node.js with npm and rerun this script."

  NODE_VERSION="$(node -p 'process.versions.node')"
  NODE_SUPPORTED="$(node -e 'const [major, minor] = process.versions.node.split(".").map(Number); process.stdout.write(String((major === 20 && minor >= 19) || (major === 22 && minor >= 12) || major > 22));')"
  [[ "$NODE_SUPPORTED" == "true" ]] || fail "Vite 8 requires Node.js 20.19+ or 22.12+. Found $NODE_VERSION. Switch to a supported Node.js version and rerun this script."

  log "Using Node.js $NODE_VERSION and npm $(npm --version)."

  [[ -f "$FRONTEND_DIR/package.json" ]] || fail "Missing frontend/package.json."
  [[ -f "$FRONTEND_DIR/package-lock.json" ]] || fail "Missing frontend/package-lock.json; commit the lockfile so installs are reproducible."

  log "Installing frontend dependencies with npm ci."
  (
    cd "$FRONTEND_DIR"
    npm ci --no-audit --no-fund
  )
else
  log "Skipping frontend dependency installation (--skip-frontend)."
fi

log "Environment setup completed successfully."
printf '\nNext steps:\n'
printf '  Backend API:  cd "%s" && source .venv/bin/activate && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload\n' "$BACKEND_DIR"

if [[ "$SKIP_FRONTEND" == false ]]; then
  printf '  Frontend UI:  cd "%s" && npm run dev -- --host 0.0.0.0\n' "$FRONTEND_DIR"
fi

printf '\nCloud Shell: use Web Preview to open ports 8000 (API) and 5173 (frontend).\n'
