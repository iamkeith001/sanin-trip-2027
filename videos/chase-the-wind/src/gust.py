"""Macro wind gust. Seeded 3D snow and sand transport, additive backlighting."""
import bpy as b
from pathlib import Path
from math import pi,sin,cos
from random import Random
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=8
s.render.fps=24;s.frame_end=49;s.render.film_transparent=True
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='Standard';s.render.use_motion_blur=True;s.render.motion_blur_shutter=.28
b.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
b.ops.object.camera_add(location=(0,-9,.12),rotation=(pi/2,0,0));cam=s.camera=b.context.object;cam.data.lens=44;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=8.35;cam.data.dof.aperture_fstop=.78
r=Random(154)
materials=[]
for index in range(5):
 m=b.data.materials.new('Crystalline %s'%index);m.use_nodes=True;n=m.node_tree.nodes
 e=n.new('ShaderNodeEmission');e.inputs[1].default_value=.55+.34*index
 for f,c in [(1,(.67,.84,1.,1)),(20,(.94,.97,1,1)),(32,(1.,.62,.22,1)),(49,(1.,.42,.105,1))]:
  e.inputs[0].default_value=c;e.inputs[0].keyframe_insert('default_value',frame=f)
 m.node_tree.links.new(e.outputs[0],n.get('Material Output').inputs[0]);materials.append(m)
# Small flurries move together with different vortices and depth.
for k in range(198):
 v=[];faces=[];mids=[]
 for j in range(24):
  x,y,z=r.gauss(0,.46),r.gauss(0,.08),r.gauss(0,.21)
  size=.002+r.random()**4*.012;start=len(v)
  for i in range(6):v.append((x+cos(i*pi/3)*size,y+r.uniform(-.45,.45)*size,z+sin(i*pi/3)*size*.71))
  faces.append(list(range(start,start+6)));mids.append(r.randrange(5))
 mesh=b.data.meshes.new('flakes');mesh.from_pydata(v,[],faces)
 for m in materials:mesh.materials.append(m)
 for j,face in enumerate(mesh.polygons):face.material_index=mids[j]
 o=b.data.objects.new('Vortex %03d'%k,mesh);s.collection.objects.link(o)
 y=r.uniform(-6.4,3);x=r.gauss(0,2.8);z=r.gauss(.2,1.2);ang=r.uniform(0,pi*2);v=r.uniform(6,13)
 for f in range(1,50,2):
  t=(f-25)/24
  o.location=(x+v*t+.35*sin(ang+4*t),y-.83*t+.4*cos(t*4+ang),z-.58*t*t+.44*sin(t*4.2+ang)+.24*t)
  o.rotation_euler=(ang*.21+.7*t,ang+1.6*t,.45*cos(t*4+ang))
  o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
s.frame_set(25)
root=Path(__file__).resolve().parents[1]
s.render.filepath='//gust/'
b.ops.wm.save_as_mainfile(filepath=str(root/'風雪入沙.blend'))
s.render.filepath=str(root/'gust'/'####')
b.ops.render.render(animation=True)
