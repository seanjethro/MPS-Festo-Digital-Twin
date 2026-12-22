import bpy as b,bmesh,math,json,csv,os,sys,random
from math import *
from mathutils import Vector
from PIL import Image,ImageDraw,ImageFont
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.unit_settings.length_unit='MILLIMETERS'
M={};cache={};K={};P=None
def mat(n,h,metal=0,r=.38):
 m=b.data.materials.new(n);m.use_nodes=True
 a=m.node_tree.nodes.get('Principled BSDF').inputs
 a['Base Color'].default_value=(*[ (int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)],1)
 a['Metallic'].default_value=metal;a['Roughness'].default_value=r;M[n]=m
for n,h,m,r in [('al','c3ccd3',.77,.32),('inox','e0e6eb',.93,.21),('black','202934',.15,.35),('slot','091421',.25,.6),('blue','007fcc',.13,.29),('navy','194364',.5,.31),('red','dd3022',0,.29),('green','24c779',0,.28),('white','e8ecea',.1,.37),('gold','c59659',.72,.31),('paint','a9b8c3',.33,.45),('yellow','ffbd16',0,.36),('floor','596877',.15,.46)]:mat(n,h,m,r)
def v(t):return Vector(t)*.001
def obj(n,p,data=None,parent=None):
 o=b.data.objects.new(n,data);S.collection.objects.link(o);o.parent=parent or P;o.location=v(p);return o
def joint(n,p,a,lim):
 o=obj(n,p);K[o.name]=dict(parent=P.name,pivot_mm=p,axis=a,limits=lim,rest=0,units='deg' if a.startswith('R') else 'mm',basis='648811 adjustable range' if n=='Transfer' else '648813 step' if n=='Index' else 'estimated')
 return o
def part(n,p,d,c='al',r=1,k=0,axis='Z'):
 key=(d,c,r,k)
 if key not in cache:
  bm=bmesh.new()
  if k:bmesh.ops.create_cone(bm,cap_ends=True,segments=k,radius1=d[0]/2,radius2=d[0]/2,depth=d[2])
  else:
   bmesh.ops.create_cube(bm,size=1)
   for a in bm.verts:a.co=Vector([i*j for i,j in zip(a.co,d)])
  if r:bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle()>.45],offset=min(r,min(d)*.22),segments=2,affect='EDGES')
  for a in bm.verts:a.co*=.001
  me=b.data.meshes.new(n);bm.to_mesh(me);bm.free();me.materials.append(M[c]);cache[key]=me
 o=obj(n,p,cache[key])
 if axis=='Y':o.rotation_euler.x=pi/2
 if axis=='X':o.rotation_euler.y=pi/2
 return o
B=part
def C(n,x,y,z,d,h,c='inox',axis='Z',k=32):return part(n,(x,y,z),(d,d,h),c,.55,k,axis)
def bolt(x,y,z):
 C('Washer',x,y,z+.6,12,1.2);C('M6',x,y,z+3,9,4);C('Socket',x,y,z+5,5,.3,'slot','Z',6)
def hose(points,c='blue',r=2):
 cu=b.data.curves.new('Line','CURVE');cu.dimensions='3D';cu.bevel_depth=r*.001;cu.bevel_resolution=2;cu.resolution_u=9
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for a,p in zip(sp.bezier_points,points):a.co=v(p);a.handle_left_type=a.handle_right_type='AUTO'
 cu.materials.append(M[c]);return obj('Tube' if c=='blue' else 'Cable',(0,0,0),cu)
def tag(t,x,y,z,w,h):
 im=Image.new('RGB',(1024,round(1024*h/w)),'#132b42');g=ImageDraw.Draw(im)
 f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',int(min(im.height*.74,1580/len(t))))
 g.text((512,im.height/2),t,font=f,fill='white',anchor='mm');g.rectangle((0,0,18,im.height),fill='#00afff')
 file=os.path.abspath('labels/'+t.replace(' ','_')+'.png');im.save(file)
 mat(t,'ffffff');m=M[t];nt=m.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(file);tex.image.pack();nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
 me=b.data.meshes.new(t);me.from_pydata([v((i*w/2,0,j*h/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,1,2,3)])
 uv=me.uv_layers.new()
 for a,u in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):a.uv=u
 me.materials.append(m);obj(t,(x,y,z),me)
