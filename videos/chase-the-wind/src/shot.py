import os,sys,json,subprocess as sp
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
root=Path(__file__).resolve().parents[1];os.chdir(root)
repo=Path.home()/'Library/Mobile Documents/com~apple~CloudDocs/製作影片動畫/_參考/shanshiba-workflow-colab'
def make(k,d,scene,camera,action,sound,subject=None):
 p=Path('shots')/k;p.mkdir(exist_ok=True,parents=True)
 first=next(Path('art').glob(k+'_*.png'))
 (p/'first.png').write_bytes(first.read_bytes())
 R=48000
 t=np.arange(round(R*d))/R;rng=np.random.default_rng(721+ord(k))
 def noise(l,h):
  w=sosfilt(butter(3,[l,h],fs=R,btype='bandpass',output='sos'),rng.standard_normal(len(t)))
  return w/np.std(w)
 def peak(a,w):return np.exp(-((t-a)/w)**2)
 wave=noise(90,480)*.007+noise(750,4200)*.002
 if k in 'ABCDEGHIJKL':
  wave+=noise(58,220)*(.014*peak(1.8,1.32)+.007*peak(4,1.8))
 if k in 'ABCDJK':wave+=noise(240,3600)*(.018*peak(1.55,.76)+.009*peak(3.44,1))
 if k=='A':
  wave+=peak(3.9,1.41)*(.038*noise(50,440)+.036*np.sin(2*np.pi*(166*t-3.8*t*t))+.028*np.sin(2*np.pi*(251*t-5.7*t*t)))
  for a in np.arange(1,5.8,.52):
   for u in [a,a+.122]:wave+=peak(u,.022)*peak(3.8,1.5)*noise(180,1800)*.069
 if k in 'FGH':wave+=noise(700,6100)*peak(2.55,1.5)*.014
 if k=='I':
  for a in np.arange(.3,d,.44):wave+=peak(a,.085)*noise(85,515)*.031
 if k=='J':wave+=.12*peak(1.4,.05)*np.sin(2*np.pi*(570*t+1900*(t-1.4)**2))
 wave*=np.clip(np.minimum(t,d-t)*14,0,1)
 write(p/'guide.wav',R,(np.clip(wave,-1,1)*32767).astype('int16'))
 spec=dict(duration=d,size=[1344,768],seed=17270+ord(k),steps=14,draft=True,style='A cinematic live-action winter travel film on the coast of western Japan. Detailed natural textures, cold deep teal shadows, golden light, organic motion blur, realistic scale and continuous motion, one shot.',setting=scene,first_frame='first.png',audio={'fixed':{'file':'guide.wav'}},soundscape=sound,music='N/A',subjects=[{'key':'party','desc':subject}] if subject else [],shots=[dict(camera=camera,action='Starting from <Picture 1>, '+action,dialogue=[])],constraints=['One continuous shot. Stable geometry. No cuts or crossfades. No subtitles and no on-screen text appear.', 'Exactly six distant adult hikers remain throughout.' if subject else 'No people enter the shot.'])
 (p/'spec.json').write_text(json.dumps(spec,indent=2))
 sp.run([sys.executable,str(repo/'tools/h3_shot.py'),str(p/'spec.json'),'--out',str(p/'lint'),'--dry-run'],check=True)
if __name__=='__main__':
 for k in sys.argv[1:]:make(k,*json.load(open('src/actions.json'))[k])
