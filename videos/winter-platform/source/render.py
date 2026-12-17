import bpy as B, os, json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];s=B.context.scene
tmp=Path(os.getenv('TMPFILM',str(root/'cache')));path=tmp/'final';path.mkdir(exist_ok=True,parents=True)
s.render.resolution_percentage=100
s.render.filepath=str(path/'####');s.render.use_overwrite=False;s.render.use_placeholder=False
s.cycles.samples=3;s.render.use_persistent_data=True
mode=sys.argv[-1]
for a,b,k,*_ in json.load(open(root/'source/story.json')):
 if (k==0 and mode=='cards') or (k!=0 and mode=='rail'):continue
 s.frame_start=a*24+1;s.frame_end=b*24;B.ops.render.render(animation=True)
