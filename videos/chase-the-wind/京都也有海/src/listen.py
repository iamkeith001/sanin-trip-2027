import numpy as np,subprocess as sp,sys,os,json,time
from pathlib import Path
from scipy.io.wavfile import read,write
from faster_whisper import WhisperModel
model=WhisperModel('small',device='cpu',compute_type='int8',local_files_only=True,cpu_threads=3)
s=json.load(open('src/cues.json'))
timing={}
for i,(t,w,v) in enumerate(s):
 if w!='我':continue
 f=Path('sound/voice/%03d.wav'%t)
 while not f.exists():time.sleep(3)
 x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(f),'-ar','16000','-ac','1','-f','f32le','-']),np.float32)
 y,_=model.transcribe(x,language='zh',beam_size=3,temperature=0,condition_on_previous_text=False)
 print(t,len(x)/16000,s[i+1][0]-t,''.join(a.text for a in y),flush=True)
