"""Score, effects and dialogue. 44 bars in 3/4, quarter note 90."""
import json,subprocess as sp,numpy as np
from scipy import signal
from scipy.io.wavfile import write
from pathlib import Path
from math import pi
R=48000; N=R*88;rng=np.random.default_rng(20270111)
M=np.zeros((N,2),np.float32);V=M.copy();S=M.copy()
def sec(d):return np.arange(int(R*d))/R
def put(A,t,w,pan=0):
 a=round(t*R);b=min(N,a+len(w))
 if b<=a:return
 A[a:b]+=w[:b-a,None]*np.sqrt([1-pan,1+pan])
def rms(w):return np.sqrt(np.mean(w*w)+1e-12)
def band(t,lo,hi):
 w=signal.sosfilt(signal.butter(3,[lo,hi],btype='band',fs=R,output='sos'),rng.standard_normal(len(t)))
 return w/rms(w)
def note(t,n,g,pan=0,kind='piano',dur=3.25):
 x=sec(dur);f=440*2**((n-69)/12);a=2*pi*f*x
 if kind=='bow':
  w=sum(np.sin(a*det+.22*np.sin(2*pi*5.1*x)+k) for k,det in enumerate([.996,1,1.004,2.002]))/3
  w*=np.minimum(1,x/.7)*np.minimum(1,(dur-x)/.86)
 elif kind=='bell':
  w=sum(np.sin(a*h)*v*np.exp(-x*d) for h,v,d in [(1,1,1.6),(2.008,.32,2.8),(2.76,.14,3.4),(5.4,.07,5.2)])*(1-np.exp(-x*180))
 else:
  w=(np.sin(a)*.58+np.sin(a*1.0016)*.42+sum(np.sin(a*h)*v*np.exp(-x*d) for h,v,d in [(2.001,.34,2.2),(3.008,.16,3.1),(4.013,.085,4.6),(6.019,.04,7)]))
  w*=np.exp(-x*(1.38 if n>52 else .95))*(1-np.exp(-x*135))
 put(M,t,w*g*np.clip((dur-x)*10,0,1),pan)
# D major, alternating suspended and open voicings
ch={'D':[38,45,54,57,62,64],'B':[35,42,50,54,57,62],'G':[31,43,50,57,59,62],'A':[33,45,52,57,61,64],'E':[40,47,55,59,62,66],'F':[37,45,52,57,61,64]}
seq='D F B G D A G A B G D A E A D G B A G A D F G A B G D A E A D F G B E A G A B G D A D D'.split()
theme=[[74,0,69,71,0,0],[69,0,66,64,0,0],[62,0,66,69,71,0],[67,0,0,0,0,69],[74,0,0,78,76,0],[73,0,69,0,0,0],[71,69,67,0,66,0],[64,0,0,0,0,0]]
for i,name in enumerate(seq):
 c=ch[name];t=i*2
 gain=(.84 if i<8 else 1 if i<38 else .78)
 if i==43:break
 note(t,c[0],.078*gain,-.18,dur=3.7)
 if 3<=i<=42:
  for j in [2,3,4]:note(t-.22,c[j],.032*gain,(j-3)*.57,'bow',2.91)
 for j,idx in enumerate(([1,2,3,5,4,3] if i%2==0 else [1,2,4,3,5,3])):
  if (i<3 or 13<=i<18 or i>39) and j%2:continue
  note(t+.333333*j+.022,c[idx],(.037 if j else .053)*gain,-.25+idx*.09)
 if i in (12,13,14,15,16,17,38,39):continue
 for j,n in enumerate(theme[i%8]):
  if not n:continue
  if i%8==0 or i<2 or i>=40:n=[74,76,81,78,76,74][j]
  n=min([c0+o for c0 in c[1:] for o in (0,12,24,36)],key=lambda q:abs(n-q))
  note(t+j/3,n,.049*gain,.22,'piano')
  if (j==0 and i%2==0) or 18<=i<=21:note(t+j/3,n+12,.018,.34,'bell')
for t,n in [(0,78),(.34,81),(.68,86),(26,81),(26.33,86),(66,78),(66.35,83),(84,74),(84.32,81),(84.66,86)]:note(t,n,.047,-.22,'bell')
for channel in range(2):
 ir=sec(1.48);imp=rng.normal(size=len(ir))*np.exp(-4*ir)*(ir>.028)
 M[:,channel]+=signal.oaconvolve(M[:,1-channel],imp/np.linalg.norm(imp),'full')[:N]*.24
