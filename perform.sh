set -euo pipefail
cd "$RUNNER_TEMP/work/engine"
dir=$GITHUB_WORKSPACE/output
if [ "$PART" != master ]; then
  first=$((4 * PART))
  end=$((first + 4))
  S=1 node render.mjs video "out/scene.mp4" 1 "$first" "$end" |tee "$dir/watch$PART.txt"
  ffmpeg -v error -i out/scene.mp4 -c:v libx264 -crf 17 -preset medium -maxrate 10M -bufsize 15M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an "$dir/part$PART.mp4"
  test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$dir/part$PART.mp4")" = 96
  exit
fi
mkdir -p "$dir/qa"
cat "$GITHUB_WORKSPACE/cuts"/watch* > "$dir/qa/tests.txt"
for i in $(seq 0 14);do echo "file '$GITHUB_WORKSPACE/cuts/part$i.mp4'";done > out/list.txt
ffmpeg -v error -f concat -safe 0 -i out/list.txt -c copy -movflags +faststart out/silent.mp4
test -s ../music/aura-eyes.mp3
node sound.mjs mix2.json out/song.wav
ffmpeg -v error -i out/silent.mp4 -i out/song.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -metadata title='Ba và chiếc xe nôi' out/music.mp4
ffprobe -v error -show_format -show_streams -of json out/music.mp4 > "$dir/qa/probe.json"
ffmpeg -hide_banner -nostats -xerror -i out/music.mp4 -af ebur128=peak=true:framelog=verbose -vf 'blackdetect=d=0.10,freezedetect=n=-57dB:d=0.65' -f null - 2> "$dir/qa/test.log"
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 out/music.mp4)" = 1440
ffmpeg -v error -i out/music.mp4 -vf "fps=1,scale=180:320,tile=6x5" -fps_mode vfr -q:v 2 "$dir/qa/board%d.jpg"
ffmpeg -v error -ss 58.9 -i out/music.mp4 -frames:v 1 -q:v 1 "$dir/qa/last.jpg"
cd out
sha256sum music.mp4 silent.mp4 > "$dir/qa/check.txt"
for version in music silent;do
  test "$(stat -c%s "$version.mp4")" -lt 99000000
  split -b 20M -d "$version.mp4" "$dir/$version"
done
