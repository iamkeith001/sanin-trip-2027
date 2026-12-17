"""Postcards, location stamps and message typography. All sizes are in master pixels."""
import cv2 as cv, numpy as np, json, glob,math
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi
cv.setNumThreads(2)
W,H,F=1920,1080,24
paper='#fff6e5';amber='#ffd384';vermilion='#c74825';navy='#102937';jade='#1f6365'
photos=json.load(open('src/photos.json'));cues=json.load(open('src/cues.json'))
def bgr(h):return tuple(bytes.fromhex(h[1:])[::-1])
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def out(x):return 1-(1-max(0,min(1,x)))**3
def surface(w,h,c=None):return Image.new('RGBA',(int(w),int(h)),c)
def sprite(im):return cv.cvtColor(np.array(im),cv.COLOR_RGBA2BGRA)
def place(frame,tile,x,y,g=1):
 if g<=0:return
 x=round(x);y=round(y);h,w=tile.shape[:2]
 if y>=H or x>=W or x+w<=0 or y+h<=0:return
 r=frame[max(0,y):y+h,max(0,x):x+w];t=tile[max(0,-y):max(0,-y)+r.shape[0],max(0,-x):max(0,-x)+r.shape[1]]
 if t.shape[2]==3:
  if g==1:r[:]=t
  else:cv.addWeighted(t,g,r,1-g,0,r)
 else:
  a=t[:,:,3]
  if g<1:a=cv.convertScaleAbs(a,alpha=g)
  cv.blendLinear(cv.cvtColor(t,cv.COLOR_BGRA2BGR),r,a.astype('f'),(255-a).astype('f'),dst=r)
