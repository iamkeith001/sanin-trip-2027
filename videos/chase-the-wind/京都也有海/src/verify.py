from design import *
import subprocess as sp
import hashlib
assert hashlib.sha256(Path('../shots/I/clip_smooth.mp4').read_bytes()).digest()==hashlib.sha256(Path('../shots/I/take_a/clip_linear.mp4').read_bytes()).digest()
def signal(path,t,n):
 buf=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',path,'-an','-frames:v',str(n),'-vf','scale=960:540:force_original_aspect_ratio=increase:flags=lanczos,crop=960:540,scale=384:216:flags=area,crop=370:100:6:53','-pix_fmt','gray','-f','rawvideo','-'])
 data=np.frombuffer(buf,np.uint8).reshape(n,100,370).astype(np.float32)
 for v in data:v-=cv.GaussianBlur(v,(25,25),5)
 return data
for f in ['film/京都也有海.mp4','film/京都也有海_手機版.mp4']:
 print(f)
 for k,t,n,off,src in [('E',7,120,0,'../shots/E/clip.mp4'),('I',125,108,3,'../shots/I/take_a/clip_linear.mp4')]:
  ref=signal(src,0,n+15);out=signal(f,t,n)
  if k=='E':
   ref[:,:,68:301]=0;out[:,:,68:301]=0;out/=0.60
  ref=ref.reshape(n+15,-1);out=out.reshape(n,-1)
  best=np.array([np.square(ref-row).mean(axis=1).argmin() for row in out])
  match=np.sum(best==np.arange(n)+off)
  print(k,'nearest matches',match,'/',n,'overall best starting frame',np.argmin([np.square(ref[i:i+n]-out).mean() for i in range(16)]),'expected',off)
  assert match>=.96*n