os.makedirs('labels',exist_ok=True);os.makedirs('Renders',exist_ok=True)
def puck(x,y,z,c):
 global P
 old=P;P=obj('Workpiece '+c,(x,y,z));C('Body',0,0,12.5,40,25,c);C('Bore',0,0,25,17,.4,'slot');P=old
def post(x,y,h):
 B('Column',(x,y,h/2),(30,30,h))
 for i in [-1,1]:
  B('T slot',(x+i*15,y,h/2),(.4,6,h),'slot',0);B('T slot',(x,y+i*15,h/2),(6,.4,h),'slot',0)
 B('Foot',(x,y,5),(62,42,10))
 for i in [-23,23]:bolt(x+i,y,10)
roots=[]
for j,name in enumerate(['DISTRIBUTING','TESTING','PROCESSING']):
 P=obj(name,((j-1)*350,0,775));roots.append(P)
 B('Cabinet back',(0,341,-346),(346,15,642),'paint')
 for s in [-1,1]:
  x=s*169
  B('Powder coat',(x,0,-350),(12,698,650),'paint')
  for y in [-329,329]:
   B('Upright',(s*154,y,-350),(18,40,650))
   C('Swivel',s*145,y,-694,34,38)
   C('Caster',s*145,y,-739,72,32,'black','X')
   C('Axle',s*145,y,-739,32,41,'al','X')
   for u in [-19,19]:B('Fork',(s*145+u,y,-718),(4,29,48))
  for l in range(9):B('Vent',(s*175,189,-510+l*13),(1,137,5),'black')
 for z in [-665,-465,-35]:B('Shelf',(0,0,z),(346,700,20),'paint')
 B('Backplane',(0,-225,-295),(322,9,309),'al')
 for z in [-195,-310,-409]:
  B('DIN',(0,-235,z),(315,12,34))
  for i in range(30):B('Duct finger',(-145+10*i,-249,z-40),(7,34,32),'black')
 B('PLC',(0,-271,-302),(184,78,93),'black' if j==0 else 'navy')
 tag(['DVP32ES200R','FX3U 32MR','FX3U 32MR'][j],0,-311,-302,138,24)
 for i in range(18):
  x=i*9-77
  for s in [-1,1]:
   C('Terminal',x,-311,-302+s*34,6,3,'inox','Y')
   hose([(x,-313,-302+s*35),(x,-329,-302+s*52),(x,-261,-302+s*65)],['red','blue','black'][i%3],1)
  C('LED',x,-311,-283,3,2,'green' if i%5==0 else 'paint','Y')
 for i in range(31):
  x=-135+9*i;B('Terminal block',(x,-268,-405),(8,52,38),'blue' if i%6==0 else 'paint')
  for z in [-415,-395]:C('Screw',x,-295,z,5,2,'inox','Y')
 B('Supply',(-92,-264,-188),(119,58,58),'white')
 for i in range(11):B('Vent',(-143+i*7,-294,-188),(3,2,42),'black')
 B('Control console',(0,-369,-86),(330,58,112),'black',5)
 B('Fascia',(0,-400,-86),(321,5,105),'al')
 tag('0'+str(j+1)+'   '+name,0,-403,-56,184,26)
 for i,c in enumerate(['green','red','black','blue','white']):
  x=-91+i*45;C('Bezel',x,-408,-104,32,11,'black','Y');C('Button',x,-416,-104,23,9,c,'Y')
 for x in [-144,144]:
  for i in range(5):C('Socket',x,-406,-48-i*19,12,8,['red','black','blue','black','black'][i],'Y');C('Jack',x,-411,-48-i*19,5,2,'slot','Y')
 B('Profile core',(0,0,-17),(350,700,16),'al')
 for i in range(14):
  y=-325+50*i;B('Extrusion',(0,y,-5),(350,42,10),'al')
  B('Groove',(0,y+24,-9),(350,7,1),'black')
  for x in [-165,165]:
   if i in (0,13):bolt(x,y,0)
 B('SysLink',(0,-263,23),(196,51,46),'black')
 for i in range(24):
  x=-89+i*7.7;B('I/O',(x,-263,47),(7,43,12),'blue' if i%8==0 else 'paint');C('Contact',x,-275,53,4,1,'gold')
  hose([(x,-241,45),(x,-217,50),(112,-187+i*1.4,19),(132,-99+i*3,16)],'black',1.1)
 for y in [-140,166]:
  B('Cable duct',(0,y,18),(315,26,36),'paint')
  for x in range(-150,151,10):B('Notch',(x,y-13,14),(4,1,25),'slot')
  B('Lid',(0,y,38),(318,29,5))
 if j<2:
  C('Filter',102,267,54,39,99,'paint');B('Regulator',(102,267,117),(58,49,48))
  C('Dial',102,235,117,48,22,'black','Y');C('Gauge',102,223,117,41,2,'white','Y')
  for i in range(13):
   a=i*pi/8-.78;C('Tick',102+17*cos(a),221,117+17*sin(a),2,2,'black','Y')
  hose([(102,221,117),(93,221,127)],'red',1)
  C('Knob',102,267,161,39,44,'black')
  for i in range(22):C('Grip',102+19*cos(i*pi/11),267+19*sin(i*pi/11),161,3,37,'black')
  for i in range(5):
   x=-132+i*28;B('Valve',(x,254,39),(26,91,66),'al');B('Solenoid',(x,212,53),(24,31,48),'black')
   C('Override',x,206,79,8,6,'blue')
   C('Coupling',x,247,80,13,16,'gold')
   hose([(x,247,89),(x+5,222,113),(x+9,149,62),(x+20,86,22),(50,58+i*5,27)],'blue',2.4)

