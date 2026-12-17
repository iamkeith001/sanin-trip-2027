"""Typeset the finished film. Draw only the graphics and particle layers over rendered movie frames."""
import os,sys,json,subprocess as sp,math,functools,random
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
root=Path(__file__).resolve().parents[1];os.chdir(root)
tmp=Path(os.getenv('TMPFILM',str(root/'cache')));frames=tmp/'final';out=Path(os.environ.get('FILM_OUT',str(root/'film')));out.mkdir(exist_ok=True)
shots=json.load(open('source/story.json'));sub=json.load(open('source/cues.json'))
cream='#fff6df';gold='#ffcf82';navy='#101d32'
@functools.lru_cache(None)
def face(size,latin=False):
 if latin:return ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc',size)
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',size,index=2)
def line(d,txt,x,y,size,col=cream,space=0,en=False):
 f=face(size,en)
 for c in txt:
  d.text((x,y),c,fill=col,font=f,anchor='lm',stroke_width=1,stroke_fill='#162636')
  x+=f.getlength(c)+space
 return x
@functools.lru_cache(None)
def graphic(i):
 a,b,k,name,en,_,_=shots[i];m=Image.new('RGBA',(1400,390));d=ImageDraw.Draw(m)
 if i in [0,14]:
  line(d,'THE WINTER WAITING ROOM' if not i else '2027    /    01.11    —    01.18',40,52,31,gold,5,True)
  e=line(d,name,34,175,148 if i==0 else 112,cream,8)
  if not i:
   d.rounded_rectangle((e+16,111,e+86,228),radius=6,fill='#a93120',outline=cream,width=2)
   line(d,'冬',e+27,145,46);line(d,'旅',e+27,194,46)
  d.line((43,288,126,288),gold,4)
  line(d,('山陰・海之京都・山陽' if not i else '六人同行・八天七夜'),156,288,46,cream,4)
 elif 1<=k<=8:
  d.line((43,46,102,46),gold,4)
  line(d,f'DAY  0{k}     /     JAN  {10+k}',124,46,39,gold,3,True)
  line(d,name,38,134,93,cream,5)
  line(d,en,44,220,32,cream,4,True)
 return layer(m)
def layer(m):
 box=m.getbbox()
 if not box:return None
 m=m.crop((max(0,box[0]-22),max(0,box[1]-22),min(m.width,box[2]+22),min(m.height,box[3]+22)))
 sh=Image.new('RGBA',m.size,(8,12,21,0));sh.putalpha(m.getchannel('A').filter(ImageFilter.GaussianBlur(5)))
 return cv.cvtColor(np.asarray(Image.alpha_composite(sh,m)),cv.COLOR_RGBA2BGRA)
@functools.lru_cache(None)
def caption(txt):
 m=Image.new('RGBA',(1600,130));d=ImageDraw.Draw(m)
 d.text((800,60),txt,anchor='mm',font=face(57),fill='#fffaf0',stroke_width=2,stroke_fill='#172337')
 assert m.getbbox()[0]>15
 return layer(m)
def overlay(im,o,x,y,g):
 if o is None or g<.005:return
 x=int(x);y=int(y);h,w=o.shape[:2];p=im[y:y+h,x:x+w]
 alpha=o[:,:,3:4].astype('float32')*(g/255.)
 p[:]=p+(o[:,:,:3].astype('float32')-p)*alpha
def clamp(x):return min(1,max(0,x))
def smooth(x):
 x=clamp(x);return x*x*(3-2*x)
