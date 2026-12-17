"""Blender 5.x | The Winter Waiting Room, 24 fps / 88 seconds"""
import bpy as B, math, mathutils, os, sys, json, random
from math import sin,cos,pi,radians as rad
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
tmp=Path(os.getenv('TMPFILM',str(root/'cache')));tmp.mkdir(exist_ok=True)
os.chdir(root)
B.ops.wm.read_factory_settings(use_empty=True)
s=B.context.scene;data=B.data
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=4; s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1
s.render.use_persistent_data=True
pr=B.context.preferences.addons['cycles'].preferences
for d in ['METAL','OPTIX','CUDA','HIP']:
 try:
  dev=pr.get_devices_for_type(d)
  if any(x.type==d for x in dev):
   pr.compute_device_type=d
   for x in dev:x.use=x.type==d
   s.cycles.device='GPU';break
 except Exception: pass
s.render.fps=24;s.frame_end=88*24
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
s.render.filepath='//cache/'
s.view_settings.view_transform='Standard'
s.world=data.worlds.new('Winter air');s.world.color=(.31,.43,.68)
B.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
random.seed(74)
def color(c):
 return tuple((int(c[i:i+2],16)/255.)**2.2 for i in [0,2,4])+(1.,)
def mat(name,c,metal=0,glow=0):
 m=data.materials.new(name);m.diffuse_color=color(c);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=color(c);bs.inputs['Roughness'].default_value=.42;bs.inputs['Metallic'].default_value=metal
 if glow:bs.inputs['Emission Color'].default_value=color(c);bs.inputs['Emission Strength'].default_value=glow
 return m
def pic(path,screen=False):
 m=data.materials.new(path.stem);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
 tex=n.new('ShaderNodeTexImage');tex.image=data.images.load(str(path.resolve()),check_existing=True)
 if screen:l.new(n.new('ShaderNodeTexCoord').outputs['Window'],tex.inputs['Vector'])
 em=n.new('ShaderNodeEmission');l.new(tex.outputs[0],em.inputs[0]);l.new(em.outputs[0],n.get('Material Output').inputs[0])
 return m
def group(name):
 global col
 col=data.collections.new(name);s.collection.children.link(col)
group('01 | Coast line')
def obj(n,mesh,loc,par=None):
 o=data.objects.new(n,mesh);col.objects.link(o);o.parent=par;o.location=loc;return o
def geo(n,V,F,m,l,parent=None):
 g=data.meshes.new(n);g.from_pydata(V,[],F);g.materials.append(m);g.update();return obj(n,g,l,parent)
cache={}
def box(n,l,size,m,b=0,p=None,r=(0,0,0)):
 k=tuple(size)+(m.name,)
 if k not in cache:
  x,y,z=[v/2 for v in size]
  o=geo(n,[(i*x,j*y,h*z) for h in [-1,1] for j in [-1,1] for i in [-1,1]],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,l,p)
  cache[k]=o.data
 else:o=obj(n,cache[k],l,p)
 if b:
  mod=o.modifiers.new('Polished edge','BEVEL');mod.width=b;mod.segments=3;mod.harden_normals=True
 o.rotation_euler=r;return o
def tube(n,l,R,h,m,p=None,r=(0,0,0),cap=None,N=24):
 v=[(a*cos(2*pi*i/N),a*sin(2*pi*i/N),z) for z,a in [(-h/2,R),(h/2,R if cap==None else cap)] for i in range(N)]
 f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 o=geo(n,v,f,m,l,p);o.rotation_euler=r;return o
def beam(n,a,b,w,m,p=None):
 v=Vector(b)-Vector(a);o=box(n,Vector(a)+v/2,(w,w,v.length),m,0,p);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def key(o,t,l,r=None):
 o.location=l;o.keyframe_insert('location',frame=t)
 if r!=None:o.rotation_euler=r;o.keyframe_insert('rotation_euler',frame=t)
def light(n,loc,target,power,size,c,kind='AREA'):
 x=data.lights.new(n,kind);x.energy=power;x.color=color(c)[:3]
 if kind=='AREA':x.shape='DISK';x.size=size
 o=obj(n,x,loc);o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
snow=mat('Blue snow','e5f1ff');iron=mat('Gunmetal','233349',.32);bronze=mat('Bronze','b77542',.65);gold=mat('Brass','fbb450',.45)
red=mat('Persimmon lacquer','cf3322',.18);ivory=mat('Enamel','ffedbc',.09);green=mat('Ocean jade','0e5960',.25);glass=mat('Midnight glazing','112c48',.46)
lit=mat('Carriage glow','ffa448',0,1.45);head=mat('Headlamp','ffe599',0,3);spruce=mat('Pine','16434b')
sky=box('The Japanese Sea',(0,48,0),(1300,.2,460),pic(root/'art/dawn.png',True))
for attr in 'diffuse glossy transmission shadow volume_scatter'.split():setattr(sky,'visible_'+attr,False)
light('Golden hour',(5,-6,9),(0,0,0),1450,7,'ffbc83');light('Rim',(-4,5,6),(-2,0,1),1750,6,'ffd498')
box('Girder',(0,0,-.51),(125,2.25,.7),green,.05)
for z in [-.83,-.24]:box('flange',(0,-1.13,z),(125,.11,.1),iron)
for i in range(-60,61):
 box('rib',(i,-1.14,-.54),(.045,.06,.52),iron)
 if i%6==0:
  box('pier',(i,0,-3.1),(.95,2,4.4),iron,.06);box('cap',(i,0,-1.02),(1.45,2.23,.38),green,.05)
  for d in [-1,1]:beam('brace',(i,-.9,-2.8),(i+d*2,-.9,-.8),.2,green)
 for dx in [0,.5]:box('Sleeper',(i+dx,0,-.09),(.18,2,.12),iron)
