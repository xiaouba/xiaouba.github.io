#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

if [[ -x .venv/bin/python ]]; then
  exec .venv/bin/python scripts/publish.py "$@"
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo '缺少 Python 3，请按 README 安装校验依赖。' >&2
  exit 1
fi
exec python3 scripts/publish.py "$@"
