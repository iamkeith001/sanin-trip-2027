"""54.5s stereo cue, 48 kHz. Existing score stems, spot effects, original chimes and sound design."""
import numpy as np, json, subprocess as sp
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write,read
from pathlib import Path
sr=48000
def ix(t):return round(sr*t)
def T(t):return np.arange(ix(t))/sr
def ramp(x,d,a,b):return np.clip(np.minimum(x/a,(d-x)/b),0,1)
rng=np.random.default_rng(909)
def wind(x,lo,hi):
 y=sosfilt(butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.standard_normal(len(x)))
 return y/y.std()
def clip(f):
 r,v=read(str(f));assert r==sr and v.dtype==np.int16
 return v.astype('float32')/32768
music=np.zeros((ix(54.5),2),np.float32);fx=music.copy()
def add(t,y,p=0):
 k=ix(t);n=min(len(y),len(fx)-k);fx[k:k+n]+=y[:n,None]*np.sqrt([1-p,1+p])
stem=clip('../audio/strings.wav')+.86*clip('../audio/drums.wav')
for t,a,d,g in [(6.76,4.26,8.42,.91),(14.82,15.32,5.18,.82),(20,20.5,6.5,.96),(26.3,30.3,14.28,.95),(42.76,48.26,11.74,.89)]:
 x=T(d);v=ramp(x,d,.18 if t!=20 else .0002,.18 if t!=36.5 else .04)
 music[ix(t):ix(t)+len(x)]+=stem[ix(a):ix(a)+len(x)]*(v*g)[:,None]
def tone(t,hz,d,g,p=0):
 x=T(d);z=x*2*np.pi*hz
 add(t,g*(np.sin(z)+.32*np.sin(z*2.008)+.09*np.sin(z*4.171))*ramp(x,d,.008,.15)*np.exp(-x*2.1),p)
def boom(t,g):
 x=T(2.7);add(t,g*np.sin(2*np.pi*(45*x+1.9*(1-np.exp(-29*x))))*np.exp(-2.4*x)*ramp(x,2.7,.006,.21))
def rush(t,d,g):
 x=T(d);u=x/d
 for p in [-.77,.77]:
  add(t-d*.75,wind(x,120,1850)*g*np.exp(-((u-.687-p*.07)/.173)**2)*ramp(x,d,.09,.12),p)
def field(k,t,a,d,g):
 w=clip('../shots/'+k+'/guide.wav')[ix(a):ix(a+d)];x=np.arange(len(w))/sr
 add(t,w*g*ramp(x,len(x)/sr,.076,.15))
edl=json.load(open('src/timeline.json'))
for (k,t,f),(_,end,_) in zip(edl[2:],edl[3:]):field(k,t,f/24,end-t,dict(A=1.8,J=3.6,H=2.1,I=2.7).get(k,2.5))
field('B',7-37/24,0,5,2.9)
field('B',4.45,1.22,2.48,2.6)
# baggage carousel motor and belt joints
x=T(4.72)
add(0,(.033*wind(x,65,240)+.009*wind(x,425,1810)+.036*np.sin(2*np.pi*73.416*x))*ramp(x,4.72,.04,.43))
for i in range(8):
 x=T(.15);add(.09+i*.299,(.038*wind(x,500,2800)+.111*np.sin(x*2*np.pi*175))*np.exp(-31*x)*ramp(x,.15,.002,.024),-.55+.14*i)
for t,g in [(0,.25),(2.5,.37),(4.66,.29),(30.5,.21),(50.02,.16)]:boom(t,g)
for t,h,p in [(.15,587,-.27),(.53,440,.19),(2.51,880,.2),(2.66,932,.12),(41.48,1174,0),(50.1,587,-.2),(50.48,440,.2)]:tone(t,h,1.92,.121,p)
locks=Path.home()/'Library/Mobile Documents/com~apple~CloudDocs/製作影片動畫/_參考/shanshiba-workflow/sfx/窗鎖'
for t,w,g,p in [(4.05,'handle',.69,-.34),(4.384,'click',.63,.38),(49.77,'click',.36,.1)]:
 fn=next(locks.glob('window_'+w+'*.mp3'))
 y=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(fn),'-ar','48000','-ac','1','-f','f32le','-']),np.float32)[:ix(1.28)]
 add(t,y*g,p)
 if w=='click':
  x=T(.35);add(t+.269,.094*wind(x,380,5300)*np.exp(-33*x)*ramp(x,.35,.001,.05),p)
x=T(4.92);add(2.11,(.08*np.sin(x*2*np.pi*73.416)+.034*np.sin(x*2*np.pi*110)+.035*wind(x,75,315))*ramp(x,4.92,1.19,.34))
for t,d,g in [(2.5,.64,.055),(5.43,1.2,.044),(7,2.2,.071),(10.50,1.1,.051),(14.48,1.15,.044),(19.79,1.77,.046),(24.8,.86,.046),(27.5,1.91,.058),(30.5,1.51,.057),(36.50,.91,.037),(42.98,.99,.032),(48.5,1.5,.044)]:rush(t,d,g)
x=T(54.5);fx*=np.interp(x,[0,19.75,19.92,20,20.01,53.15,54.5],[1,1,0,0,1,1,0])[:,None]
mix=.90*np.tanh(1.52*(music+fx))
write('sound/mix.wav',sr,(mix*32767).astype('int16'))