box('Snowpack',(0,0,-.13),(124,2.34,.11),snow,.04)
for y in [-.48,.48]:box('Rail',(0,y,-.04),(124,.076,.08),bronze,.015)
for x in [-25,-16,-6,4,16,27]:
 box('Telegraph',(x,1,1.56),(.09,.09,3.4),iron)
 for z in [2.82,3.12]:
  box('cross arm',(x,1,z),(.11,1.34,.065),iron)
  for y in [.44,1.56]:tube('insulator',(x,y,z+.09),.058,.14,ivory,N=8)
for i in range(42):
 x=random.uniform(-29,29);y=random.choice([-1,1])*random.uniform(2.85,5.6)
 h=random.uniform(1.9,5.7);z=-3.25
 tube('Cedar',(x,y,z+h*.32),.08,h*.64,iron,N=8)
 for j in range(3):
  a=h*(.185-.034*j)
  for k,m in enumerate([spruce,snow]):tube('Branches',(x,y,z+h*(.45+j*.17+.047*k)),a*(1-k*.15),h*.4,m,cap=.008,N=9)
# Snow-covered shelf either side of a shallow river
for sign in [-1,1]:
 box('Riverbank',(0,sign*4.92,-3.78),(123,6.65,1.16),snow,.43)
box('Frozen river',(0,0,-4.28),(123,18,.48),green,.18)
# a sloping drift obscures the edge of the terrain
for j in range(-17,18):
 for side in [-1,1]:
  tube('Drift',(3*j,side*5.55,-3.32),2.92,.63,snow,cap=1.46,N=11)
group('02 | Persimmon express')
train=obj('Train / animated',None,(0,0,0))
for i in range(3):
 car=obj('Car '+str(i+1),None,(-i*6.26,0,0),train)
 def cab(n,l,dim,m,b=.01):return box(n,l,dim,m,b,car)
 cab('Coach',(0,0,1.03),(6,1.47,1.37),red,.14)
 cab('Cream band',(0,0,1.24),(6.015,1.49,.72),ivory,.068)
 cab('Base trim',(0,0,.42),(5.97,1.48,.085),green,.032)
 cab('Roof',(0,0,1.73),(5.88,1.55,.235),iron,.11)
 cab('Fresh snow',(0,0,1.815),(5.8,1.49,.13),snow,.062)
 cab('Undercarriage',(0,0,.31),(5.6,1.15,.21),iron,.05)
 if i>0:cab('Gangway',(3.12,0,1),(.32,1.1,1.24),iron,.05)
 for x in [-1.5,0,1.5]:
  cab('Vent',(x,0,1.93),(.72,.87,.14),green,.035)
  for j in range(5):cab('Vent fin',(x-.24+j*.12,0,2.007),(.03,.72,.025),iron,.004)
 for d in [-1,1]:
  cab('Waist',(0,d*.747,.767),(5.77,.02,.051),gold)
  for j in range(8):
   x=(j-3.5)*.56
   cab('Window seal',(x,d*.749,1.271),(.513,.037,.487),iron,.018)
   cab('Window',(x,d*.774,1.274),(.456,.022,.416),lit if j%5!=1 else glass)
   cab('Transom',(x,d*.79,1.39),(.46,.018,.019),bronze,.003)
  for x in [-2.54,2.54]:
   cab('Door',(x,d*.75,1.01),(.48,.04,1.13),green,.017)
   cab('Door glass',(x,d*.776,1.234),(.335,.03,.465),glass)
   cab('Step',(x,d*.76,.415),(.53,.1,.035),gold)
   cab('Handle',(x+.166,d*.787,.88),(.025,.035,.127),gold)
  for x in [-2,2]:
   cab('Bogie',(x,d*.49,.21),(1.13,.33,.22),iron,.03)
   for dx in [-.34,.34]:
    for y,R,m in [(.52,.208,iron),(.665,.123,bronze),(.69,.065,iron)]:tube('Wheel',(x+dx,d*y,.21),R,.047 if y>.6 else .24,m,car,(pi/2,0,0))
 for x in [3,-3]:
  d=x/3
  cab('Windscreen surround',(x,0,1.25),(.045,1.318,.637),green,.02)
  for y in [-.325,.325]:
   cab('Windshield',(x+d*.033,y,1.245),(.04,.563,.474),glass,.019)
   beam('Wiper',(x+d*.066,y-.16,1.03),(x+d*.066,y+.1,1.34),.023,iron,car)
   for dx,R,m in [(.012,.128,bronze),(.068,.092,head if i==0 and d>0 else red)]:tube('Lamp',(x+d*dx,y*1.46,.72),R,.076,m,car,(0,pi/2,0))
  cab('Buffer',(x,0,.389),(.21,1.33,.14),iron,.04)
  cab('Number panel',(x+d*.052,0,.69),(.05,.47,.2),green)
  cab('Express',(x+d*.077,0,.695),(.026,.36,.026),gold)
