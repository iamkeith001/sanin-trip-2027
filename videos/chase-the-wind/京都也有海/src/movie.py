from scenes import *
import csv,subprocess as sp,sys,os
T=Path(os.environ['T'])
edl=[(0,'ami5'),(7,'E',0),(12,'map'),(19,'A',0),(22,'six'),(25,'1'),(28,'B',0),(33,'mi2'),(37,'mus0'),(40.5,'1'),(44,'kin1'),(48,'C',6),(54,'kin0'),(58,'3'),(63,'D',7),(67,'flip'),(73,'4'),(78,'ami5'),(84,'fan1'),(91,'tem1'),(94,'fan'),(100,'clay0'),(104,'G',1),(109,'H',1),(115.5,'clay0'),(120,'2'),(122,'A',72),(125,'I',3),(129.5,'kb2'),(133,'kb4'),(136,'J',4),(140,'ku3'),(144,'K',6),(149,'oh1'),(153,'lily'),(162,'six'),(168,'8'),(172,'L',1),(177,'end'),(180,'done')]
# Actual full-motion sequences have a start frame. Inserts are graphics or credited photographs.
def moviepath(k):
 p=Path('../shots')/k/'clip_smooth.mp4';return str(p if p.exists() else p.parent/'clip.mp4')
def segment(row):
 start,k,*f=row;idx=edl.index(row);end=edl[idx+1][0]
 return [f'{k}{idx+1:02d}',start,end,moviepath(k) if f else '',f[0] if f else 0]
def dl():
 with open('剪接.csv','w') as f:
  w=csv.writer(f);w.writerow(['鏡號','開始秒','結束秒','片段','起格']);w.writerows([segment(r) for r in edl[:-1]])
def title(im,x):
 cv.addWeighted(im,.6,bg('night'),.4,0,dst=im)
 a=out(x/.65)
 put(im,960,342,'J A P A N     /     2 0 2 7',33,amber,'eng',4,a,'m',True)
 put(im,977,505+45*(1-a),'京都也有海？',152,paper,'serif',7,a,'m',True)
 put(im,960,687,'山陰   ×   海之京都   ×   山陽',48,paper,'sans',4,ease((x-.34)/.61),'m',True)
def cardtext(im,txt1,txt2,t):
 u=out(t/.54)
 w=max(344,min(1050,int(len(txt1)*58+98)))
 tile=surface(w,149);d=ImageDraw.Draw(tile);d.rounded_rectangle((1,1,w-1,148),radius=10,fill=(9,33,43,224))
 d.rectangle((0,0,8,149),fill='#f5b768')
 txt(d,45,50,txt1,51,paper,'serif',gap=1);txt(d,46,111,txt2,28,amber,'bold',gap=1)
 place(im,sprite(tile),96,671+35*(1-u),u)
def finale(t):
 im=bg('night').copy()
 put(im,960,162,'2027   /   JAN 11 — 18',36,amber,'eng',4,1,'m')
 put(im,960,304,'日本，八天七夜',94,paper,'serif',5,1,'m')
 put(im,960,447,'六個人   ·   六張照片   ·   一趟冬日旅行',42,paper,'sans',3,1,'m')
 line(im,(795,527),(1125,527),amber,2)
 m=message('查我還剩幾天假。');place(im,m,(W-m.shape[1])/2,587+26*(1-out(t/.3)),out(t/.27))
 put(im,960,979,'出發前預告   /   AI 配音與景色、行程插畫及實景照片    ·    攝影署名詳見來源表',24,'#c9d6d4','sans',0,1,'m')
 return im
