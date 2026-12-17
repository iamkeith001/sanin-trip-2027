from cut import *
from scipy.io.wavfile import read
def shotboard(pre=False):
 sheet=[]
 video='film/追風，向日本海.mp4'
 if not pre:cap=cv.VideoCapture(video)
 picks=[.9,1.9,2.58,3.8,6.1,10.3,14.45,18.85,22.75,28.6,30.48,31.6,36.65,42.15,45.25,51.48,55.98,58.94]
 for t in picks:
  if pre:
   k,a,n=[q for q in edl if q[1]<=t][-1];im=paint(cv.resize(cv.imread(f'shots/{k}/first.png'),(W,H)),t)
  else:
   cap.set(cv.CAP_PROP_POS_FRAMES,round(t*24));ok,im=cap.read();assert ok
  sheet.append(cv.resize(im,(400,225),interpolation=cv.INTER_AREA))
 cv.imwrite('review/'+('layout' if pre else 'film')+'.jpg',np.vstack([np.hstack(sheet[i:i+3]) for i in range(0,len(sheet),3)]),[cv.IMWRITE_JPEG_QUALITY,96])
def curves():
 im=np.full((310,1200,3),18,np.uint8)
 for j,k in enumerate(['strings','drums','ambience','master']):
  r,y=read('audio/'+k+'.wav');y=y.astype('float32')/32768
  curve=(y.reshape((1200,-1))**2).mean(1)**.5
  for x,v in enumerate(curve):cv.line(im,(x,j*76+72),(x,j*76+72-int(66*v/max(curve))),(207,177,90) if j<3 else (92,192,242))
  cv.putText(im,k,(8,j*76+16),cv.FONT_HERSHEY_SIMPLEX,.49,(255,255,255),1,cv.LINE_AA)
 cv.imwrite('review/audio.jpg',im)
if __name__=='__main__':
 curves();shotboard('--layout' in sys.argv)
