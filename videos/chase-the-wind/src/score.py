"""60 s • 120 bpm • D minor pentatonic. Reproducible orchestral score."""
from pathlib import Path
import numpy as np, json
from scipy import signal
from scipy.io.wavfile import write,read
rng=np.random.default_rng(8457)
sr=48000; N=sr*60;pi=np.pi
def ts(d):return np.arange(round(sr*d))/sr
mix=np.zeros((N,2),np.float32);fx=mix.copy();dr=mix.copy()
def peak(x):return abs(x).max()
def rms(x):return np.mean(x*x)**.5
def noise(x,l,h):
 a=signal.sosfilt(signal.butter(2,[l,h],btype='band',fs=sr,output='sos'),rng.standard_normal(len(x)))
 return a/rms(a)
def drop(track,y,t,bal=0):
 a=round(t*sr);n=min(N-a,len(y));st=max(0,-a)
 if n>st:track[a+st:a+n]+=y[st:n,None]*np.sqrt([1-bal,1+bal])
def env(x,d,attack,tail):return np.minimum(1,np.maximum(0,np.minimum(x/attack,(d-x)/tail)))**1.25
def freq(n):return 440*2**((n-69)/12)
def taiko(t,g,small=False):
 x=ts(1.8);f=96 if small else 49;theta=2*pi*(f*x+1.84*(1-np.exp(-31*x)))
 y=(np.sin(theta)+.38*np.sin(1.596*theta+.8)*np.exp(-3*x)+.34*np.sin(2.033*theta+.4)*np.exp(-5*x))*np.exp(-(7 if small else 4)*x)
 y+=noise(x,180,1600)*.42*np.exp(-35*x)+noise(x,1000,5200)*.25*np.exp(-95*x)
 drop(dr,g*y*(1-np.exp(-1800*x)),t,.26 if small else -.09)
def voice(t,n,d,g,kind,pan):
 x=ts(d);f=freq(n);a=2*pi*f*x
 if kind=='bow':
  # 5 players with independent intonation and bow
  y=np.zeros_like(x)
  for k in range(5):
   phi=a*(1+rng.uniform(-.004,.004))+.155*np.sin(2*pi*rng.uniform(4.4,5.7)*x+k)+k*1.24
   y+=np.sin(phi)+.41*np.sin(2*phi)+.23*np.sin(3*phi)+.18*np.sin(4*phi)+.09*np.sin(5*phi)
  y=(y*.32+.022*noise(x,800,4400))*env(x,d,min(.29,d*.28),min(.55,d*.4))
 elif kind=='reed':
  phi=a+.16*np.sin(2*pi*4.35*x)*np.minimum(x*2,1)-1.9*(1-np.exp(-x*34))
  y=(np.sin(phi)+.23*np.sin(2*phi)+.12*np.sin(3*phi)+noise(x,850,4000)*.05)*env(x,d,.12,.28)
 elif kind=='pluck':
  y=sum(np.cos(a*(k+.00082*k*k))*np.exp(-(2.4+.6*k)*x)*w for k,w in enumerate([0,1,.53,-.24,.18,-.15,.15,.075,.076]))
  y=(y+.23*noise(x,800,5800)*np.exp(-68*x))*env(x,d,.003,.14)
 elif kind=='bell':
  y=sum(np.sin(a*k)*w*np.exp(-x*j) for k,w,j in [(1,.53,.95),(2.71,.16,1.75),(4.06,.085,1.63),(1.003,.4,.96)])*env(x,d,.005,.33)
 else:
  y=sum(np.sin(k*a)*(.56**(k-1)) for k in range(1,8))*env(x,d,.14,.4)
 drop(mix,g*y,t,pan)
def wash(t,d,g,pan=0):
 x=ts(d);y=noise(x,125,2100)*np.sin(.5*pi*x/d)**4
 drop(fx,y*g,t-d,pan)
def impact(t):
 x=ts(3.5);drop(dr,.38*np.sin(2*pi*(37*x+2.3*(1-np.exp(-x*18))))*np.exp(-1.8*x)*env(x,3.5,.008,.6),t)
 drop(dr,noise(x,2400,12800)*.066*np.exp(-1.8*x)*env(x,3.5,.01,.5),t,.44)
