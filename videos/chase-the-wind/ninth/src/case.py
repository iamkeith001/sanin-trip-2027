"""The ninth suitcase. 24 fps miniature stage, one animated hinge and a live H3 plate."""
from pathlib import Path
import bpy as b, math, random,os,sys
from mathutils import Vector
from math import pi,cos,sin,radians as deg
root=Path(__file__).resolve().parents[1]
out=Path(os.environ.get('R',str(root/'temp')));out.mkdir(exist_ok=True)
random.seed(17)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;data=b.data
b.context.preferences.filepaths.save_version=0;b.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=12
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
s.render.fps=24;s.frame_end=168;s.render.use_persistent_data=True
s.world=data.worlds.new('Terminal');s.world.color=(.082,.113,.148)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def rgb(c):return tuple((int(c[i:i+2],16)/255.)**2.2 for i in [0,2,4])+(1.,)
def material(n,c,metal=0,rough=.39,texture=0):
 m=data.materials.new(n);m.use_nodes=True;m.diffuse_color=rgb(c)
 g=m.node_tree;n=g.nodes;bs=n.get('Principled BSDF');v=bs.inputs
 v['Base Color'].default_value=rgb(c);v['Roughness'].default_value=rough;v['Metallic'].default_value=metal
 if texture:
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=texture;noise.inputs['Detail'].default_value=2.
  g.links.new(n.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs[0])
  bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.009
  g.links.new(noise.outputs['Fac'],bump.inputs['Height']);g.links.new(bump.outputs[0],v['Normal'])
 return m
red=material('Vermilion hide','c12619',.035,.385,115);leather=material('Dark leather','3b201d',.03,.38,145)
gold=material('Champagne brass','ffc378',.84,.24);copper=material('Aged brass','c7803b',.72,.295)
dark=material('Shadow','101722',.1,.45);edge=material('Chrome','859da9',.8,.26)
rubber=material('Black belt','192b36',.14,.39,48);cream=material('Ticket stock','ffebbe',0,.58,190)
ink=material('Ticket ink','141e25');thread=material('Stitching','ffb96e');silk=material('Velvet','081321',.05,.75,111)
others=[material(c,c,.12,.37,87) for c in ['0e4851','c69457','375471','15393e','42586c','163743','967347','205564']]
def obj(name,g,l,p=None):
 o=data.objects.new(name,g);s.collection.objects.link(o);o.parent=p;o.location=l;return o
meshes={}
def box(p,n,l,wh,m,bv=.0,r=(0,0,0)):
 k=(*wh,m.name)
 if k not in meshes:
  x,y,z=[q/2 for q in wh];g=data.meshes.new(n)
  v=[(a*x,c*y,d*z) for d in (-1,1) for c in (-1,1) for a in (-1,1)]
  g.from_pydata(v,[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]);g.materials.append(m);g.update()
  meshes[k]=g
 o=obj(n,meshes[k],l,p);o.rotation_euler=r
 if bv:
  mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=bv;mod.segments=5 if bv>.03 else 3;mod.harden_normals=True
 return o
def cyl(p,n,l,rad,h,m,r=(0,0,0)):
 key=('pin',rad,h,m.name);N=32
 if key not in meshes:
  g=data.meshes.new(n);g.from_pydata([(rad*cos(2*pi*i/N),rad*sin(2*pi*i/N),z) for z in [-h/2,h/2] for i in range(N)],[],[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]);g.materials.append(m);g.update();meshes[key]=g
 o=obj(n,meshes[key],l,p);o.rotation_euler=r;return o
fonts=[data.fonts.load('/System/Library/Fonts/Supplemental/'+f+'.ttf') for f in ['DIN Condensed Bold','Courier New Bold']]
def letters(p,txt,x,y,z,h,m,idx=0):
 g=data.curves.new('Print','FONT');g.body=txt;g.font=fonts[idx];g.align_x='CENTER';g.align_y='CENTER';g.materials.append(m);g.size=h
 return obj(txt,g,(x,y,z),p)
def setkey(o,f,l=None,r=None):
 if l is not None:o.location=l;o.keyframe_insert('location',frame=f)
 if r is not None:o.rotation_euler=r;o.keyframe_insert('rotation_euler',frame=f)
