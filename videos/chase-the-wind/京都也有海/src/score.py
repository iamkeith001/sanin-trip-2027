"""Eight days / six pictures. Original cue in D with plucked strings, brushed drums and celesta."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import write,read
import json
rng=np.random.default_rng(604)
sr=24000
pi=np.pi
def ix(s):return round(sr*s)
def T(d):return np.arange(ix(d))/sr
music=np.zeros((ix(180),2),np.float32);fx=np.zeros_like(music)
def emit(tr,t,y,pan=0):
 k=ix(t);n=min(len(y),len(tr)-k)
 if n>0:tr[k:k+n]+=y[:n,None]*np.sqrt([1-pan,1+pan])
def band(x,lo,hi):
 a=signal.sosfilt(signal.butter(3,[lo,hi],btype='bandpass',output='sos',fs=sr),rng.standard_normal(len(x)))
 return a/a.std()
def env(x,d,a,r):return np.clip(np.minimum(x/a,(d-x)/r),0,1)
def note(t,n,d,g,kind='key',p=0,tr=music):
 x=T(d);a=2*pi*440*2**((n-69)/12)*x
 if kind=='key':
  y=sum(v*np.sin(a*(k+.00025*k**2)+k*.41)*np.exp(-x*(1.34+.51*k)) for k,v in enumerate([0,1,.43,.25,.08,.084,.04]))
  y+=band(x,740,4600)*.066*np.exp(-45*x);y*=env(x,d,.005,.32)
 if kind=='bell':
  y=(np.sin(a)+.25*np.sin(a*2.008)+.127*np.sin(a*3.991)+.13*np.sin(a*2.741))*env(x,d,.004,.32)*np.exp(-2.3*x)
 if kind=='bow':
  y=0
  for z in range(4):
   l=a*(1+rng.uniform(-.0028,.0028))+.082*np.sin(2*pi*4.2*x+z*1.6)+z*1.18
   y=y+np.sin(l)+.31*np.sin(l*2)+.129*np.sin(l*3)
  y=(y*.42+band(x,90,3700)*.018)*env(x,d,.52,.67)
 if kind=='bass':y=(np.sin(a)+.33*np.sin(a*2)+.14*np.sin(a*3))*np.exp(-1.6*x)*env(x,d,.018,.28)
 emit(tr,t,g*y,p)
def drum(t,g,key):
 x=T(.72)
 if key==0:q=np.sin(2*pi*(64*x+2.1*(1-np.exp(-x*23))))*np.exp(-6*x)+band(x,240,1300)*.22*np.exp(-45*x)
 if key==1:q=band(x,1450,7200)*np.exp(-x*19)
 if key==2:q=(np.sin(x*3000)+.53*np.sin(x*4720)+.33*band(x,500,2100))*np.exp(-x*41)
 emit(music,t,q*env(x,.72,.002,.05)*g,[-.04,.42,-.3][key])
chords={'D':[38,45,54,57,62,64],'G':[31,43,50,54,59,62],'B':[35,42,50,54,57,62],'A':[33,45,52,57,61,64],'E':[40,47,55,59,62,66],'F':[42,49,54,57,61,66]}
# meter changes for city, water and aerial passages
for at,end,prog,style in [(0,12,'DGAD',0),(12,25,'GBADG',1),(25,44,'BGDEGAD',2),(44,67,'GEFBDAD',0),(67,91,'DAGBGDEA',3),(91,102,'GEAD',2),(106,120,'BEGA',0),(120,136,'GBEAD',3),(136,162,'DAGBGEAD',0),(162,172,'GAD',1)]:
 bar=(end-at)/len(prog)
 for j,c in enumerate(prog):
  t=at+j*bar;ns=chords[c]
  g=[.78,.88,.88,1.08][style]
  for k in range(6):note(t,ns[k],bar+.58,g*(.05 if k<3 else .032),'bow',[-.02,.09,-.48,.62,-.53,.45][k])
  for k,index in enumerate(([1,4,5,3,4,5],[1,3,4,2,5,3,4,2],[1,3,4,5,2,3,4,5],[1,2,3,4,5,4,3,2])[style]):
   note(t+k*bar/(6 if style==0 else 8),ns[index]+(12 if j%3==2 and k>0 else 0),1.49,g*(.078 if k%2==0 else .045),'key',(-1)**k*.37)
  note(t,ns[0],bar*.78,.097,'bass')
  if style:
   drum(t,.18,0);drum(t+bar*.5,.096,0)
   for k in [1,3,5,7]:drum(t+bar*k/8,.016 if k!=3 else .023,1)
   for k in [.25,.75]:drum(t+k*bar,.056 if style==2 else .022,2)
  if j%2==0:
   mel=[[69,74,76,78],[74,76,81,78],[78,76,74,69],[71,69,66,64]][(j//2+style)%4]
   for k,n in enumerate(mel):note(t+bar*[0,.375,.5,.875][k],n,1.8,.051 if k<3 else .037,'bell',.16)
for t in (7,24.9,48,67,84.32,105.9,120,136,162,177.1):
 for k,n in enumerate([50,57,64,66,69,74]):note(t+k*.063,n,2.6,.073 if t<176 else .098,'key',k*.14-.35)
for j in range(2):
 x=T(1.92);ir=rng.standard_normal(len(x))*np.exp(-x*3.72)*(x>.019)
 music[:,j]+=.29*signal.oaconvolve(music[:,1-j],ir/np.linalg.norm(ir))[:len(music)]
def wash(t,d,g):
 for p in [-.76,.76]:
  x=T(d);emit(fx,t-d*.66,g*band(x,110,1900)*np.exp(-((x/d-.63-.075*p)/.18)**2)*env(x,d,.06,.09),p)
for t in [7,12,19,25,33,44,54,67,70.65,78,84.5,91,100,109,120,130,136,149,162,168]:wash(t,1.14,.019 if t!=70.65 else .04)
for t,w,l in json.load(open('src/cues.json')):
 if w=='同事':
  note(t+.045,79,.75,.105,'bell',-.15,fx);note(t+.18,86,.84,.093,'bell',.11,fx)
for i in range(6):
 for t in [22.12+.39*i,162+i]:
  x=T(.25);emit(fx,t,.06*band(x,720,5300)*np.exp(-x*38)*env(x,.25,.001,.02),i*.2-.5)
for t,k,d,g in [(0,'E',7,.91),(14,'A',5,.74),(28,'B',5,1.3),(47,'C',6,1.1),(62,'D',4,1.45),(73,'E',7,1.6),(87,'E',6,1.05),(100,'G',5,.83),(109,'G',5,1.1),(114,'H',6,1.27),(120,'A',4,.49),(125,'I',5,1.08),(136,'J',4,.76),(140,'K',6,1.1),(155,'K',5,.63),(168,'L',6,1.21)]:
 r,y=read('../shots/'+k+'/guide.wav');v=signal.resample_poly(y.astype(float)/32768,sr,r)[:ix(d)]
 emit(fx,t,v*env(T(len(v)/sr),len(v)/sr,.34,.52)*g)
for t in [44.12,44.65,45.17,45.75,58.3,58.87,59.5,60.05,60.71,61.29,126.12,126.74,127.33]:
 for u,g in [(t,.092),(t+.086,.057)]:
  x=T(.33);emit(fx,u,(np.sin(x*2*pi*388)+.43*np.sin(x*2*pi*905)+.5*band(x,430,4700))*np.exp(-x*41)*g*env(x,.33,.002,.07),np.sin(u*5)*.52)
for p in [-.8,.8]:
 for t,d,g in [(103.79,3.53,.061),(105.88,4.34,.027),(110.5,4,.014)]:
  x=T(d);q=env(x,d,.85,d*.69)**1.5
  emit(fx,t,(band(x,83,470)+.42*band(x,650,3200)+.13*band(x,4000,9200))*q*g,p)
x=T(180)
music*=np.interp(x,[0,1,23,45,66,70,82,91,100,102.92,106,107,118,128,138,154,168,171.82,177,177.3,178.8,180],[.3,.84,1,.84,.85,.92,1.08,.84,.76,0,0,.87,.83,.82,.77,.91,.96,0,0,1,1,0])[:,None]
for n,w in [('score',music),('atmos',fx)]:
 print(n,w.std(),abs(w).max())
 write('sound/'+n+'.wav',sr,(np.clip(w,-1,1)*32767).astype(np.int16))
