set -eu
python src/mix.py
ffmpeg -hide_banner -nostats -y -i "$T/mix.wav" -af 'loudnorm=I=-15.5:TP=-1.9:LRA=10:print_format=summary' -ar 48000 sound/master.wav 2>"$T/mixed.log"
m=film/京都也有海.mp4
p=film/京都也有海_手機版.mp4
ffmpeg -v error -y -i "$T/video.mp4" -i sound/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -b:a 256k -metadata title='京都也有海？｜日本冬日八天七夜' -metadata comment='行前創作。景色示意與實景照片混剪，來源與授權詳見影像與景點來源.md。' -movflags +faststart "$m"
ffmpeg -v error -y -i "$m" -vf scale=1280:720:flags=lanczos -c:v libx264 -crf 22 -preset veryfast -threads 7 -c:a aac -ar 48000 -b:a 160k -movflags +faststart "$p"
python src/credits.py
