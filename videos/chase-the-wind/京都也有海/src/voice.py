from pathlib import Path
import sys,re,os,time,json
import numpy as np,torch,soundfile as sf
from voxcpm import VoxCPM
def cues():
 s=next(Path('.').glob('*錄音與分鏡.md')).read_text().split('## 第五天')[0]
 return [(int(a)*60+int(b),c,v.strip()) for a,b,c,v in re.findall(r'^(\d\d):(\d\d)　\*\*(.+?)\*\*　(.+)$',s,re.M)]
work=Path('sound/voice')
lines=cues()
Path('src/cues.json').write_text(json.dumps(lines,ensure_ascii=False,indent=1))
seed=int(os.environ.get('SEED','71'))
torch.manual_seed(seed)
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,device='mps',optimize=False)
rate=m.tts_model.sample_rate
def say(txt,fn,**kwargs):
 s=time.time()
 w=m.generate(text=txt,cfg_value=2.0,inference_timesteps=int(os.environ.get('STEPS','6')),max_len=180,**kwargs)
 sf.write(str(fn),w*.89/max(.01,abs(w).max()),rate)
 print('saved',fn,round(len(w)/rate,2),round(time.time()-s,1),txt,flush=True)
prompt='你看，這就是我想帶你去的地方。冬天的海邊，連風的聲音都特別好聽。'
ref=work/'guide.wav'
if not ref.exists():say('（年轻女性，台湾普通话，声音温暖清亮，轻松自然地和朋友聊天，语气带着笑意，语速适中）'+prompt,ref)
override={16:'從米子進，從岡山回來。',38:'漫畫家水木茂筆下的妖怪，化成一尊尊銅像，藏在街頭。',84:'彎腰從兩腿間看，像不像飛龍升天？這就叫飛龍觀。',94:'松樹上那一把把小扇子，打開才知道抽到什麼籤。',153:'館裡收藏的睡蓮，是日本畫家兒島虎次郎，'}
override.update({int(k):v for k,v in json.load(open("src/pronounce.json")).items()})
for t,c,txt in lines:
 if c!='我' or (len(sys.argv)>1 and str(t) not in sys.argv[1:]):continue
 fn=work/f'{t:03}.wav'
 if fn.exists() and len(sys.argv)==1:continue
 say(override.get(t,txt).replace('「','').replace('」',''),fn,reference_wav_path=str(ref),prompt_wav_path=str(ref),prompt_text=prompt)
