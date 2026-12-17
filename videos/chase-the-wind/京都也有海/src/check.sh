set -eu
m=film/京都也有海.mp4
p=film/京都也有海_手機版.mp4
for f in "$m" "$p"; do
 ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels,duration -of compact "$f"
 ffmpeg -hide_banner -nostats -i "$f" -vf 'blackdetect=d=0.1:pix_th=0.08,freezedetect=n=-52dB:d=1.25' -af ebur128=peak=true:framelog=verbose -f null - 2>&1 | grep -E 'black_start|freeze_| I:| Peak:|frame=|Error'
done > review/quality.txt
python src/verify.py > review/hero.txt
python "$HOME/.agents/skills/h3-colab-video/scripts/verify_frames.py" --final "$m" --edl 剪接.csv --skip E02 > review/cuts.txt
