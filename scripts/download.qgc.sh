#!/usr/bin/env bash
set -euo pipefail

VERSION="v5.0.8"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
BIN_DIR="$REPO_ROOT/bin"
DEST="$BIN_DIR/QGroundControl.AppImage"

mkdir -p "$BIN_DIR"

if [[ -f "$DEST" ]]; then
	echo "QGroundControl already exists at $DEST"
	chmod +x "$DEST"
	exit 0
fi

echo "Downloading QGroundControl ($VERSION)..."

curl -L --fail --retry 3 -o "$DEST" "https://github.com/mavlink/qgroundcontrol/releases/download/$VERSION/QGroundControl-x86_64.AppImage"

chmod +x "$DEST"

echo "Saved to $DEST"
