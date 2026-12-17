import json,os
from pathlib import Path
from scipy.io.wavfile import read,write
from scipy import signal
import numpy as np
rate=48000
def wav(f):
 r,v=read(f);v=v.astype(np.float32)/32768
 return signal.resample_poly(v,rate,r,axis=0) if r!=rate else v
def ix(t):return int(round(t*rate))
def rms(x):return np.sqrt(np.mean(x*x))
voice=np.zeros(ix(180),np.float32);info=[]
cues=json.load(open('src/cues.json'))
for i,(s,w,text) in enumerate(cues):
 if w=='同事':continue
 fn='sound/voice/%03d.wav'%s;v=wav(fn)
 v=signal.sosfilt(signal.butter(2,85,fs=rate,btype='highpass',output='sos'),v)
 inds=np.nonzero(abs(v)>0.008)[0];v=v[max(0,inds[0]-ix(.065)):inds[-1]+ix(.115)]
 end=cues[i+1][0] if s!=103 else 104
 t=s+min((end-s-len(v)/rate)*.25,.19)
 if s==153:t+=.30
 if s==158:t=s+.04
 if s==162:t=s+.36
 if s==175:t=s+.17
 assert t>=s and t+len(v)/rate<end,(s,t,len(v)/rate,end)
 x=np.arange(len(v))/rate
 v=np.tanh(.164*v/rms(v))*.89*np.clip(np.minimum(x/.008,(len(v)/rate-x)/.045),0,1)
 voice[ix(t):ix(t)+len(v)]=v;info.append([round(t,3),round(t+len(v)/rate,3),text])
Path('sound/timing.json').write_text(json.dumps(info,ensure_ascii=False,indent=1))
write('sound/旁白.wav',rate,(voice*32767).astype('int16'))
d=np.linspace(0,180,len(voice),endpoint=False)
duck=np.zeros_like(d)
for a,b,s in info:
 i=max(ix(a-.28),0);j=min(len(d),ix(b+.32));x=d[i:j]
 duck[i:j]=np.maximum(duck[i:j],np.interp(x,[a-.27,a,b,b+.31],[0,1,1,0]))
score=wav('sound/score.wav');fx=wav('sound/atmos.wav')
bed=(.74-.34*duck)[:,None]*score+(.83-.26*duck)[:,None]*fx
mix=voice[:,None]+bed
write(os.environ['T']+'/mix.wav',rate,(np.tanh(1.23*mix)*32700).astype('int16'))
print(len(info),round(rms(voice),3),round(rms(bed),3))
