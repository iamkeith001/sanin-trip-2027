"""From ninth/, python src/film.py. One frame per 1/24 second."""
import csv,json,subprocess as sp
from pathlib import Path
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
cv.setNumThreads(3)
W,H=1920,1080
edl=json.load(open('src/timeline.json'))
def smooth(x):x=min(1,max(x,0));return x*x*(3-2*x)
@lru_cache(None)
def font(n,j=0):
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+['Songti.ttc','DIN Alternate Bold.ttf','Courier New Bold.ttf','Baskerville.ttc'][j],n,index=2 if not j else 0)
cream='#fff6df';gold='#ffce8a';ink='#212539';red='#bf3826'
def text(d,x,y,txt,n,gap=0,c=cream,j=0,center=False):
 f=font(n,j)
 if center:x-=.5*(sum(f.getlength(l) for l in txt)+(len(txt)-1)*gap)
 for l in txt:
  d.text((x,y),l,font=f,fill=c,anchor='lm');x+=gap+f.getlength(l)
@lru_cache(None)
def printart(k,label=''):
 m=Image.new('RGBA',{'dialog':(1140,165),'ticket':(745,214),'main':(1080,280),'location':(620,152)}[k]);d=ImageDraw.Draw(m)
 if k=='dialog':text(d,570,74,label,65,6,'#fffdf8',0,True)
 if k=='location':
  cn,en=label.split('/')
  d.rectangle((15,25,21,128),fill='#ff773f')
  text(d,47,53,cn,65,8);text(d,51,111,en,26,4,gold,1)
 if k=='main':
  text(d,19,38,'THE NINTH SUITCASE',32,8,gold,3)
  text(d,9,142,'第九件行李',132,10)
  text(d,23,247,'11 — 18  JAN     /     2027',33,5,cream,1)
 if k=='ticket':
  d.rounded_rectangle((10,10,729,197),radius=12,fill='#fff1d6')
  d.rounded_rectangle((10,10,155,197),radius=12,fill=red);d.rectangle((125,10,155,197),fill=red)
  text(d,39,48,'B A G',24,0,cream,2);text(d,36,118,'09',91,1,cream,1)
  text(d,189,52,'YGJ   /   OKJ',27,2,ink,2)
  text(d,184,124,'日本海的風',53,4,ink)
  for y in range(16,197,14):d.line((502,y,502,y+7),fill='#ac9a84',width=2)
  text(d,530,57,'0.00 KG',42,2,red,1)
  rng=np.random.default_rng(9);x=533
  while x<699:
   w=int(rng.integers(1,6));d.rectangle((x,104,x+w,168),fill=ink);x+=w+int(rng.integers(2,7))
 shadow=Image.new('RGBA',m.size,(6,15,22,0));shadow.putalpha(m.getchannel('A').filter(ImageFilter.GaussianBlur(4)))
 a=np.asarray(Image.alpha_composite(shadow,m))
 return a[:,:,:3][:,:,::-1].astype('float32'),a[:,:,3:4].astype('float32')/255
def put(im,k,x,y,g,label=''):
 tx,alpha=printart(k,label);h,w=tx.shape[:2];r=im[y:y+h,x:x+w];r+=(tx-r)*(alpha*g)
