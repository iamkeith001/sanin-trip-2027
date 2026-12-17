set -eu
: "${T:?Set T to the temporary render directory}"
python src/movie.py preview
for i in 0 1 2; do
 python src/movie.py "$i" >"$T/part$i.log" 2>&1 &
 eval "pid$i=$!"
done
wait "$pid0"
wait "$pid1"
wait "$pid2"
printf 'file p0.mp4\nfile p1.mp4\nfile p2.mp4\n' > "$T/parts.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$T/parts.txt" -c copy "$T/video.mp4"
ffprobe -v error -show_entries stream=nb_frames,duration -of compact "$T/video.mp4"
