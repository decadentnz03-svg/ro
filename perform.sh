set -euo pipefail
cd "$RUNNER_TEMP/work/engine"
dir=$GITHUB_WORKSPACE/output
case $PART in
0) ts='0.05 1.37 2.79 3.9 5.1 6.8 7.4 9.6 9.92 10.58 11.13 11.63 12.84 13.83 14.6 15.2 16.64 17.1 18.4 19.9 21.7 23.83 26.6 28.97';;
1) ts='29.8 31.22 32.5 33.56 35 36.1 37.5 38.45 39.3 40.4 41.45 41.9 42.78 44.78 46.4 48.25 49.5 50.79 51.48 52.61 53.9 56.3 57.65 59.92';;
esac
S=.23 node render.mjs still out/p $ts |tee "$dir/scan$PART.txt"
ffmpeg -loglevel error -pattern_type glob -i 'out/p/*.jpg' -vf 'scale=180:320,tile=6x4' -frames:v 1 -q:v 2 "$dir/look$PART.jpg"
