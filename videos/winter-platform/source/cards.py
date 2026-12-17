group('03 | Postcards on the writing desk')
wood=mat('Walnut','653321');paper=mat('Cotton paper','fff1d5',0,.36);ruby=mat('Vermilion','d43a26',0,.16)
n=wood.node_tree.nodes;l=wood.node_tree.links;v=n.new("ShaderNodeVectorMath");v.operation='MULTIPLY';v.inputs[1].default_value=(1.2,17,6);l.new(n.new('ShaderNodeTexCoord').outputs['Object'],v.inputs[0])
noise=n.new('ShaderNodeTexNoise');l.new(v.outputs[0],noise.inputs['Vector']);noise.inputs['Scale'].default_value=1.6;noise.inputs['Detail'].default_value=4.
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=color('250f13');ramp.color_ramp.elements[1].color=color('be7440');l.new(noise.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],n.get('Principled BSDF').inputs[0])
def text3d(txt,x,y,z,h,m,p):
 g=data.curves.new('Letterpress','FONT');g.body=txt;g.size=h;g.materials.append(m);return obj(txt,g,(x,y,z),p)
cards={}
for k in range(1,10):
 X=115+24*(k%3);Y=-114+23*(k//3)
 desk=obj(f'Day {k} | still life',None,(X,Y,0))
 for j in range(-5,6):box('Desk',(0,j*1.96,-.16),(23.96,1.958,.32),wood,.016,desk)
 light('Window light',(X-3,Y+3,7),(X,Y,0),680,4,'ffdcaa')
 # Clothbound notebook with gilding
 book=obj('Journal',None,(-4.2,.5,.12),desk);book.rotation_euler.z=rad(12)
 for z,d,m in [(0,.12,green),(.19,.29,paper),(.38,.12,green)]:box('Book',(0,0,z),(4.8,7,d),m,.05,book)
 for x in [-2.18,2.18]:box('Foil',(x,0,.45),(.025,6.6,.01),gold,0,book)
 box('Spine',(-2.35,0,.23),(.2,6.96,.4),green,.06,book)
 # boarding stub
 ticket=obj('Railway ticket',None,(5.6,1.9,.08),desk);ticket.rotation_euler.z=-.22
 box('Card',(0,0,0),(3.56,1.59,.054),ivory,.022,ticket)
 for y in [-.7,.7]:box('Border',(0,y,.03),(3.44,.05,.012),ruby,0,ticket)
 for i in range(9):box('Perf',(1.05,-.55+i*.14,.036),(.018,.07,.005),iron,0,ticket)
 text3d('01 / '+str(10+k),1.12,.19,.039,.17,iron,ticket);text3d('JAPAN',1.13,-.27,.039,.16,ruby,ticket)
 text3d('WINTER  EXPRESS',-1.59,.04,.038,.263,iron,ticket);text3d('SAN-IN    /    2027',-1.55,-.365,.039,.18,iron,ticket)
 # two sharpened pencils
 for j in range(2):
  pen=obj('Pencil',None,(5.84+j*.44,-1.68,.124),desk);pen.rotation_euler.z=rad(-15+j*4)
  for y,R,length,m,tip in [(0,.112,4.24,ruby if not j else green,None),(2.305,.112,.37,ivory,.038),(2.55,.038,.12,iron,.002),(-2.15,.127,.3,gold,None),(-2.38,.111,.16,ivory,None)]:
   tube('Pencil',(0,y,0),R,length,m,pen,(-pi/2,0,0),cap=tip,N=8)
 # stack
 for i in range(3):
  o=box('Deckle',(0,0,.619+i*.064),(10.34,5.78,.059),paper,.018,desk);o.rotation_euler.z=rad([6,-4,1][i]*(1 if k%2 else -1))
 path=next((root/'art').glob(f'day-{k:02d}*')) if k!=9 else root/'art/supper.png'
 ink=pic(path);w,h=data.images[path.name].size
 half=5*h/w
 card=obj('Print '+str(k),None,(0,0,.88),desk);cards[k]=card
 box('Mat',(0,-.11,0),(10.34,2*half+.58,.065),paper,.02,card)
 front=geo('Gouache',[(-5,-half,.037),(5,-half,.037),(5,half,.037),(-5,half,.037)],[(0,1,2,3)],ink,(0,0,0),card)
 uv=front.data.uv_layers.new()
 for i,coord in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=coord
 text3d('THE WINTER WAITING ROOM     /    2027',-4.94,-half-.252,.038,.149,iron,card)
 text3d('No. 0'+str(k),4.36,-half-.252,.038,.16,ruby,card)
 for i in range(4):box('Stripe',(3.63+i*.165,-half-.19,.037),(.095,.145,.009),ruby if i%2 else green,0,card,(0,0,-.35))
def place(cam,card,k,u,f):
 # Dolly over the desk. Each view ends on a different detail of the print.
 X,Y,_=card.parent.location
 side=1 if k in [1,4,6,8] else -1
 pullback=k in [2,5,8]
 progress=(1-u) if pullback else u
 near=1-(1-progress)**3
 width=14.2-3.95*near-1.18*progress
 if k in (3,7,9):width=9.32-.92*u
 if k==1:width=14-4.2*(1-(1-u)**4)-1.36*u
 if k==8:width=8.85+1.55*u+3.95*u**3
 ang=(1-near)*side*6+side*1.2*(1-progress)
 if k in (3,7,9):ang=0
 h=width*43/36
 rise=.85*(1-min(1,u*3.6))**3 if k in [1,4,6] else 0
 key(card,f,(rise*side,-rise*.5,.88+rise),(rise*.102,-side*.042*rise,rad(ang)))
 px=side*(progress-.4)*.85;py=0
 if k==3:px=-.45+.9*u;width=8.11-.52*u
 if k==7:px=.48-.92*u;width=8.68-.51*u
 if k==9:px=-.3+.68*u
 h=width*43/36
 tilt=(1-near)*.24+.025*(1-progress) if k not in (3,7,9) else .02
 target=Vector((X+px,Y+py,.92+rise))
 pos=target+Vector((side*tilt*2,-sin(tilt)*h,h*cos(tilt)))
 # Fixed upright image axis, no camera roll at the zenith
 key(cam,f,pos,(tilt,side*tilt*2/h,0))