for a,b,k,*_ in json.load(open('source/story.json')):
 t=sec(b-a);env=np.clip(np.minimum(t,b-a-t)*1.85,0,1)
 if k==0:
  put(S,a,env*(band(t,56,212)*.012+band(t,260,1450)*.003),.1)
  for off in np.arange(.16,b-a-.16,.53):
   for dt,g in [(0,.053),(.115,.035)]:
    x=sec(.18);w=(np.sin(2*pi*148*x)+.38*band(x,620,2100))*np.exp(-33*x)
    put(S,a+off+dt,w*g*env[int(off*R)],.45-off/(b-a))
 if k in [3,4,5,7]:put(S,a,.008*env*band(t,270,3600)*(.56+.32*np.sin(t*2)),.2)
 if k in [1,4,6,8]:
  x=sec(.65);put(S,a,.017*band(x,640,4600)*np.sin(pi*x/.65)**3,-.45)
def stamp(t):
 ms=round(t*1000);return f'00:{ms//60000:02d}:{ms//1000%60:02d},{ms%1000:03d}'
subs=[];meta=[]
lines=['這個冬天，想約你們，一起去看海。','我們六個人，帶著八只大箱子。|從米子到境港，先把行李寄走，|再去妖怪街散步。','明天，換我們輕裝上路。','從米子到鳥取，|再換濱風號，去城崎。','這裡住兩晚。|明天，就慢慢過吧。','泡完湯，正好趕上晚飯。','第四天，去看海的另一面。','彎下腰，從兩腿中間看。|那條松林，像不像一條龍？','回到鳥取，行李寄好，趕得上巴士，','就去砂丘，讓風把我們的腳印，|吹回海裡。','接著，坐上往岡山的特急。','沿著山勢，走一段吉備津神社的長廊。','到了倉敷，先看大原美術館。|出來以後，河裡還有一幅畫。','回家的時候，八只箱子，還裝得下嗎？','有些風景，還是要六個人一起看，才好。']
for i,(a,b,k,title,en,start,line) in enumerate(json.load(open('source/story.json'))):
 w=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',f'audio/take{i:02d}.mp3','-ar',str(R),'-ac','1','-f','f32le','-']),np.float32)
 idx=np.where(abs(w)>.004)[0];w=w[max(0,idx[0]-960):idx[-1]+1440]
 w=signal.sosfilt(signal.butter(2,85,btype='highpass',fs=R,output='sos'),w)
 w=.48*np.tanh(w/(rms(w)*4.3));put(V,start,w)
 D=len(w)/R;meta.append(dict(index=i,file=f'take{i:02d}.mp3',start=start,duration=D,end=start+D))
 parts=lines[i].split('|');assert ''.join(parts)==line
 cur=0;cuts=[start]
 e=np.mean(w[:len(w)//480*480].reshape(-1,480)**2,axis=1)
 for p in parts[:-1]:
  cur+=len(p);center=round(len(e)*cur/len(line));cand=np.arange(max(90,center-33),min(len(e)-85,center+34))
  q=np.convolve(e,np.ones(8)/8,'same')[cand]+.0000007*(cand-center)**2
  cuts.append(start+cand[q.argmin()]/100)
 cuts.append(min(b-.02,start+D+.16))
 for j,p in enumerate(parts):subs.append([round(cuts[j],3),round(cuts[j+1],3),p])
for r,z in zip(meta,meta[1:]):assert r['end']<z['start'],(r,z)
Path('audio/audio_meta.json').write_text(json.dumps(meta,indent=2))
Path('source/cues.json').write_text(json.dumps(subs,ensure_ascii=False,indent=1))
Path('film/冬日候車室.srt').write_text(''.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{p}\n\n' for i,(a,b,p) in enumerate(subs)))
env=np.zeros(N,dtype=np.float32)
for entry in meta:env[int(entry['start']*R):int(entry['end']*R)]=1
duck=signal.fftconvolve(env,np.ones(24000)/24000,'same')
M*=((1-.43*duck)*np.clip((88-np.arange(N)/R)/1.85,0,1))[:,None]
for name,W in [('score',M),('foley',S),('speech',V),('mix',M+V+S)]:
 print(name,rms(W),abs(W).max())
 write('audio/'+name+'.wav',R,(np.clip(W,-1,1)*32766).astype('int16'))
