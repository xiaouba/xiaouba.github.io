#!/usr/bin/env bash
# Emacs C-c y b relies on stdout containing only the new file's absolute path.
set -euo pipefail

usage() {
  echo 'Usage: ./new.sh [--bundle] post-name' >&2
}

bundle=false
if [[ ${1:-} == --bundle ]]; then
  bundle=true
  shift
fi
if [[ $# -ne 1 || -z "$1" ]]; then
  usage
  exit 1
fi

cd "$(dirname "${BASH_SOURCE[0]}")"
name="$1"
# Also accept the native Hugo page-bundle path used by older callers.
if [[ "$name" == */index ]]; then
  name="${name%/index}"
  bundle=true
fi
case "$name" in
  ''|.|..|-*|*/*|*\\*|*[[:cntrl:]]*)
    echo '文章名必须是单个有效文件名；配图文章请使用 --bundle。' >&2
    exit 1
    ;;
esac

rel="content/posts/${name}.md"
if [[ "$bundle" == true ]]; then
  rel="content/posts/${name}/index.md"
fi
if [[ -e "content/posts/${name}.md" || -e "content/posts/${name}/index.md" ]]; then
  echo "文章已存在: $name" >&2
  exit 1
fi

if command -v hugo >/dev/null 2>&1; then
  hugo new "${rel#content/}" >&2
else
  if ! command -v python3 >/dev/null 2>&1; then
    echo '无 Hugo 模式需要 Python 3。' >&2
    exit 1
  fi
  python3 - "$rel" "$name" <<'PY'
from datetime import datetime
import json
from pathlib import Path
import sys

path = Path(sys.argv[1])
title = json.dumps(sys.argv[2].replace("-", " "), ensure_ascii=False)
date = datetime.now().astimezone().isoformat(timespec="seconds")
path.parent.mkdir(parents=True, exist_ok=True)
with path.open("x", encoding="utf-8", newline="\n") as file:
    file.write(f'''---
title: {title}
date: {date}
draft: true
author: "小藕霸霸"
categories: []
tags: []
description: ""
slug: ""
---

''')
PY
fi

[[ -f "$rel" ]] || { echo "未生成文件: $rel" >&2; exit 1; }
printf '%s\n' "$PWD/$rel"
