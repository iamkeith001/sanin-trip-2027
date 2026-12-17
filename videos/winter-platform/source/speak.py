import subprocess as sp, json, pathlib
for i, (a,b,k,title,eng,t,line) in enumerate(json.load(open('source/story.json'))):
 f=pathlib.Path(f'audio/take{i:02d}.mp3')
 if not f.exists() or not f.stat().st_size:
  for rate in ['-6%','+2%','+9%','+16%']:
   sp.run(['edge-tts','--voice','zh-TW-HsiaoChenNeural','--rate='+rate,'--text',line,'--write-media',str(f)],timeout=35,check=True)
   d=float(sp.check_output(['ffprobe','-loglevel','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
   if d < b-t+.17:break
  print(i,rate,d,b-t,flush=True)
