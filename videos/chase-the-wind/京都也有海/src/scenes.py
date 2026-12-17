from design import *
from pathlib import Path
# Regional overview. Geographic locations are projected, lines show order only.
def xy(lon,lat):return (round(1015+(lon-134.38)*575),round(537-(lat-35.2)*550))
@lru_cache(None)
def coast():
 a=bg('night').copy()
 for path in np.load('assets/land.npz').values():
  p=np.array([xy(*v) for v in path],np.int32)
  cv.fillPoly(a,[p],bgr('#dddbc5'),cv.LINE_AA);cv.polylines(a,[p],True,bgr('#fff5cf'),2,cv.LINE_AA)
 put(a,476,221,'日  本  海',53,'#abcad1','serif',9)
 cv.rectangle(a,(51,42),(626,111),bgr(navy),-1);put(a,82,78,'2027    /    01.11  —  01.18',34,amber,'eng',4)
 put(a,82,149,'六人同行，八天七夜',52,paper,'serif')
 put(a,1750,68,'N',25,paper,'eng');line(a,(1758,137),(1758,96),paper,2)
 place(a,badge('Natural Earth    /    行程順序示意'),1480,1001)
 return a
stops=[('米子機場',133.244,35.493,-43,52,'r'),('境港',133.222,35.546,-49,-54,'r'),('城崎溫泉',134.813,35.625,-8,-90,'m'),('天橋立',135.185,35.566,63,-77,'l'),('鳥取',134.23,35.494,-29,86,'m'),('岡山',133.92,34.666,112,-40,'l'),('倉敷',133.765,34.595,-72,-26,'r'),('岡山機場',133.855,34.757,-103,-85,'r')]
def route(t):
 im=coast().copy()
 pts=[xy(x,y) for n,x,y,dx,dy,b in stops]
 for i,pt in enumerate(pts):
  a=[0,.42,1.14,2,2.95,3.75,4.38,5.07][i];g=ease((t-a)/.52)
  if not g:continue
  if i:
   p=pts[i-1];q=tuple(np.array(p)+(np.array(pt)-p)*g)
   line(im,p,q,'#fff8dc',11);line(im,p,q,vermilion,6)
  point(im,*pt,g*17,paper);point(im,*pt,g*11,vermilion)
 for i,(n,x,y,dx,dy,b) in enumerate(stops):
  a=[0,.42,1.14,2,2.95,3.75,4.38,5.07][i];g=out((t-a-.2)/.4)
  if not g:continue
  q,r=xy(x,y);x1=q+dx;y1=r+dy;w=len(n)*37+34
  tile=surface(w,62);d=ImageDraw.Draw(tile);d.rounded_rectangle((0,0,w-1,61),9,fill=vermilion if i in (0,7) else navy)
  txt(d,w/2,31,n,35,paper,'bold','mm')
  place(im,sprite(tile),x1-(w if b=='r' else w/2 if b=='m' else 0),y1-31,g)
 return im
@lru_cache(40)
def printed(k,w,h,angle=0):
 m=np.empty((h+32,w+32,3),np.uint8);m[:]=bgr(paper)
 m[16:-16,16:-16]=fit(read(k),w,h)
 return m
