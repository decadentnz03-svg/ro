#!/usr/bin/env bash
set -euo pipefail
stage=$1
case "$stage" in
  keys)
    cd "$RUNNER_TEMP"
    umask 077
    openssl req -x509 -nodes -newkey rsa:3072 -keyout render.key -out "job-$PART.pem" -subj "/CN=render-$GITHUB_RUN_ID-$PART" -days 1 2>/dev/null
    ;;
  start)
    cd "$RUNNER_TEMP"
    if ! command -v ffmpeg >/dev/null || ! command -v Xvfb >/dev/null; then
      sudo apt-get update -qq
      sudo apt-get install -y --no-install-recommends ffmpeg xvfb xauth
    fi
    command -v google-chrome
    node --version
    export LIBGL_ALWAYS_SOFTWARE=1
    echo "Waiting for the sealed production files for $GITHUB_RUN_ID, set $GROUP"
    for i in $(seq 1 100); do
      if curl -sLf --max-time 25 "https://raw.githubusercontent.com/$GITHUB_REPOSITORY/ep02-input-$GITHUB_RUN_ID-$GROUP/scenes.cms" -o sealed.cms; then
         if openssl cms -decrypt -binary -inform DER -in sealed.cms -recip "job-$PART.pem" -inkey render.key -out project.tar.gz 2>/dev/null && echo "$SOURCE_SHA  project.tar.gz" | sha256sum --check; then
           break
         fi
      fi
      sleep 6
    done
    echo "$SOURCE_SHA  project.tar.gz" | sha256sum --check
    mkdir -p work
    tar xzf project.tar.gz -C work
    cd work/engine
    npm ci --no-fund --no-audit --ignore-scripts
    mkdir -p out
    cat > browser.sh <<'BROWSER'
#!/bin/bash
export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=4
exec google-chrome "${@/--use-angle=vulkan/--use-angle=gl}" --use-gl=angle --ozone-platform=x11 --disable-dev-shm-usage --enable-webgl --disable-software-rasterizer
BROWSER
    chmod +x browser.sh
    export SHELL_EXE=$PWD/browser.sh M=./bao.js LEN=60 J=1 Q=.03 GPU=1
    cd "$GITHUB_WORKSPACE"
    mkdir -p output
    xvfb-run -a -s "-screen 0 1280x960x24 -nolisten tcp" bash "$GITHUB_WORKSPACE/perform.sh"
    ;;
esac