def paint(row,t,im=None):
 a,k,*f=row;d=edl[edl.index(row)+1][0]-a;x=t-a;u=x/d
 if k=='map':im=route(x)
 elif k=='six':im=gallery(x,a==162)
 elif k=='fan':im=fan(x)
 elif k=='lily':im=lilies(x)
 elif k=='flip':im=flip(x)
 elif k=='end':im=finale(x)
 elif a==33:im=feature(k,x,d,'水木茂大道','SAKAIMINATO','境港車站出發','約 800 公尺','水木茂紀念館')
 elif a==37:im=feature(k,x,d,'水木茂紀念館','S A K A I M I N A T O','漫畫家的世界','從街頭走進館裡')
 elif a==54:im=feature(k,x,d,'小鎮是旅館','KINOSAKI ONSEN','車站　＝　玄關','街道　＝　走廊','外湯　＝　浴室')
 elif a==91:im=feature(k,x,d,'智恩寺','MIYAZU','找找松樹上','掛著的小扇子')
 elif a==129.5:im=feature(k,x,d,'順著坡度','KIBITSU SHRINE','屋簷跟著地形','一路高低起伏')
 elif a==149:im=feature(k,x,d,'大原美術館','KURASHIKI','白壁街區裡的','西洋藝術收藏')
 elif a==84:
  im=bg(k).copy()
  for i in (0,1):
   ar=printed(k,820,516)
   place(im,ar if not i else cv.rotate(ar,cv.ROTATE_180),84+902*i,237)
   put(im,510+902*i,837,'從南側看天橋立' if not i else '倒過來看，飛龍升天',40,amber if i else paper,'bold',2,1,'m')
  put(im,89,133,'飛龍觀',77,paper,'serif',6)
  credit(im,k)
 else:
  if im is None:
   if k in photos:
    m=read(k);h0,w0=m.shape[:2];z=max(W/w0,H/h0)*(1.015+u*.068)
    im=cv.warpAffine(m,np.float32([[z,0,(W-z*w0)*.48],[0,z,(H-z*h0)*.53]]),(W,H),flags=cv.INTER_CUBIC)
   else:im=plate(k).copy()
  if a==7:title(im,x)
  credit(im,k)
  if a==19:put(im,101,147,'米子進   /   岡山出',59,paper,'serif',4,1,'l',True)
  if a==25 or a==40.5:location(im,0,1,'水木茂大道')
  if a==28:location(im,0,out(x/.36))
  if a in [44,48,58,63]:location(im,1)
  if a in [73,78]:location(im,2)
  if a in [104,109,115.5]:
   location(im,3)
   tag=badge('視天候、寄物及交通安排');place(im,tag,85,216)
  if a in [125,133]:location(im,4)
  if a in [136,140,144]:location(im,5)
  if a==0:put(im,93,116,'一張來自京都的照片',55,paper,'serif',3,out(x/.4),'l',True)
  if a==40.5:cardtext(im,'妖怪銅像','沿著街道找找看',x)
  if a==58:cardtext(im,'浴衣與木屐','沿著河去泡湯',x)
  if a==63:cardtext(im,'外湯','小鎮裡的公共浴場',x)
  if a==78:cardtext(im,'約 3.6 公里','海上的松林沙洲',x)
  if a==109:cardtext(im,"日本海就在眼前","冬季出遊，行程依當天條件調整",x)
  if a==115.5:cardtext(im,'風紋','風在乾沙上留下的波紋',x)
  if a==120:cardtext(im,'穿越山區','鳥取  →  岡山',x)
  if a==133:cardtext(im,'360 公尺','吉備津神社長迴廊',x)
  if a==144:cardtext(im,'白壁倉庫','江戶時代的水運記憶',x)
  if a==168:cardtext(im,'1 月 18 日','從岡山返台',x)
  if a==172 and t>=175:
   put(im,112,754,'對方正在輸入'+'.'*(1+int(x*4)%3),45,paper,'sans',1,1,'l',True)
 if 100<=t<104:place(im,badge('鳥取縣　／　視天候與交通安排'),88,78)
 if a!=177:
  idx=max(i for i,v in enumerate(cues) if v[0]<=t);st,w,text=cues[idx];end=cues[idx+1][0]
  if w=='同事':bubble(im,text,t-st,end-st)
  elif t<(104 if st==103 else end):
   g=1 if st==103 else min(out((t-st+.04)/.14),ease((end-t)/.14))
   subtitle(im,text,g)
 if k not in ['end','map'] and not f:
  cv.line(im,(0,H-5),(round((W-1)*u),H-5),bgr(amber),8,cv.LINE_AA)
 if t>179.7:im=cv.convertScaleAbs(im,alpha=ease((180-t)/.3))
 return im
def readat(t):
 r=next(row for row,n in zip(edl,edl[1:]) if row[0]<=t<n[0]);im=None
 if len(r)==3:
  v=cv.VideoCapture(moviepath(r[1]));v.set(1,round((t-r[0])*24)+r[2]);ok,im=v.read();v.release()
  assert ok;im=fit(im,W,H)
 return paint(r,t,im)
def review():
 imgs=[cv.resize(readat(t),(384,216),interpolation=cv.INTER_AREA) for t in [2,9,17.85,24.5,26,35,41.5,46,56,61,72.45,82,89,97.8,105,117,127,131,143,151,158,167,169.2,178.22]]
 cv.imwrite(str(T/'previs.jpg'),np.vstack([np.hstack(imgs[i:i+4]) for i in range(0,len(imgs),4)]))
def render(i):
 rows=[r for r in edl[:-1] if (0 if r[0]<67 else 1 if r[0]<120 else 2)==i]
 enc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','5','-crf','16','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(T/f'p{i}.mp4')],stdin=sp.PIPE)
 for row in rows:
  label,a,b,fn,start=segment(row);n=round((b-a)*24);print(label,a,b,flush=True)
  if fn:
   dec=sp.Popen(['ffmpeg','-v','error','-i',fn,'-an','-vf',f'trim=start_frame={start}:end_frame={start+n},setpts=PTS-STARTPTS,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=sp.PIPE)
  for j in range(n):
   im=np.frombuffer(dec.stdout.read(W*H*3),np.uint8).reshape(H,W,3).copy() if fn else None
   enc.stdin.write(paint(row,a+j/24,im).data)
  if fn:dec.stdout.close();assert dec.wait()==0
 enc.stdin.close();assert enc.wait()==0
if __name__=='__main__':
 if sys.argv[1]=='preview':dl();review()
 else:render(int(sys.argv[1]))
