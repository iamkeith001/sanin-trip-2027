"""Frame-accurate assembly. Inputs must be moving shots rendered at 24fps."""
import csv,json,subprocess as sp,sys
from pathlib import Path
import numpy as np,cv2 as cv
from PIL import Image, ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
cv.setNumThreads(3)
W,H,F=1920,1080,24
edl=json.load(open('src/timeline.json'))
titles=[(4.78,8.81,'境港','SAKAIMINATO'),(12.35,16.74,'城崎溫泉','KINOSAKI  ONSEN'),(21.16,25.81,'天橋立','AMANOHASHIDATE'),(34.69,38.88,'鳥取砂丘','TOTTORI  SAND  DUNES'),(40.21,43.9,'吉備津神社','OKAYAMA   /   KIBITSU'),(49.14,53.8,'倉敷','KURASHIKI'),(54.55,60,'追風，向日本海','2027.01.11    —    01.18')]
@lru_cache(None)
def font(n,en=False):
 if en:return ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc',n)
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',n,index=2)
def drawline(d,xy,text,n,gap,color,latin=False):
 x,y=xy;f=font(n,latin)
 for c in text:
  d.text((x,y),c,font=f,fill=color,anchor='lm');x+=f.getlength(c)+gap
 return x
@lru_cache(None)
def title(cn,en,last):
 m=Image.new('RGBA',(1150,430) if last else (870,242));d=ImageDraw.Draw(m)
 if last:
  drawline(d,(40,62),'CHASING THE WIND',34,9,'#fdd9a2',True)
  drawline(d,(34,190),cn,122,10,'#fff8e7')
  drawline(d,(43,326),en,44,5,'#fff4df',True)
  drawline(d,(45,389),'六人同行     八天七夜',32,3,'#fff4df')
 else:
  d.line((35,155,91,155),fill='#ffc481',width=4)
  drawline(d,(29,82),cn,81,10,'#fffaf1')
  drawline(d,(110,155),en,30,4,'#fff3d6',True)
 sh=Image.new('RGBA',m.size,(8,19,29,0));sh.putalpha(m.getchannel('A').filter(ImageFilter.GaussianBlur(5.3)))
 a=np.asarray(Image.alpha_composite(sh,m))
 return a[:,:,:3][:,:,::-1].astype('float32'),a[:,:,3:4].astype('float32')/255.
def smooth(x):x=min(1,max(x,0));return x*x*(3-2*x)
Y,X=np.ogrid[:H,:W]
vignette=(1-.145*((X/W-.5)**2+(Y/H-.5)**2)).astype('float32')
bottom=np.exp(-((X/705)**2+((Y-958)/303)**2)).astype('float32')
left=np.exp(-((X/1120)**2+((Y-380)/535)**2)).astype('float32')
def paint(im,t,poster=False):
 im=im.astype('float32');im*=vignette[:,:,None]
 if 29.5<=t<=31.5:
  j=round((t-29.5)*24)+1
  part=cv.imread('gust/%04d.png'%j,cv.IMREAD_UNCHANGED)
  g=.47*np.sin(np.pi*(j-1)/48)**2;opacity=g*part[:,:,3:4]/255
  im+=(part[:,:,:3].astype('float32')-im)*opacity
  im+=(255-im)*.38*np.exp(-((t-30.47)/.104)**2)
 if 20.25<t<20.8:im+=(255-im)*.34*np.exp(-((t-20.46)/.105)**2)
 for j,(a,b,cn,en) in enumerate(titles):
  if not a<=t<b:continue
  last=j==len(titles)-1;g=smooth((t-a)/.65)*smooth((b-t)/.48)
  if poster:g=1
  tx,alpha=title(cn,en,last)
  y=(85 if poster else 205) if last else 785
  x=94-int(33*(1-smooth((t-a)/.72))**2)
  h,w=tx.shape[:2]
  im*=(1-(left if last else bottom)*g*(.68 if last else .59))[:,:,None]
  r=im[y:y+h,x:x+w];r+=(tx-r)*(alpha*g)
 if t>59.55:im*=smooth((60-t)/.45)
 return np.clip(im,0,255).astype('uint8')
def clip(k):
 # 2026-12-17：有 src/smooth_motion.py 調勻節奏、防抖過的版本就優先用（格數與原片相同）
 s=Path('shots')/k/'clip_smooth.mp4'
 return s if s.exists() else Path('shots')/k/'clip.mp4'
def render():
 table=[]
 for i,((k,a,start),(_,b,_)) in enumerate(zip(edl,edl[1:])):
  fn=clip(k);n=round((b-a)*24);cap=cv.VideoCapture(str(fn))
  assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS)-24)<.001 and cap.get(cv.CAP_PROP_FRAME_COUNT)>=start+n,(k,n,start,cap.get(cv.CAP_PROP_FRAME_COUNT))
  cap.release();table.append([f'{k}{i+1:02d}',a,b,str(fn),start])
 with open('剪接.csv','w') as h:
  c=csv.writer(h);c.writerow(['鏡號','開始秒','結束秒','片段','起格']);c.writerows(table)
 enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-i','audio/master.wav','-c:v','libx264','-preset','veryfast','-threads','7','-crf','15','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','288k','-movflags','+faststart','-metadata','title=追風，向日本海','-metadata','comment=AI 生成旅遊意象｜2027 年 1 月山陰、海之京都、山陽出發前預告。','film/追風，向日本海.mp4'],stdin=sp.PIPE)
 for label,a,b,fn,start in table:
  print(label,a,b,flush=True);n=round((b-a)*24)
  cmd=['ffmpeg','-v','error','-i',fn,'-an','-vf',f'trim=start_frame={start}:end_frame={start+n},setpts=PTS-STARTPTS,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080','-pix_fmt','bgr24','-f','rawvideo','-']
  dec=sp.Popen(cmd,stdout=sp.PIPE)
  for j in range(n):
   t=a+j/24
   im=np.frombuffer(dec.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
   enc.stdin.write(paint(im,t).data)
   if t==35.5:cv.imwrite('film/封面.jpg',paint(im,56,True),[cv.IMWRITE_JPEG_QUALITY,97])
  dec.stdout.close();assert dec.wait()==0
 enc.stdin.close();assert enc.wait()==0
if __name__=='__main__':render()
