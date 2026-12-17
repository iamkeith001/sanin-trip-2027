"""Previsualization only. Static start frames cut to final music."""
from cut import *
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-i','audio/master.wav','-c:v','libx264','-preset','veryfast','-threads','5','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','faststart','review/追風_靜態分鏡試映.mp4'],stdin=sp.PIPE)
for (k,a,_),(_,b,_) in zip(edl,edl[1:]):
 im=cv.resize(cv.imread(f'shots/{k}/first.png'),(W,H),interpolation=cv.INTER_LANCZOS4);cache={}
 for frame in range(round(a*24),round(b*24)):
  t=frame/24
  u=next((j for j,(s,e,*_) in enumerate(titles) if s+.68<t<e-.55),-2 if all(t<s or t>e for s,e,*_ in titles) else -1)
  if u==-1 or 20.25<=t<=20.8 or 29.5<=t<=31.5 or t>59.5:u=100+frame
  if u not in cache:
   pic=paint(im,t);cv.putText(pic,'STORYBOARD    /    '+k,(1470,83),cv.FONT_HERSHEY_DUPLEX,.82,(21,22,19),4,cv.LINE_AA);cv.putText(pic,'STORYBOARD    /    '+k,(1470,83),cv.FONT_HERSHEY_DUPLEX,.82,(218,232,242),1,cv.LINE_AA)
   cache[u]=cv.resize(pic,(1280,720),interpolation=cv.INTER_AREA)
  p.stdin.write(cache[u].data)
p.stdin.close();assert p.wait()==0