def panel(p,n,x,y,z,w,h,m,bv=.01):return box(p,n,(x,y,z),(w,h,.018),m,bv)
def tag(lid,id):
 card=obj('Embossed baggage tag',None,(.35,-1.35,.393),lid);card.rotation_euler.z=deg(-9 if id==9 else random.uniform(-12,9))
 panel(card,'Stiff stock',0,0,0,1.68,1.05,cream)
 panel(card,'Flag',-.624,0,.012,.413,1.047,red)
 letters(card,'YGJ',-.622,.14,.024,.227,cream);letters(card,'OKJ',-.622,-.14,.024,.227,cream)
 letters(card,'%02d'%id,-.067,.052,.014,.835,ink)
 letters(card,'S A N I N',.509,.373,.014,.082,ink,1)
 letters(card,'JAN 2027',.508,-.355,.014,.079,ink,1)
 panel(card,'perforation',.197,0,.01,.006,.95,copper,0)
 for i in range(30):
  panel(card,'Bar',.271+i*.0163,0,.013,.004+random.random()*.009,.477,ink,0)
 cyl(card,'Eyelet',(-.614,.403,.018),.062,.022,gold);cyl(card,'Punch',(-.614,.403,.032),.033,.008,leather)
 return card
def build(p,id,m):
 box(p,'Case',(0,0,.303),(4.6,2.68,.59),m,.14)
 for z,metal in [(.533,copper),(.574,gold),(.608,silk)]:
  box(p,'Lower trim',(0,0,z),(4.583,2.659,.04),metal,.018)
 lid=obj('Hinge '+str(id),None,(0,1.332,.62),p)
 box(lid,'Shell',(0,-1.332,.18),(4.6,2.68,.369),m,.149)
 box(lid,'Seal',(0,-1.332,.042),(4.578,2.66,.062),gold,.027)
 box(lid,'Suede lining',(0,-1.332,-.003),(4.386,2.47,.041),silk,.017)
 box(lid,'Inset',(0,-1.332,-.023),(4.09,2.21,.025),leather,.01)
 for sign in (-1,1):
  x=sign*1.43
  box(lid,'Leather strap',(x,-1.332,.369),(.284,2.51,.032),leather,.016)
  box(lid,'Strap return',(x,-2.661,.211),(.285,.034,.247),leather,.013)
  box(p,'Strap return',(x,-1.335,.298),(.285,.026,.46),leather,.012)
  box(p,'Clasp plate',(x,-1.366,.45),(.35,.072,.295),gold,.032)
  box(lid,'Buckle',(x,-2.729,.13),(.31,.09,.187),copper,.026)
  box(lid,'Release',(x,-2.774,.06),(.164,.045,.241),gold,.017)
  cyl(lid,'Pin',(x,-2.767,.158),.044,.278,gold,(0,pi/2,0))
  box(p,'Handle bracket',(.56*sign,-1.368,.371),(.263,.137,.208),gold,.05)
  box(p,'Mount',(.56*sign,-1.465,.37),(.114,.177,.104),copper,.015)
  for a in [-1,1]:
   for who,z,y in [(p,.125,1.201*a),(lid,.235,-1.332+1.201*a)]:
    box(who,'Corner protector',(2.153*sign,y,z),(.308,.312,.266),gold,.097)
    cyl(who,'Brad',(2.121*sign,y,z+.135),.035,.013,copper)
   if id==9:
    for j in range(45):
     panel(lid,'Thread',x+a*.11,-2.52+.054*j,.386,.006,.025,thread,0)
   else:panel(lid,'Thread',x+a*.11,-1.332,.382,.007,2.39,copper,0)
  cyl(p,'Hinge',(.99*sign,1.331,.605),.06,.59,gold,(0,pi/2,0))
 box(p,'Handle grip',(0,-1.557,.37),(1.22,.152,.128),leather,.059)
 for x in [-.49,.49]:box(p,'Handle cap',(x,-1.552,.37),(.064,.158,.137),gold,.03)
 tag(lid,id)
 return lid
# The moving conveyor is continuous across two camera setups.
belt=obj('Carousel',None,(0,0,0))
for j in range(-35,36):
 box(belt,'Ribbed slat',(j*.6,0,-.105),(.592,9.4,.19),rubber,.033)
 for y in [-4.15,4.15]:cyl(belt,'Belt rivet',(j*.6,y,-.005),.039,.025,edge)
for y in [-4.7,4.7]:
 box(None,'Sill',(0,y,-.015),(50,.17,.42),edge,.042)
 box(None,'Amber line',(0,y*.961,-.003),(50,.056,.035),gold,.006)