def shade(w,h,x,y):return np.exp(-((np.arange(W)[None,:]-x)/w)**2-((np.arange(H)[:,None]-y)/h)**2).astype('float32')[:,:,None]
bottom=shade(960,200,960,1008);left=shade(665,254,210,914);large=shade(991,698,276,465)
locs=[(7.52,10.41,'境港/SAKAIMINATO'),(14.55,17.64,'城崎溫泉/KINOSAKI ONSEN'),(20.28,24.2,'天橋立/AMANOHASHIDATE'),(27.84,30.45,'鳥取砂丘/TOTTORI'),(36.83,40.78,'吉備津神社/KIBITSU SHRINE'),(43.36,47.45,'倉敷/KURASHIKI')]
def paint(frame,t,cover=False):
 if 7<=t<10.5:
  z=1+.161*(1-smooth((t-7)/3.48))
  frame=cv.warpAffine(frame,cv.getRotationMatrix2D((959.5,539.5),0,z),(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
 im=frame.astype('float32')
 if 7<=t<7.5:
  # Ease AgX movie-texture contrast into the Rec.709 source after the camera cuts.
  g=1-smooth((t-7)/.5)
  table=np.stack([np.interp(np.arange(256),p,q) for p,q in [
   ([0,53,95,134,255],[0,45,102,151,255]),
   ([0,49,104,184,255],[0,40,108,177,229]),
   ([0,40,111,237,255],[0,26,114,209,232])]],axis=1).astype('float32')
  im+=(cv.LUT(frame,table.reshape(256,1,3))-im)*g
 if 26.5<=t<=28.5:
  j=round((t-26.5)*24)+1;part=cv.imread('../gust/%04d.png'%j,cv.IMREAD_UNCHANGED)
  g=.52*np.sin(np.pi*(j-1)/48)**2;alpha=g*part[:,:,3:4].astype('float32')/255
  im+=(part[:,:,:3].astype('float32')-im)*alpha
  im+=(255-im)*.49*np.exp(-((t-27.48)/.102)**2)
 if 19.7<t<20.3:im+=(255-im)*.43*np.exp(-((t-19.975)/.126)**2)
 for a,b,label in [(0,2.5,'六個人，八件行李。'),(2.55,4.71,'那這件是誰的？'),(32.18,36.48,'我們六個人的。')]:
  if a<=t<b:
   g=smooth((t-a)/(.2 if a<4 else .68))*smooth((b-t)/.19)
   im*=1-bottom*(.77*g);put(im,'dialog',390,871,g,label)
 for a,b,label in locs:
  if a<=t<b:
   g=smooth((t-a)/.37)*smooth((b-t)/.3);im*=1-left*(.58*g)
   put(im,'location',102,822+round(22*(1-g)),g,label)
 if t>=48.5 or cover:
  g=1 if cover else smooth((t-48.5)/.62)
  im*=1-large*(.73*g);put(im,'main',110,275,g)
  if t>=49.99:
   p=smooth((t-49.99)/.175)
   put(im,'ticket',116,611+int(24*(1-p)),p)
 if t>53.94:im*=smooth((54.5-t)/.56)
 return np.clip(im,0,255).astype('uint8')
def clip(k):
 if k=='X':return Path('../ninth/intro.mp4')
 s=Path('../shots')/k/'clip_smooth.mp4'
 return s if s.exists() else s.parent/'clip.mp4'
def render():
 table=[]
 for i,((k,a,start),(_,b,_)) in enumerate(zip(edl,edl[1:])):
  fn=clip(k);n=round((b-a)*24);cap=cv.VideoCapture(str(fn))
  assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS)-24)<.001 and cap.get(cv.CAP_PROP_FRAME_COUNT)>=start+n,(k,n,start,cap.get(cv.CAP_PROP_FRAME_COUNT))
  cap.release();table.append([f'{k}{i+1:02d}',a,b,str(fn),start])
 with open('剪接.csv','w') as h:
  c=csv.writer(h);c.writerow(['鏡號','開始秒','結束秒','片段','起格']);c.writerows(table)
 enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-i','sound/master.wav','-c:v','libx264','-preset','veryfast','-threads','7','-crf','15','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','288k','-movflags','+faststart','-metadata','title=第九件行李｜迴廊版','-metadata','comment=AI 生成旅遊意象｜2027 年 1 月山陰、海之京都、山陽出發前預告。','film/第九件行李_迴廊版.mp4'],stdin=sp.PIPE)
 for label,a,b,fn,start in table:
  print(label,a,b,flush=True);n=round((b-a)*24)
  cmd=['ffmpeg','-v','error','-i',fn,'-an','-vf',f'trim=start_frame={start}:end_frame={start+n},setpts=PTS-STARTPTS,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080','-pix_fmt','bgr24','-f','rawvideo','-']
  dec=sp.Popen(cmd,stdout=sp.PIPE)
  for j in range(n):
   t=a+j/24
   im=np.frombuffer(dec.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
   enc.stdin.write(paint(im,t).data)
   if round(t*24)==124:cv.imwrite('film/封面.jpg',paint(im,124/24,True),[cv.IMWRITE_JPEG_QUALITY,97])
  dec.stdout.close();assert dec.wait()==0
 enc.stdin.close();assert enc.wait()==0
if __name__=='__main__':render()
