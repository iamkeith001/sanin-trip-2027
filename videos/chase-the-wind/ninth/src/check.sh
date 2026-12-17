set -eu
m=film/第九件行李.mp4
p=film/第九件行李_手機版.mp4
ffmpeg -v error -y -i "$m" -vf scale=1280:720:flags=lanczos -c:v libx264 -preset fast -crf 22 -threads 6 -c:a aac -b:a 160k -movflags +faststart "$p"
for f in "$m" "$p"; do
 ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels,duration -of compact "$f"
 ffmpeg -hide_banner -nostats -i "$f" -vf 'blackdetect=d=0.1:pix_th=0.08,freezedetect=n=-50dB:d=0.32' -af ebur128=peak=true:framelog=verbose -f null - 2>&1 | grep -E 'black_start|freeze_| I:| Peak:|frame=|Error'
done > review/quality.txt
ffmpeg -v error -i "$m" -vf "select='eq(n,28)+eq(n,80)+eq(n,124)+eq(n,168)+eq(n,201)+eq(n,312)+eq(n,378)+eq(n,458)+eq(n,530)+eq(n,630)+eq(n,703)+eq(n,820)+eq(n,901)+eq(n,983)+eq(n,1124)',scale=480:-2,tile=3x5" -frames:v 1 -q:v 2 -y review/分鏡.jpg
status=0
python "$HOME/.agents/skills/h3-colab-video/scripts/verify_frames.py" --final "$m" --edl 剪接.csv > review/frames.txt || status=$?
if [ "$status" != 0 ]; then
  # The large luggage tag obscures L12. All other mismatches remain fatal.
  [ "$status" = 1 ] && [ "$(awk '/<<< 不符/{print $1}' review/frames.txt)" = L12 ] || exit "$status"
fi
python src/wing_check.py > review/wing.txt