def fontpath():
 return glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/*/PingFang.ttc')[0]
PF=fontpath();FP='/System/Library/Fonts/Supplemental/'
@lru_cache(None)
def font(n,f):
 return ImageFont.truetype(*{'serif':(FP+'Songti.ttc',n,2),'book':(FP+'Songti.ttc',n,7),'sans':(PF,n,6),'bold':(PF,n,10),'eng':(FP+'DIN Alternate Bold.ttf',n,0),'num':(FP+'Baskerville.ttc',n,0)}[f])
def txt(d,x,y,s,n,c=paper,f='sans',anchor='lm',gap=0):
 face=font(n,f)
 if not gap:d.text((x,y),s,font=face,fill=c,anchor=anchor);return
 if anchor=='mm':x-=(sum(face.getlength(k) for k in s)+(len(s)-1)*gap)/2
 for k in s:d.text((x,y),k,font=face,fill=c,anchor='lm');x+=face.getlength(k)+gap
@lru_cache(360)
def label(s,n,c=paper,f='sans',gap=0,shade=False):
 w=round(sum(font(n,f).getlength(k) for k in s)+len(s)*gap+32)
 m=surface(w,n*1.65+12);d=ImageDraw.Draw(m)
 txt(d,16,m.height*.5,s,n,c,f,gap=gap)
 if shade:
  sh=surface(*m.size,(4,19,27,0));sh.putalpha(m.getchannel('A').filter(ImageFilter.GaussianBlur(4)));m=Image.alpha_composite(sh,m)
 return sprite(m)
def put(im,x,y,s,n,c=paper,f='sans',gap=0,g=1,align='l',shadow=False):
 art=label(s,n,c,f,gap,shadow)
 place(im,art,x-{'l':16,'m':art.shape[1]/2,'r':art.shape[1]-16}[align],y-art.shape[0]/2,g)
@lru_cache(45)
def read(k):
 fn=next(Path('../../../assets/day-illustrations').glob('day-%02d-*.jpg'%int(k))) if k.isdigit() else Path('assets/'+k+'.jpg')
 m=cv.imread(str(fn));assert m is not None,k
 return m
def fit(im,w,h,z=1,fx=.5,fy=.5):
 H0,W0=im.shape[:2];r=min(W0/w,H0/h)/z;dx=round(r*w);dy=round(r*h)
 x=round((W0-dx)*fx);y=round((H0-dy)*fy)
 return cv.resize(im[y:y+dy,x:x+dx],(w,h),interpolation=cv.INTER_LINEAR if z>1 else cv.INTER_AREA)
@lru_cache(28)
def plate(k):
 return fit(read(k),W,H)
@lru_cache(16)
def bg(k):
 if k=='paper':
  arr=np.full((H,W,3),bgr('#f5efdf'),np.uint8)
  noise=np.random.default_rng(10).integers(-4,5,(H,W,1),dtype=np.int16)
  return (arr.astype(np.int16)+noise).astype('uint8')
 if k=='night':
  y,x=np.ogrid[:H,:W];v=np.clip(1-((x-1400)/1550)**2-((y-330)/1100)**2,0,1)
  return (np.array([37,25,10])+v[:,:,None]*np.array([35,40,15])).astype('uint8')
 a=fit(read(k),120,68);a=cv.GaussianBlur(a,(25,25),8);a=cv.resize(a,(W,H))
 return cv.addWeighted(a,.38,bg('night'),.62,0)
def shade(im):
 cv.multiply(im[-255:],grad,dst=im[-255:],dtype=cv.CV_8U)
grad=np.repeat(np.tile(1-.61*np.linspace(0,1,255,dtype=np.float32)[:,None]**1.34,(1,W))[:,:,None],3,axis=2)
places=[('境港','SAKAIMINATO','鳥取縣','妖怪','01'),('城崎溫泉','KINOSAKI ONSEN','兵庫縣','外湯','02'),('天橋立','AMANOHASHIDATE','京都府','飛龍','03'),('鳥取砂丘','TOTTORI SAND DUNES','鳥取縣','風紋','04'),('吉備津神社','KIBITSU SHRINE','岡山縣','長廊','05'),('倉敷','KURASHIKI','岡山縣','白壁','06')]
@lru_cache(None)
def stamp(i,alt=''):
 name,en,pref,kw,num=places[i]
 m=surface(800,141);d=ImageDraw.Draw(m)
 d.rounded_rectangle((0,0,111,124),radius=6,fill=vermilion)
 txt(d,55,36,pref,26,paper,'bold','mm')
 txt(d,54,83,num,58,paper,'num','mm')
 txt(d,139,44,alt or name,66,paper,'serif',gap=4)
 txt(d,144,103,en if not alt else alteng[alt],24,amber,'eng',gap=3)
 return sprite(m)
alteng={'智恩寺':'CHION-JI','大原美術館':'OHARA MUSEUM OF ART','水木茂大道':'MIZUKI SHIGERU ROAD'}
@lru_cache(None)
def topwash():
 y,x=np.ogrid[:310,:910];return np.repeat(np.clip(1-.83*(1-(y/310)**2)**2*(1-(x/910)**2)**2,.15,1).astype('f')[:,:,None],3,axis=2)
def location(im,i,g=1,alt=''):
 cv.multiply(im[:310,:910],1-(1-topwash())*g,dst=im[:310,:910],dtype=cv.CV_8U)
 place(im,stamp(i,alt),86-37*(1-g),69,g)
@lru_cache(None)
def badge(s):
 n=23;w=round(font(n,'sans').getlength(s))+40;m=surface(w+3,48);d=ImageDraw.Draw(m)
 d.rounded_rectangle((1,1,w,47),radius=8,fill=(7,21,29,182))
 txt(d,w/2,24,s,n,'#fff5df','sans','mm')
 return sprite(m)
def credit(im,k):
 s='實景  /  '+photos[k][0]+'   ·   '+photos[k][1] if k in photos else ('行程插畫' if k.isdigit() else 'AI 景色示意')
 a=badge(s);place(im,a,W-64-a.shape[1], fifty)
fifty=53
@lru_cache(None)
def message(s):
 face=font(54,'bold');w=round(face.getlength(s))+140
 m=surface(w+90,242);d=ImageDraw.Draw(m)
 d.rounded_rectangle((19,19,w+9,213),radius=30,fill=(251,248,238,251))
 d.polygon([(46,190),(18,229),(104,206)],fill='#fbf8ee')
 d.ellipse((58,45,110,97),fill=jade);txt(d,84,69,'友',27,'#ffffff','bold','mm')
 txt(d,130,70,'同事',30,jade,'bold');txt(d,220,70,'剛剛',25,'#647473')
 txt(d,60,150,s,54,navy,'bold')
 sh=surface(*m.size,(2,14,22,0));sh.putalpha(m.getchannel('A').filter(ImageFilter.GaussianBlur(10)));return sprite(Image.alpha_composite(sh,m))
def bubble(im,s,t,d):
 g=out(t/.31)*ease((d-t)/.2);place(im,message(s),80-(1-g)*42,728+(1-g)*38,g)
@lru_cache(None)
def words(s):
 n=min(56,int(1610/max(1,len(s))));w=round(font(n,'bold').getlength(s))+72
 m=surface(w,96);d=ImageDraw.Draw(m);d.rounded_rectangle((0,0,w-1,95),radius=12,fill=(5,18,26,207))
 txt(d,w/2,46,s,n,'#fffdf6','bold','mm')
 return sprite(m)
def subtitle(im,s,g=1):
 a=words(s.rstrip('。，'));place(im,a,(W-a.shape[1])/2,918,g)
def point(im,x,y,r,color):
 cv.circle(im,(round(x),round(y)),round(r),bgr(color),-1,cv.LINE_AA)
def line(im,p,q,c,w):
 cv.line(im,tuple(np.rint(p).astype(int)),tuple(np.rint(q).astype(int)),bgr(c),w,cv.LINE_AA)
