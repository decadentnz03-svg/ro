#!/usr/bin/env bash
set -euo pipefail
cd roblox-system
cat episode01/cache/golden-tree.zip.* > /tmp/ep01-golden-tree.zip
echo '07e290332ea4c19278850e75b44bfe5373bd571084450f24aec6acd54da1887f  /tmp/ep01-golden-tree.zip' | sha256sum -c -
unzip -q /tmp/ep01-golden-tree.zip
