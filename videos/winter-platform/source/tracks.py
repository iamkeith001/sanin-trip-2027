import bpy as B
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=B.context.scene
ed=s.sequence_editor_create()
for i,(name,fn) in enumerate([('Full mix | stereo','master'),('Voice | TW','speech'),('Winter waltz','score'),('Travel sounds','foley')]):
 if ed.strips.get(name):continue
 clip=ed.strips.new_sound(name,str(root/'audio'/f'{fn}.wav'),i+1,1)
 clip.mute=i>0
 print(name,clip.frame_final_duration,clip.mute)
s.render.use_sequencer=False
s.sync_mode='AUDIO_SYNC'
for screen in B.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.region_3d.view_perspective='CAMERA'
   space.overlay.show_overlays=False
if __file__.endswith('tracks.py'):
 B.context.preferences.filepaths.save_version=0
 B.ops.file.pack_all()
 B.ops.wm.save_as_mainfile(filepath=str(root/'冬日候車室.blend'))
