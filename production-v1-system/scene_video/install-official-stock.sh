#!/usr/bin/env bash
set -euo pipefail
test "$GITHUB_ACTIONS" = true
test "$RUNNER_ENVIRONMENT" = github-hosted
file=blender-${BLENDER_VERSION}-linux-x64.tar.xz
base=https://download.blender.org/release/Blender4.3
cd "$RUNNER_TEMP"
curl --proto '=https' --tlsv1.2 --fail --location --retry 2 --silent --show-error -O "$base/$file"
curl --proto '=https' --tlsv1.2 --fail --location --retry 2 --silent --show-error -O "$base/blender-${BLENDER_VERSION}.sha256"
grep -E "^[0-9a-fA-F]{64} +\*?${file//./\\.}$" "blender-${BLENDER_VERSION}.sha256" > exact-blender.sha256
test "$(wc -l < exact-blender.sha256)" -eq 1
sha256sum --check exact-blender.sha256
tar -xJf "$file"
printf '%s\n' "$RUNNER_TEMP/blender-${BLENDER_VERSION}-linux-x64" >> "$GITHUB_PATH"
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg xvfb mesa-utils libgl1-mesa-dri
python -m pip install --disable-pip-version-check Pillow==11.0.0
