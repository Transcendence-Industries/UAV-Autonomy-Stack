#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
EXEC_PATH="$REPO_ROOT/bin/QGroundControl.AppImage"

if [[ ! -f "$EXEC_PATH" ]]; then
	echo "QGroundControl AppImage not found at $EXEC_PATH"
	echo "Run scripts/download.qgc.sh first."
	exit 1
fi

chmod +x "$EXEC_PATH"

"$EXEC_PATH"