X=np.arange(1920,dtype='float32')[None,:]/1920;Y=np.arange(1080,dtype='float32')[:,None]/1080
dark=1-.73*np.clip((Y-.72)/.25,0,1)**1.55-.16*((X-.5)**2+(Y-.5)**2)
wash=np.exp(-((X/.38)**2+(Y/.4)**2)*1.36)
rng=random.Random(284)
flakes=[(rng.random()*1920,rng.random()*1180,rng.uniform(.4,1.7),rng.random()*6.28) for _ in range(143)]
def paint(f,raw=None):
 t=(f-1)/24;i=next(i for i,q in enumerate(shots) if q[0]<=t<q[1]);a,b,k,title,en,*_=shots[i]
 im=cv.imread(str(frames/f'{f:04d}.jpg')) if raw is None else raw
 assert im is not None and im.shape==(1080,1920,3),f
 u=t-a;rem=b-t;hero=i in (0,14)
 if k in (0,1,3,4,7):
  # Snow layers at three depths. Deterministic drift.
  fx=im.copy()
  for x,y,z,ph in flakes[:143 if k in (0,1,3) else 58]:
   xx=(x+24*z*math.sin(t*.73+ph)-t*(90 if k==0 else 14)*z)%1970-25
   yy=(y+61*z*t+10*math.sin(t+ph))%1180-50
   cv.circle(fx,(int(xx),int(yy)),int(.7+1.4*z*z),(243,252,255),-1,cv.LINE_AA)
  cv.addWeighted(fx,.49,im,.51,0,im)
 if k==9:
  mist=np.zeros((270,480),np.float32)
  for j in range(64):
   h=(j/32+u*.57)%1
   x=106-u*7+12*math.sin(6*h+u*2+j*.23)+7*math.sin(j)
   y=147-112*h;cv.circle(mist,(int(x),int(y)),int(3+9*h),math.sin(math.pi*h)*.15,-1)
  mist=cv.resize(cv.GaussianBlur(mist,(35,35),7),(1920,1080))[:,:,None]
  im=cv.convertScaleAbs(im+(245-im.astype('float32'))*mist)
 fade=smooth((u-.04)/.64)*smooth((rem-.1)/.47)
 if not hero:fade*=smooth((4.66-u)/.6)
 if i==0:fade=smooth((u+.46)/.66)*smooth((rem-.1)/.52)
 factor=dark-(wash*(.42 if hero else .82)*fade if title else 0)
 mask=cv.merge([factor,factor,factor])
 im=cv.multiply(im,mask,dtype=cv.CV_8U)
 if title:
  overlay(im,graphic(i),87,72+26*(1-smooth(u/.79))**3,fade)
 for t1,t2,txt in sub:
  if t1<=t<t2:
   m=caption(txt);overlay(im,m,(1920-m.shape[1])//2,976-m.shape[0]//2,min(1,(t-t1+.04)*18,(t2-t+.02)*15));break
 if t>87:im=cv.convertScaleAbs(im,alpha=smooth(88-t))
 return im
def sheet(samples,where,read):
 m=np.zeros((220*((len(samples)+2)//3),1152,3),np.uint8)
 for j,f in enumerate(samples):
  fr=read(f);x=j%3*384;y=j//3*220
  m[y:y+216,x:x+384]=cv.resize(fr,(384,216),interpolation=cv.INTER_AREA)
 cv.imwrite(str(where),m,[cv.IMWRITE_JPEG_QUALITY,96])
samples=[int((a+min(2.15,(b-a)*.48))*24)+1 for a,b,*_ in shots]
if __name__=='__main__':
 if '--preview' in sys.argv:
  candidates=[f for f in samples if (frames/f'{f:04d}.jpg').exists()]
  sheet(candidates,tmp/'layout.jpg',paint);sys.exit()
 assert all((frames/f'{f:04d}.jpg').stat().st_size>15000 for f in range(1,2113))
 video=out/'冬日候車室.mp4'
 p=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-i','audio/master.wav','-c:v','libx264','-crf','16','-preset','veryfast','-threads','6','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=冬日候車室｜山陰・海之京都・山陽','-metadata','comment=2027 年 1 月出發前旅遊預告。插畫與微縮場景為想像示意。',str(video)],stdin=sp.PIPE)
 cv.setNumThreads(3)
 for f in range(1,2113):
  im=paint(f)
  if f==24:cv.imwrite(str(out/'冬日候車室_封面.jpg'),im,[cv.IMWRITE_JPEG_QUALITY,97])
  if f%240==0:print('frame',f,flush=True)
  p.stdin.write(im.data)
 p.stdin.close();assert p.wait()==0
