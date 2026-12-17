"""Every frame of I10 should match its counterpart in the approved 60 s edit."""
import numpy as np, subprocess as sp, hashlib
from pathlib import Path
def get(file,ts):
 buf=sp.check_output(['ffmpeg','-v','error','-ss',str(ts),'-i',file,'-an','-frames:v','108','-vf','scale=320:180:flags=area,crop=320:122:0:0','-pix_fmt','gray','-f','rawvideo','-'])
 return np.frombuffer(buf,np.uint8).reshape(108,-1).astype(np.float32)
checksum='37efbc43e94a36a93f89ea74ca7085422acd170113926b384967937089aedeae'
for file in ('../shots/I/clip_smooth.mp4','../shots/I/take_a/clip_linear.mp4'):
 assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==checksum
print('Source verified against take A',checksum)
ref=get('../film/追風，向日本海.mp4',40)
for fn in ['film/第九件行李_迴廊版.mp4','film/第九件行李_迴廊版_手機版.mp4']:
 seq=get(fn,36.5)
 nearest=np.array([np.square(ref-row).mean(axis=1).argmin() for row in seq])
 tally=np.sum(nearest==np.arange(108))
 print(fn, 'exact frame matches',tally,'/ 108', 'mean abs pixel error',round(float(np.abs(seq-ref).mean()),3))
 assert tally==108