chords={'D':[38,45,50,53,57,64],'B':[34,41,46,53,57,62],'F':[29,41,48,53,57,60],'C':[36,43,48,52,55,62],'G':[31,43,50,55,58,62],'A':[33,45,52,55,57,64]}
for at,seq in [(0,'DB'),(4.5,'DBFC'),(12.5,'GBD'),(20.5,'DBFCG'),(30.5,'BGDFBCA'),(48.5,'BFCBD')]:
 for j,ch in enumerate(seq):
  q=at+2*j;notes=chords[ch];force=.51 if q<4.5 or 12<=q<20 else 1
  for h,n in enumerate(notes):
   voice(q,n,2.38,.061*force if h<3 else .045*force,'bow',[-.04,.14,-.44,.58,-.72,.38][h])
  if 20<=q<27 or 34<=q<=44 or 48<=q<54:
   voice(q,notes[1],2.03,.064,'horn',-.19)
  if 4<q<12 or 20<=q<28 or 30<=q<44:
   for u,r in enumerate([2,4,3,5,2,3,4,3]):
    voice(q+u*.25,notes[r]+(12 if j%2==1 else 0),.61,.056*(1 if u%2==0 else .6),'pluck',(-1)**u*.43)
  if 4<q<12 or 20<=q<26 or 30<=q<44 or 48<=q<54:
   for off,g in [(0,.27),(.75,.11),(1,.14),(1.5,.18),(1.75,.077)]:taiko(q+off,g,off in [.75,1.75])
for t in [0,1.5,2.25,3,4.5,9,12,20.5,30.5,34.5,40,48.5,54.5]:impact(t)
for t in [1.5,2.25,3,4.5,9,12,17.5,20.5,27,30.5,34.5,40,44.5,48.5,54.5]:wash(t,1.36,.039,.27)
for i in range(13):taiko(41.5+i*.215,.085+i*.008,True)
for t,n,d in [(4.5,69,1.3),(6,72,.61),(6.5,74,2.45),(12.5,81,2.3),(15,79,1.4),(16.5,74,2.4),(20.5,74,1.43),(22,77,.8),(22.5,81,2.6),(25,79,1.4),(26.5,77,1.4),(34.5,74,1.6),(36,77,.68),(36.5,81,1.8),(38.5,84,1.53),(40,81,2.42),(42.5,76,1.95),(48.5,77,1.5),(50,81,.82),(50.5,79,1.86),(52.5,76,1.86),(54.5,74,3.1)]:
 voice(t,n,d,.061,'reed',.16);voice(t,n-12,d+.16,.069,'bow',-.38)
for t,n in [(0,62),(4.5,69),(12,74),(17.5,81),(20.5,74),(34.5,81),(45.9,86),(48.5,74),(54.5,74),(55,81),(56,86)]:voice(t,n,3.9,.078,'bell',.14)
for i in (0,1):
 x=ts(2.9);imp=rng.standard_normal(len(x))*np.exp(-2.48*x)*(x>.028)
 imp/=np.linalg.norm(imp)
 mix[:,i]+=.33*signal.oaconvolve(mix[:,1-i],imp)[:N]
 dr[:,i]+=.19*signal.oaconvolve(dr[:,1-i],imp)[:N]
edl=json.load(open('src/timeline.json'))
for (k,t,offset),(_,end,_) in zip(edl,edl[1:]):
 r,y=read(f'shots/{k}/guide.wav');assert r==sr
 a=offset*2000;w=y[a:a+round((end-t)*sr)]/32768.;x=ts(end-t)
 drop(fx,w*env(x,end-t,.038,.104)*(1.75 if k=='A' else 2.4),t)
air=ts(60)
for bal in [-.8,.8]:drop(fx,.006*noise(air,90,2200),0,bal)
# The crest yields to a single ripple before the final refrain.
swell=np.interp(air,[0,12,17.5,19.9,20.35,20.4,20.49999,20.5,27,29,30.5,44.43,44.52,48.5,54.5,57,60],[.95,1,.82,.66,.13,0,0,1,.95,.5,1,1,.05,.06,1,1,0])
mix*=swell[:,None];dr*=swell[:,None]
for track in [fx,dr,mix]:
 track*=np.clip((60-air)/1.32,0,1)[:,None]
 track[round(20.4*sr):round(20.5*sr)]=0
total=.86*np.tanh(1.43*(mix+dr+fx))
for name,w in [('strings',mix),('drums',dr),('ambience',fx),('pre',total)]:
 print(name,round(rms(w),4),round(peak(w),4),'drop',peak(w[int(20.4*sr):int(20.5*sr)]))
 write('audio/'+name+'.wav',sr,(np.clip(w,-1,1)*32767).astype('int16'))
