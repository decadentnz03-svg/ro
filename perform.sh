set -euo pipefail
cd "$RUNNER_TEMP/work/engine"
case $PART in
 0) ts='0.6 3.9 5.9 7.6 9.6 11 11.89 12.8 14.17 16.72 17.5 18.45 19.4 21.6 24.3 25.7 28.4 30.5';;
 1) ts='31.6 33 35 37 38.75 40 42 43.6 44.5 47.6 49.4 50.74 52 53.8 55.5 57.75 58.8 59.8';;
esac
S=.25 node render.mjs still out/p $ts
ffmpeg -loglevel error -pattern_type glob -i 'out/p/*.jpg' -vf 'scale=198:352,tile=6x3' -frames:v 1 -q:v 2 "$GITHUB_WORKSPACE/output/look$PART.jpg"
if [ "$PART" = 0 ];then
 S=1 node render.mjs video out/test.mp4 1 17 19 | tee "$GITHUB_WORKSPACE/output/timing.txt"
fi
