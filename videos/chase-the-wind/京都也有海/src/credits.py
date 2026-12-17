"""Embed credits in both copies and verify each audio/video bitstream was preserved."""
from pathlib import Path
import subprocess as sp,os,shutil,json
def check(f):
 return sp.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0','-c','copy','-f','streamhash','-hash','sha256','-'])
credits=Path('影像與景點來源.md').read_text().replace('](','] (')
with open('review/封裝驗證.txt','w') as h:
 for film in sorted(Path('film').glob('京都也有海*.mp4')):
  temp=Path(os.environ['T'])/film.name
  sp.run(['ffmpeg','-y','-v','error','-i',str(film),'-map','0','-c','copy','-metadata','comment='+credits,'-movflags','+faststart',str(temp)],check=True)
  hashes=check(temp)
  assert check(film)==hashes
  info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','format_tags=comment:stream=duration,nb_frames','-of','json',str(temp)]))
  assert 'brian25_tw' in info['format']['tags']['comment'] and info['streams'][0]['nb_frames']=='4320'
  print(film.name,info['streams'],hashes.decode(),file=h)
  shutil.move(temp,film)