P=roots[0]
B('Feeder rail',(-130,62,25),(60,224,46))
B('Magazine socket',(-130,90,76),(62,62,56),'al')
for i in range(7):puck(-130,90,50+25*i,['red','black','inox'][i%3])
for i in range(28):
 a=2*pi*i/32-.99
 o=B('Magazine shell',(-130+24*cos(a),90+24*sin(a),188),(5,4.9,168),'al');o.rotation_euler.z=a
for z in [105,271]:C('Collar',-130,90,z,56,7,'black');C('Opening',-130,90,z+4,43,2,'slot')
C('Feed cylinder',-130,200,62,28,91,'al','Y')
old=P;P=joint('Feed',(-130,153,62),'Y',[-90,0]);C('Rod',0,-21,0,10,42,'inox','Y');P=old
for x in [-156,-104]:B('Guide',(x,37,61),(7,115,20),'black')
puck(-130,0,48,'red')
post(50,58,87);C('DSR housing',50,45,94,69,72,'al','Y')
C('Rotary hub',50,7,94,46,23,'black','Y')
P=joint('Transfer',(50,0,94),'RY',[-90,90])
B('Swing arm',(0,0,91),(27,18,186),'al')
B('Inlay',(0,-10,95),(6,2,156),'navy')
for z in [0,31,131,173]:C('Pin',0,-11,z,11,5,'inox','Y')
hose([(0,13,180),(41,11,153),(39,11,95),(27,11,28),(22,14,0)])
P=joint('Cup orientation',(0,0,180),'RY',[-90,90])
K[P.name]['basis']='virtual compensation for pickup alignment, not a confirmed physical joint'
K[P.name]['follow']='negative Transfer angle'
C('Vacuum port',0,0,1,13,26,'gold')
for i in range(4):C('Bellows',0,0,-10-3*i,14+3*i,4,'black')
P=old
hose([(55,70,32),(111,68,79),(73,82,114),(45,84,98)])
P=roots[1]
for x in [-149,-91]:C('Lift guide',x,55,139,12,262)
B('Lifting unit',(-120,74,143),(58,35,282))
C('Piston',-120,47,139,23,247,'al')
for z in [14,264]:B('End cap',(-120,52,z),(85,46,21),'black')
for z in [52,208]:
 for x in [-154,-86]:
  C('Recognition',x,-8,z+10,13,29,'gold','X')
  B('Sensor bracket',(x,8,z),(7,50,32),'al')
  hose([(x,-8,z+10),(x+5,48,z+10),(x,99,z),(0,128,24),(135,62,18)],'black')