def feature(k,t,d,title,en,one,two,third='',tilt=False):
 f=t/d;im=bg(k).copy();card=printed(k,1020,690)
 x=94+round(15*f);y=146+round(22*(1-out(t/.65)))
 cv.rectangle(im,(x+12,y+17),(x+1068,y+732),bgr('#102330'),-1)
 place(im,card,x,y)
 u=out((t-.05)/.51);v=out((t-.42)/.55)
 put(im,1218,263,en,28,amber,'eng',4,u)
 line(im,(1218,307),(1218+100*u,307),amber,4)
 put(im,1214,392+30*(1-u),title,min(84,624//len(title)),paper,'serif',3,u)
 for j,s in enumerate([one,two,third]):
  if s:
   v=out((t-.45-j*min(.86,d/5))/.5)
   put(im,1220,526+79*j+25*(1-v),s,48 if len(s)<12 else 41,paper if j==0 else amber,'sans',1,v)
 credit(im,k)
 return im
def fan(t):
 im=bg('paper').copy();cx,cy=1284,802
 # Project a pleated fan, hinging all slats around the brass pin.
 span=.085+1.05*ease((t-.36)/1.88)
 def polar(i,r):
  a=span*(i/10-1)+.045*sin(t*1.2)
  return (round(cx+sin(a)*r),round(cy-cos(a)*r))
 for i in range(21):line(im,(cx,cy),polar(i,448),'#987046',5)
 for i in range(20):
  for bottom,top,pair in [(236,645,('#eecfa4','#fff6da')),(244,256,('#9b301e','#c24829')),(584,635,('#ad3521','#cd492b'))]:
   cv.fillConvexPoly(im,np.int32([polar(i,bottom),polar(i,top),polar(i+1,top),polar(i+1,bottom)]),bgr(pair[i%2]),cv.LINE_AA)
  line(im,polar(i,236),polar(i,645),'#c68c5b',2)
  if i%2==0:point(im,*polar(i+0.5,608),7,paper)
 for i in (0,20):line(im,(cx,cy),polar(i,648),'#71422c',14)
 point(im,cx,cy,15,'#ba793c');point(im,cx,cy,8,paper)
 g=out((t-2)/.46)
 for j,x in enumerate('大吉'):put(im,cx,317+120*j,x,97,vermilion,'serif',g=g,align='m')
 put(im,137,292,'CHION-JI   /   MIYAZU',31,jade,'eng',4)
 put(im,128,416,'智恩寺',102,navy,'serif',4)
 put(im,137,558,'松枝上的小扇子',54,navy,'bold')
 put(im,137,643,'打開就能看籤運',54,vermilion,'bold',g=out((t-1.3)/.5))
 put(im,140,807,'扇形御神籤　／　造型示意',30,jade)
 return im
def flip(t):
 im=bg('ami5').copy()
 u=ease((t-3.2)/1.59)
 ar=printed('ami5',1110,742)
 if u<=0 or u>=1:
  place(im,cv.rotate(ar,cv.ROTATE_180) if u>=1 else ar,389,123)
 else:
  scale=1-.285*sin(u*pi)
  M=cv.getRotationMatrix2D((571,387),-180*u,scale);M[:,2]+=(389,123)
  cv.warpAffine(ar,M,(W,H),dst=im,borderMode=cv.BORDER_TRANSPARENT,flags=cv.INTER_LINEAR)
 credit(im,'ami5');return im
def lilies(t):
 im=bg('night').copy()
 for i,(cx,cy,sc) in enumerate([(1380,512,1.),(1720,756,.46),(1025,782,.52),(1640,181,.38)]):
  y=cy+9*sin(t*.9+i);p=(cx,round(y))
  for k in range(3):
   w=((t*.23+i*.19+k/3)%1)
   cv.ellipse(im,p,(int(sc*(180+w*472)),int(sc*(49+w*184))),0,0,360,bgr('#365968'),2,cv.LINE_AA)
  for j in range(3):
   px=round(cx+sc*(j-1)*189);py=round(y+sc*(85 if j==1 else 32))
   cv.ellipse(im,(px,py),(int(172*sc),int(61*sc)),j*8-8,22,360,bgr(['#467568','#4c8471','#326060'][j]),-1,cv.LINE_AA)
  for row in range(3):
   for k in range(7):
    a=(k-3)*(.19+.21*ease(t/3))*(1-.21*row)
    r=(172-row*33)*sc
    cen=(int(cx+.55*r*sin(a)),int(y-.54*r*cos(a)+row*9*sc))
    cv.ellipse(im,cen,(int(.2*r),int(.58*r)),a*180/pi,0,360,bgr(['#c08396','#fac8c6','#fff2d8'][row]),-1,cv.LINE_AA)
  cv.ellipse(im,p,(round(35*sc),round(13*sc)),0,0,360,bgr(amber),-1,cv.LINE_AA)
 put(im,136,221,'OHARA MUSEUM OF ART',32,amber,'eng',4)
 put(im,128,369,'莫內的《睡蓮》',94,paper,'serif')
 put(im,138,507,'畫家  兒島虎次郎',48,paper,'sans',3,out((t-1.65)/.67))
 put(im,138,592,'親自向莫內購得',48,amber,'sans',3,out((t-4.42)/.62))
 put(im,140,805,'館藏故事　／　花卉為原創插畫',32,'#b7d6d4')
 return im
def gallery(t,last=False):
 im=bg('night').copy();put(im,105,107,'六張照片，你挑哪一站？' if last else '八天七夜，六張照片',63,paper,'serif',4)
 put(im,1795,109,'2027    /    01.11 — 01.18',31,amber,'eng',4,align='r')
 for i,k in enumerate(['1','kin1','ami5','5','kb2','ku3']):
  u=out((t-i*(.39 if not last else .90))/.36)
  if u<=0:continue
  x=111+(i%3)*573;y=187+(i//3)*344+round(30*(1-u))
  a=printed(k,513,232);place(im,a,x,y,u)
  n=places[i];put(im,x+3,y+297,n[4]+'    '+n[0],35,paper,'bold',g=u)
  put(im,x+535,y+296,n[3],34,amber,'serif',3,u,'r')
 if not last:put(im,960,997,'行程插畫及實景選輯　 ·　 攝影署名見隨附來源表',23,'#b9ccd2','sans',align='m')
 return im