box(None,'Night',(0,0,-.39),(120,80,.22),dark)
for i in range(8):
 c=obj('Traveler %02d'%(i+1),None,((i%4-1.5)*4.92,(1.795 if i<4 else -1.725),0),belt);c.rotation_euler.z=deg(random.uniform(-3.8,3.8));build(c,i+1,others[i])
hero=obj('No. 09',None,(0,0,0));lid=build(hero,9,red)
for f,x in [(1,-1.3),(60,1.3),(61,38),(168,38)]:setkey(belt,f,(x,0,0))
for f,x in [(1,-32),(60,-32),(61,0),(168,0)]:setkey(hero,f,(x,0,0))
# repeat belt under hero
for j in range(-14,15):box(None,'Rubber',(j*.6,0,-.139),(.587,9.38,.213),rubber,.027)
def light(n,l,t,power,size,colour):
 lamp=data.lights.new(n,'AREA');lamp.energy=power;lamp.shape='RECTANGLE';lamp.size=size;lamp.size_y=size*.234;lamp.color=rgb(colour)[:3]
 o=obj(n,lamp,l);o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
light('Dawn rim',(-3,4.4,4.9),(0,0,.65),1030,6,'ffae67')
light('Cool skylight',(5,2,7),(0,0,0),1240,7,'9fcbff')
light('Book light',(-4,-5,5),(0,0,0),680,6,'ffe5cd')
light('Rim left',(-9,2,6),(-8,0,0),1050,4,'74caff')
light('Rim right',(10,-2,5),(8,0,0),960,4,'ffd58f')
light('Clasp glint',(1,-4,2.4),(0,0,1),135,3,'ff754e')
# Portal is the actual moving gull shot on the floor of the suitcase.
mat=material('Ocean passage','ffffff');nt=mat.node_tree
tex=nt.nodes.new('ShaderNodeTexImage');tex.image=data.images.load(str(root.parent/'shots/B/clip_smooth.mp4'))
tex.image_user.frame_start=132;tex.image_user.frame_duration=124;tex.image_user.use_auto_refresh=True
em=nt.nodes.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1.15
nt.links.new(tex.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
g=data.meshes.new('Live plate');g.from_pydata([(-2.189,-1.251,.636),(2.189,-1.251,.636),(2.189,1.251,.636),(-2.189,1.251,.636)],[],[(0,1,2,3)])
uv=g.uv_layers.new()
for j,co in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[j].uv=co
g.materials.append(mat);obj('Boundary of the sea',g,(0,0,0),hero)
cam=s.camera=obj('Camera',data.cameras.new('50mm prime'),(0,0,0));cam.data.lens=48;cam.data.clip_end=140
def ease(x):return .5-.5*cos(pi*max(0,min(1,x)))
for f in range(1,169):
 if f<=60:
  u=(f-1)/59;position=(-1.2+1.95*u,-.33,30.65-1.78*u);rotation=(.019,0,deg(-5+5*u))
 elif f<=108:
  u=(f-61)/47;position=(1.24-.87*u,-1.24+.77*u,3.25+.656*u);rotation=(.44-.201*u,.29-.207*u,deg(-18+13*u))
 else:
  u=(f-109)/59;v=ease(u);h=ease((u-.08)/.665)
  position=(1.35*(1-v),-4.68*(1-v),5.21+1.99*v-1.535*v**3)
  rotation=(.83*(1-v),.213*(1-v),deg(6*(1-v)))
 setkey(cam,f,position,rotation)
 angle=0 if f<=112 else -deg(108)*ease((f-112)/36)+deg(4)*ease((f-148)/11)
 setkey(lid,f,r=(angle,0,0))
for f in [1,61,109,132]:s.timeline_markers.new(str(f),frame=f)
s.frame_set(78);s.render.filepath='//frames/'
b.ops.wm.save_as_mainfile(filepath=str(root/'09.blend'),relative_remap=True)
if '--preview' in sys.argv:
 s.render.resolution_percentage=40
 for f in [1,58,62,91,109,128,143,164,168]:
  s.frame_set(f);s.render.filepath=str(out/f'case{f}.jpg');b.ops.render.render(write_still=True)
else:
 s.render.filepath=str(out/'frames'/'####');b.ops.render.render(animation=True)