old=P;P=joint('Lift',(-120,0,48),'Z',[0,167])
B('Retainer',(0,0,-8),(55,63,16),'al');B('Slide block',(0,39,-9),(79,23,36),'navy')
puck(0,0,0,'inox');P=old
B('Measurement head',(-120,14,284),(47,95,39),'al')
C('Transducer',-120,0,319,24,59,'black')
P=joint('Feeler',(-120,0,240),'Z',[0,15]);C('Probe',0,0,17,7,34);C('Tip',0,0,2,15,4,'black');P=old
post(-30,99,235);B('Cross beam',(-77,98,220),(122,33,29))
C('Eject cylinder',-120,138,61,22,117,'al','Y')
P=joint('Reject slide',(-120,78,61),'Y',[-52,0]);C('Rod',0,-23,0,9,46,'inox','Y');B('Pad',(0,-48,0),(29,5,20),'black');P=old
B('Slide actuator',(-117,91,226),(101,28,27),'navy')
P=joint('Eject',(-147,0,227),'X',[0,60])
B('Paddle',(0,0,0),(5,37,21),'black')
B('Pusher linkage',(0,47,0),(6,88,10))
P=old
for z in [20,257]:hose([(-104,70,z),(-62,87,z+12),(-68,148,84),(47,68,29)])
def ramp(n,start,end):
 global P
 old=P;P=obj(n,start);delta=Vector(end)-Vector(start);l=delta.length;P.rotation_euler=delta.to_track_quat('X','Z').to_euler()
 B('Bed',(l/2,0,-4),(l,55,8),'al')
 for s in [-1,1]:B('Lip',(l/2,s*26,7),(l,4,16),'navy')
 for i in range(8,int(l),12):C('Air jet',i,0,0,2,.3,'slot')
 P=old
ramp('Air slide',(-93,0,215),(188,0,113))
ramp('Reject',(-120,-34,48),(-120,-132,13))
post(123,0,125)
P=roots[2]
C('Gearbox',0,0,43,109,86,'black');C('Flange',0,0,91,88,16)
C('Drive motor',0,91,48,56,112,'al','Y')
old=P;P=joint('Index',(0,0,104),'RZ',[0,60]);C('Rotor',0,0,0,186,16,'al','Z',96)
for i in range(6):
 a=i*pi/3;x,y=120*cos(a),120*sin(a)
 o=B('Nest',(x,y,0),(76,78,16),'al',3);o.rotation_euler.z=a
 C('Seat',x,y,8,47,1,'black')
 for u in [-1,1]:bolt(x-u*29*sin(a),y+u*29*cos(a),8)
 bolt(28*cos(a),28*sin(a),8)
 if i in [1,4]:puck(x,y,9,'red' if i==4 else 'inox')
C('Hub',0,0,9,29,5)
P=old
for x,y,n in [(126,124,'Drill'),(-129,121,'Check')]:
 post(x,y,303);s=1 if x>0 else -1
 B('Linear guide',(x,y-21,227),(49,15,136),'black')
 for u in [-15,15]:C('Guide',x+u,y-32,226,8,134)
 P=joint(n,(60*s,104,241),'Z',[-57,0])
 B('Carriage',(32*s,-8,0),(97,39,39),'al')
 C('Spindle',0,0,23,46 if s>0 else 26,98,'paint')
 C('Cap',0,0,74,45 if s>0 else 29,14,'black')
 C('Chuck',0,0,-39,28,29,'black');C('Tool',0,0,-67,7,29)
 if s>0:
  for i in range(7):C('Flute',0,0,-59-i*3,7.6,1,'slot')
 P=old
 hose([(60*s,104,322),(81*s,129,357),(142*s,167,269),(146*s,216,53),(104,230,25)],'black',3)
post(116,-127,139);C('Sensor',101,-115,129,17,44,'gold','X')
C('Unloader',103,-167,127,33,65,'black','Y')
P=joint('Reject arm',(103,-132,127),'RZ',[-55,0]);B('Lever',(-28,0,0),(67,10,10),'al')
P=old
for x in range(-126,127,28):
 B('Relay',(x,249,37),(25,64,69),'navy');B('Connector',(x,227,74),(22,19,8),'black');C('Lamp',x,249,73,5,3,'green')
for root in roots:root.parent=None
for j,P in enumerate(roots):
 for i,t in enumerate(['START','STOP','AUTO','RESET','Q1']):
  if t not in M:tag(t,-91+i*45,-403,-129,35,9)
  else:
   a=b.data.objects[t];obj('Legend',(-91+i*45,-403,-129),a.data)
 for x in [-146,146]:
  for z in [-181,-302,-417]:C('Backplate screw',x,-231,z,8,5,'inox','Y')
 for i in range(4):
  x=56+22*i;B('Breaker',(x,-269,-186),(21,67,65),'white')
  B('Switch',(x,-304,-187),(15,12,21),'black');B('Window',(x,-304,-166),(12,3,5),'red')
 for i in range(9):
  x=120+i*3
  hose([(x,-101,16),(x,-85,29),(x,-55,17),(x,-14,12),(x,20,14),(x,140,18)],'black',1.4)
 for x in [-110,110]:
  hose([(x,-231,-253),(x,-200,-235),(x,-205,-134),(x,-206,-45)],'black',6)
 if j<2:
  for i in range(5):
   C('Port',50,58+i*5,27,5,9,'gold','X')
  B('Manifold',(56,68,27),(12,33,19),'black')
