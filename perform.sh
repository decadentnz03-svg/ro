set -euo pipefail
cd "$RUNNER_TEMP/work/engine"
dir=$GITHUB_WORKSPACE/output
if [ "$PART" != master ];then
  first=$((6 * PART))
  FPS=12 S=.267 node render.mjs video out/shot.mp4 1 "$first" "$((first+6))" |tee "$dir/watch$PART.txt"
  mv out/shot.mp4 "$dir/part$PART.mp4"
else
  for i in $(seq 0 9);do echo "file '$GITHUB_WORKSPACE/cuts/part$i.mp4'";done > out/list.txt
  node sound.mjs mix2.json out/song.wav
  mkdir -p "$dir/qa"
  ffmpeg -v error -f concat -safe 0 -i out/list.txt -i out/song.wav -c:v libx264 -preset veryfast -crf 19 -c:a aac -b:a 128k -movflags +faststart "$dir/qa/motion.mp4"
  cat "$GITHUB_WORKSPACE/cuts"/watch* > "$dir/qa/tests.txt"
fi
