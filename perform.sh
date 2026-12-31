set -euo pipefail
cd "$RUNNER_TEMP/work/engine"
case $PART in
 0) ts='0.1 4 5.6 7.7 9.9 11 12.1 12.9 14.2 16.5 17.5 18.5 19.85 21.3 22.8 24 25.5 28.9';;
 1) ts='31.35 32.48 34.42 35.5 38.3 40.7 44.9 46.6 47.7 48.9 50.6 51.2 52.3 53.85 56.8 57.8 58.7 59.9';;
esac
S=.25 node render.mjs still out/p $ts
ffmpeg -loglevel error -pattern_type glob -i 'out/p/*.jpg' -vf 'scale=198:352,tile=6x3' -frames:v 1 -q:v 2 "$GITHUB_WORKSPACE/output/look$PART.jpg"