P=None
import numpy as np
rng=np.random.default_rng(45)
for key in ['al','paint','inox','black']:
 m=M[key];nt=m.node_tree
 val=nt.nodes.get('Principled BSDF').inputs['Roughness']
 grain=rng.normal(0,.026,(1024,1024))
 if key in ['al','inox']:grain+=rng.normal(0,.052,(1024,1))
 f=os.path.abspath('labels/'+key+'_roughness.png')
 Image.fromarray(np.uint8(np.clip(val.default_value+grain,.08,.85)*255)).save(f)
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(f);tex.image.colorspace_settings.name='Non-Color';tex.image.pack()
 nt.links.new(tex.outputs[0],val)
for me in list(cache.values()):
 if me.materials[0].name not in ('al','paint','inox','black'):continue
 uv=me.uv_layers.new()
 for poly in me.polygons:
  az=max(range(3),key=lambda i:abs(poly.normal[i]))
  ia,ib=[i for i in range(3) if i!=az]
  for k in poly.loop_indices:
   q=me.vertices[me.loops[k].vertex_index].co;uv.data[k].uv=(q[ia]*4,q[ib]*4)
for o in S.objects:
 if o.type=='CURVE' and o.data.materials[0].name=='black':
  if 'rubber' not in M:mat('rubber','202934')
  o.data.materials[0]=M['rubber']
for k,a in K.items():
 a['glb_axis']={'X':'+X','Y':'-Z','Z':'+Y','RY':'-Z','RZ':'+Y'}[a['axis']]
 a['glb_pivot_m']=[a['pivot_mm'][i]*s/1000 for i,s in [(0,1),(2,1),(1,-1)]]
 a['rest_local_blender_mm']=a.pop('pivot_mm')

P=None
b.context.view_layer.update()
with open('Dimensions.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['part','parent','local XYZ mm','local size XYZ mm','rotation radians XYZ','basis'])
 for o in S.objects:
  if o.type=='EMPTY':continue
  a=[Vector(q) for q in o.bound_box]
  w.writerow([o.name,o.parent.name,[round(i*1000,3) for i in o.location],[round((max(t)-min(t))*1000,3) for t in zip(*a)],list(o.rotation_euler),'visual estimate; tolerance unknown; see notes'])
json.dump(K,open('Kinematics.json','w'),indent=2)
S.world=b.data.worlds.new('Studio');S.world.color=(.45,.5,.56)
b.context.preferences.filepaths.save_version=0
S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True;S.cycles.max_bounces=4
S.render.resolution_percentage=100
S.view_settings.view_transform='AgX'
def light(p,power,size):
 d=b.data.lights.new('Softbox','AREA');d.energy=power;d.shape='DISK';d.size=size
 o=obj('Softbox',p,d);o.rotation_euler=(Vector((0,0,.64))-o.location).to_track_quat('-Z','Y').to_euler()
light((-1250,-980,2180),95,1.45);light((1150,-620,1550),61,1);light((220,1130,1900),115,1)
S.camera=obj('Camera',(0,0,0),b.data.cameras.new('Lens'));S.camera.data.lens=62
def view(n,p,t,w,h):
 S.camera.location=v(p);S.camera.rotation_euler=(v(t)-v(p)).to_track_quat('-Z','Y').to_euler()
 S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=os.path.abspath('Renders/'+n+'.png')
view('Overview',(1080,-2670,1820),(0,0,522),1536,1344)
S.render.use_persistent_data=True
S.render.image_settings.file_format='PNG'
S.render.film_transparent=False
b.context.view_layer.update()
print('Exporting',len(S.objects),flush=True)
b.ops.export_scene.gltf(filepath=os.path.abspath('Festo_MPS.glb'),export_apply=True,export_yup=True)
B('Studio floor',(0,0,-11),(24000,24000,20),'floor')
S.render.use_persistent_data=False
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Festo_MPS.blend'))
b.ops.render.render(write_still=True)
for i,n in enumerate(['Distribution','Testing','Processing']):
 x=(i-1)*350
 view(n,(x+360,-819,1430),(x,0,891),1152,1024);b.ops.render.render(write_still=True)


