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
offset=(0,0,0)
def obj(n,p,data=None,parent=None):
 o=b.data.objects.new(n,data);S.collection.objects.link(o);o.parent=parent or P;o.location=v(p)+v(offset);return o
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
 cu=b.data.curves.new('Line','CURVE');cu.dimensions='3D';cu.bevel_depth=r*.001;cu.bevel_resolution=1;cu.resolution_u=5
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for a,p in zip(sp.bezier_points,points):a.co=v(p);a.handle_left_type=a.handle_right_type='AUTO'
 cu.materials.append(M[c]);return obj('Tube' if c=='blue' else 'Cable',(0,0,0),cu)
random.seed(34)
from mathutils import Matrix
from pathlib import Path
import numpy as np
for key,h,m,r in [('cream','d6d2bf',.16,.42),('paint','bdbcb3',.24,.39),('al','bdbbb6',.83,.37),('inox','e2e0da',.91,.25),('black','25252b',.08,.41),('slot','101014',.05,.53),('teal','00755f',.1,.33),('red','bc1425',.1,.3),('green','62a548',.08,.39),('pcb','275237',.18,.45),('blue','0085cd',.12,.32),('wire','183978',.08,.37),('silver','8e9294',.22,.4),('amber','e1b23d',.12,.4),('ivory','e1d9ab',0,.33),('rubber','17171c',0,.49),('zinc','ac9e80',.76,.4),('cyan','d2eceb',0,.13),('lamp','beff34',0,.21),('hot','ff2505',0,.23),('glass','a5babb',0,.21)]:
 mat(key,h,m,r)
for key in ['cyan','glass']:
 a=M[key].node_tree.nodes.get('Principled BSDF').inputs;a['Transmission Weight'].default_value=.94;a['IOR'].default_value=1.12 if key=='cyan' else 1.47
for key in ['hot','lamp']:
 a=M[key].node_tree.nodes.get('Principled BSDF').inputs;a['Emission Color'].default_value=a['Base Color'].default_value;a['Emission Strength'].default_value=3
os.makedirs('labels',exist_ok=True);os.makedirs('Renders',exist_ok=True)
def label(t,x,y,z,w,h,top=False,bg='e0dac6',fg='2a3740'):
 key=(t,w,h,bg,fg)
 if key not in decals:
  n='Print%03d'%len(decals);sz=max(200,min(2048,len(t)*54))
  im=Image.new('RGB',(sz,round(sz*h/w)),'#'+bg);g=ImageDraw.Draw(im)
  font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',int(min(im.height*.79,sz*1.43/len(t))))
  g.text((sz/2,im.height/2),t,font=font,fill='#'+fg,anchor='mm')
  f=os.path.abspath('labels/'+n+'.png');im.save(f)
  mat(n,'ffffff');nt=M[n].node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(f);tex.image.pack();nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
  me=b.data.meshes.new(n);me.from_pydata([v((i*w/2,0,j*h/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,1,2,3)])
  uv=me.uv_layers.new()
  for a,u in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):a.uv=u
  me.materials.append(M[n]);decals[key]=me
 o=obj(t,(x,y,z),decals[key])
 if top:o.rotation_euler.x=-pi/2
 return o
decals={}
def ring(n,x,y,z,od,id,h,c='inox',axis='Z',steps=48):
 key=('ring',od,id,h,c,steps)
 if key not in cache:
  pts=[];faces=[]
  for i in range(steps):
   t=i*2*pi/steps
   for j,(r,d) in enumerate([(od,-h),(od,h),(id,h),(id,-h)]):
    pts.append(v((r*cos(t)/2,r*sin(t)/2,d/2)))
    a=i*4+j;u=i*4+(j+1)%4;faces.append((a,(a+4)%(4*steps),(u+4)%(4*steps),u))
  me=b.data.meshes.new(n);me.from_pydata(pts,[],faces);me.materials.append(M[c]);cache[key]=me
  for f in me.polygons:f.use_smooth=f.index%2==0
 o=obj(n,(x,y,z),cache[key])
 if axis=='Y':o.rotation_euler.x=pi/2
 if axis=='X':o.rotation_euler.y=pi/2
 return o
def screw(x,y,z,d=6,front=False):
 ax='Y' if front else 'Z'
 C('Pan head',x,y,z,d,1.8,'inox',ax,16)
 o=B('Drive',(x,y-1 if front else y,z if front else z+1),(d*.66,.22 if front else .8,.8 if front else .22),'slot',.05)
 o.rotation_euler[1 if front else 2]=random.random()*pi
def post(x,y,h):
 B('Profile',(x,y,h/2),(30,30,h),'al',1.5)
 for s in [-1,1]:
  B('Channel',(x+15*s,y,h/2),(.3,6,h),'slot')
  B('Channel',(x,y+15*s,h/2),(6,.3,h),'slot')
  for u in [-1,1]:
   B('Shoulder',(x+u*5,y+s*15.25,h/2),(3,.7,h))
   B('Shoulder',(x+s*15.25,y+u*5,h/2),(.7,3,h))
 B('Plug',(x,y,h+2),(31,31,4),'black')
 C('Flange',x,y,4,68,8,'al')
 for t in [0,pi,pi/2,-pi/2]:bolt(x+26*cos(t),y+26*sin(t),8)
def puck(x,y,z,c):
 global P
 old=P;P=obj('Workpiece '+c,(x,y,z));h=22.5 if c=='black' else 25
 C('Base',0,0,3,40,6,c)
 ring('Outer wall',0,0,(h+6)/2,40,35,h-6,c)
 ring('Recess',0,0,(h+6)/2,23,18,h-6,c)
 for i in range(3):
  a=i*2*pi/3;B('Web',(14*cos(a),14*sin(a),h/2),(8,1,h-3),c).rotation_euler.z=a
 P=old
def fitting(x,y,z,ax='Z'):
 C('Hex',x,y,z,12,9,'zinc',ax,6)
 dx,dy,dz={'X':(1,0,0),'Y':(0,-1,0),'Z':(0,0,1)}[ax]
 for j,c,d,h in [(6,'black',10,5),(9,'blue',9,2)]:C('Push fit',x+j*dx,y+j*dy,z+j*dz,d,h,c,ax)
def duct(y):
 B('Trunking',(0,y,4),(345,32,8),'silver')
 for side in [-14,14]:
  for x in range(-168,170,9):B('Finger',(x,y+side,20),(5.7,2,28),'paint',.3)
 B('Cover',(0,y,36),(348,34,5),'paint',.65)
def plc(j):
 for s in [-1,1]:
  B('Panel rail',(s*158,-112,-270),(12,24,251),'zinc')
  for z in [-160,-380]:screw(s*157,-126,z,8,True)
 for x in [-150,150]:
  B('Side channel',(x,-132,-300),(20,19,106),'paint')
 B('Equipment panel',(0,-112,-270),(320,5,243),'al')
 for z in [-191,-296]:B('Top hat rail',(0,-121,z),(307,12,35),'zinc')
 for z in [-233,-372]:
  B('Wireway',(0,-148,z),(314,49,33),'silver')
  for i in range(35):B('Slit',(-152+9*i,-147,z+16.6),(4,33,1),'slot')
 for i in range(15):
  x=-112+8*i;B('Feed through',(x,-143,-190),(7.8,38,43),'paint')
  for z in [-199,-181]:C('Clamp',x,-163,z,5,2,'black','Y',12)
  label(str(i+1),x,-163,-190,7,7)
  hose([(x,-149,-211),(x+3,-155,-222),(x,-150,-232)],'wire',1)
 for i in range(3):B('PE',(24+i*12,-142,-191),(11,41,42),'green')
 plcbody(j)
 for i in range(2):
  x=-131+i*15
  B('Harness clip',(x,-180,-246),(12,69,12),'cream')
 B('PSU',(37,78,-591),(204,248,125),'black',4)
 B('PSU face',(37,-47,-591),(196,4,114),'cream')
 label('24 V DC    4.5 A',37,-50,-557,89,13)
 for i,c in enumerate(['black','red','blue']):
  x=-24+i*61;C('Socket',x,-57,-593,20,17,c,'Y')
  if i==0:continue
  hose([(x,-66,-593),(x+11,-93,-618),(x+15,-154-j*12,-636),(4-i*9,-194-j*15,-638),(-91+i*8,-211-j*16,-629),(-111+i*9,-211-j*13,-602),(-141+i*16,-149,-372)],c,3)
 for k in range(3):
  hose([(137,-128,-379),(124,-103,-435),(143+j*4,-90,-521),(127+k*5,-115,-613),(103,-151-k*16,-634+k*4),(15,-219-k*25+j*14,-636+k*3),(-85,-196-k*18,-633+k*3),(-125-k*5,-151,-618),(-127,-103,-543+j*21),(-97+k*13,-142,-376)],['rubber','silver','rubber'][k],3.2)

 B('Switch',(-23,-65,-593),(13,5,11),'hot')
 for x in [-155,155]:
  for z in [-125,-480,-620]:screw(x,-110,z,8,True)
 for i in range(2):hose([(-106+17*i,-208,-44),(-125+18*i,-205,-119),(-124+13*i,-218,-328),(-107+i*16,-191,-444),(-63+i*15,-75,-476),(41,-46,-481),(72,-20,-456),(117,-94,-374)],'silver',5)
mat('charcoal','454548',.22,.43)
def photo(n,src,x,y,z,w,h,pix,top=False):
 key=(n,src)
 if key not in decals:
  img=b.data.images.load(os.path.abspath('../../operating_manual/assets/photo_'+src+'.png'),check_existing=True);img.pack()
  mat(n,'ffffff',.075,.43);nt=M[n].node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img;nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
  me=b.data.meshes.new(n);me.from_pydata([v((i*w/2,0,j*h/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,1,2,3)])
  uv=me.uv_layers.new()
  for d,(u,t) in zip(uv.data,pix):d.uv=(u/580,1-t/326)
  me.materials.append(M[n]);decals[key]=me
 o=obj(n,(x,y,z),decals[key])
 if top:o.rotation_euler.x=-pi/2
def plcbody(j):
 if j<2:
  if 'fx' not in cache:
   import trimesh
   mesh=trimesh.load('references/fx.stl')
   me=b.data.meshes.new('FX3U-32M Mitsubishi STEP')
   me.from_pydata([(x*.001,-z*.001,y*.001) for x,y,z in mesh.vertices],[],mesh.faces.tolist());me.update()
   me.materials.append(M['charcoal']);cache['fx']=me
  obj('PLC FX3U-32M CAD',(0,-123,-304),cache['fx'])
  B('Interface trim',(0,-209.2,-304),(149,2,56),'charcoal',1)
  photo('FX3U installed front','fx3u_closeup',0,-210.4,-304,149,55,[(58,224),(414,250),(437,105),(51,85)])
  ring('DIN socket',-45,-211.5,-307,14,10,3,'rubber','Y')
  C('Port',-45,-212,-307,10,1,'black','Y')
  for l in range(8):C('Signal pin',-45+3.6*cos(l*pi/4),-212.8,-307+3.6*sin(l*pi/4),1.1,1,'zinc','Y',10)
  label('RUN',-32,-211,-294,9,3,False,'242222','d1b964')
  B('Slide switch',(-46,-211.5,-294),(7,2.8,3),'rubber')
  for i in range(8):
   for s in [1,-1]:
    C('IO status',21+i*3.3,-211,-306+s*6,1.25,.5,'hot' if (i+j*2+2*s)%5 in (1,2) else 'slot','Y',10)
  for l in [0,1]:C('Ready',13.5,-211,-295-5*l,1.3,.5,'lamp','Y',12)
  w=150
 else:
  w=145
  B('PLC Delta ES2',(0,-153.75,-304),(145,61.5,90),'charcoal',2)
  B('Delta front',(0,-192,-304),(144,15,57),'black')
  for x in [-56,60]:B('End clip',(x,-159,-304),(6,50,99),'charcoal')
  label('DELTA',-48,-200,-287,30,9,False,'25252b','f6f6f6')
  label('DVP32ES200T',41,-200,-322,48,7,False,'25252b','f6f6f6')
  B('Blue stripe',(0,-200,-293),(142,.4,1.4),'blue')
  for i in range(16):
   for s in [-1,1]:
    C('Status',-14+4*i,-201,-304+s*5,1.8,1,'hot' if (i+s)%5==1 else 'slot','Y',10)
  for z in [-298,-311]:ring('Comm',-46,-201,z,11,7,4,'silver','Y')
 for s in [-1,1]:
  z=-304+36*s
  B('Terminal comb',(0,-206,z),(w-4,8,15),'black',.4)
  for i in range(24):
   x=(i-11.5)*(w-11)/23
   B('Clamp shield',(x-2.7,-210,z),(.55,6,12),'charcoal')
   screw(x,-211,z,4.3,True)
   hose([(x,-197,z),(x,-197,z+s*10),(x+random.uniform(-2.5,2.5),-193,z+17*s),(x+2,-149,-372 if s<0 else -233)],['wire','rubber','red','rubber'][i%4],1.15)
   C('Wire end',x,-197,z+s*11,3.5,8,'amber' if i%3 else 'white','Z',12)
  if j<2:photo('Input strip' if s>0 else 'Output strip','fx3u_closeup',0,-210.7,-304+s*26,148,4.1,[(53,92),(439,113),(440,95),(51,70)] if s>0 else [(57,230),(418,254),(418,238),(57,219)])
def face():
 B('Enclosure',(0,-325,-101),(333,55,143),'cream',3)
 B('Back gasket',(0,-353,-101),(329,2,139),'rubber')
 B('Console',(0,-356,-101),(327,7,138),'cream',1)
 photo('Festo lab panel','console_panel',0,-359.7,-101,326,137,[(37,257),(509,253),(515,56),(34,46)])
 for x in [-147,147]:
  for i in range(5):
   z=-54-i*19.8;c='black' if i!=4 else 'blue'
   C('Banana socket',x,-362,z,13,4,c,'Y')
   ring('Jack lip',x,-365,z,10,6,2.8,c,'Y')
   ring('Contact',x,-364.5,z,6,4,1,'zinc','Y')
   C('Opening',x,-365,z,4,.7,'slot','Y')
  B('Header',(x,-361,-153),(17,2,7),'slot')
  for t in range(7):
   for u in [-1,1]:C('I/O pin',x-6+t*2,-362.3,-153+u*1.5,.72,.8,'zinc','Y',8)
 for x in [-156,-121,-47,-30,122,155]:
  for z in [-36,-166]:
   ring('Bezel',x,-361,z,7,4,1.6,'zinc','Y',20)
   screw(x,-362,z,4.8,True)
 for x in [-38,129,-130]:B('Panel seam',(x,-359.9,-101),(.52,.3,135),'silver')
 for i in range(6):
  x=-101+i%2*36;z=-67-i//2*32
  if i==3:
   B('Selector',(x,-362,z),(22,4,22),'silver',2)
   C('Cylinder',x,-365,z,16,6,'inox','Y')
   C('Lock',x,-369,z,12,4,'zinc','Y')
   B('Key',(x,-378,z),(2.5,19,6),'inox');ring('Key bow',x,-393,z,17,12,2,'zinc','X').rotation_euler.z=.6
  else:
   B('Membrane',(x,-360.4,z),(23,1.3,22),['teal','red','silver','black','paint','paint'][i],2.2)
   if i<3:C('Witness',x-8,-361.3,z+8,2,.5,'slot','Y',12)


def terminals(j):
 global offset
 B('DIN rail',(0,-246,7),(341,35,11),'zinc')
 dx=[39,-10,-39][j]
 offset=(dx,0,0)
 for i in range(6):
  x=-89+i*9
  hose([(x,-213,43),(x-12,-185,41),(x+random.uniform(-25,25),-166,19),(x-16,-145,18)],'wire' if i%3 else 'rubber',1.15)
  B('Cable flag',(x-6,-196,44),(7,15,3),'ivory')
  label('X'+str(i+1),x-6,-196,45.6,7,5,True).rotation_euler.z=pi/2

 B('XMA2',(-70,-246,23),(92,93,20),'pcb')
 B('Socket shell',(-103,-246,40),(23,53,18),'zinc')
 for y in [-268,-224]:screw(-103,y,50)
 hose([(-103,-246,49),(-109,-239,82),(-132-dx,-218,80),(-139-dx,-192,39),(-139-dx,-192,2)],'silver',5)
 label('XMA2',-102,-282,33.3,24,9,True)
 for j0,y in enumerate([-275,-260,-232,-217]):
  B('Terminal',(-61,y,41),(65,11,17),'green')
  for i in range(8):
   x=-89+8*i;C('Clamp',x,y,50,5,1,'slot','Z',12);screw(x,y,50.5,3.5)
   if j0 in [0,3]:
    s=1 if j0 else -1
    hose([(x,y+4*s,42),(x+random.uniform(-3,3),y+11*s,42),(x+random.uniform(-4,4),y+24*s,21),(x+(10 if s>0 else -10),y+39*s,14)],['wire','rubber','silver'][i%3],1)
    if i%3==1:B('Wire marker',(x,y+11*s,42),(5,10,4),'ivory')
   if j0==1:B('Indicator',(x,-246,34),(4,7,2),'lamp' if i in [1,5] else 'gold')
 offset=(0,0,0)
 for x in [-158,158]:
  B('Optical sensor',(x,-293,18),(28,22,31),'silver')
  label('P_IN' if x<0 else 'P_OUT',x,-293,34,24,11,True)
  C('Lens',x,-305,19,9,4,'black','Y')
  hose([(x,-282,15),(x-8,-258,16),(x,-233,19),(x,-171,21)],'rubber',2)
 offset=(dx,0,0)
 for i in range(10):
  x=-91+i*6.6
  B('Legend',(x,-238,35),(5,6,2),'ivory')
  label(str(i),x,-238,36.1,4,4,True)
 offset=(0,0,0)
 if j<2:
  x=90 if not j else 110
  B('CPV10',(x,-246,39),(64,74,54),'al')
  for i in range(3):
   u=x-13+i*13
   B('Valve slice',(u,-247,54),(12.5,76,31),'black')
   for y in [-269,-232]:
    B('Override',(u,y,71),(11,12,4),'blue');screw(u,y,73,4)
   for s in [-1,1]:
    y=-246+40*s;C('Plug',u,y,44,10,9,'gold','Y')
    hose([(u,y,44),(u+2,y+s*14,42),(u-7,y+s*28,18),(u-5,y+s*38,15)],'ivory',2.1)
  B('CPV inlet',(x+29,-203,46),(19,17,36),'black')
  fitting(x+29,-204,68)
  hose([(x+29,-204,78),(x+27,-176,100),(x+9,-143,68),(x+12,-72,12),(133,85,11),(136,186-44*j,26),(137+j*13,210-44*j,111)],'rubber',3)
  if j:B('Controller',(14,-244,41),(58,75,40),'black');label('FESTO',14,-263,62,38,9,True,'222226','cfcfcf')
 else:
  for i in range(11):
   x=-7+i*7;B('Terminal block',(x,-245,29),(6.7,49,35),'cream')
   for s in [-1,1]:
    C('Clamp',x,-245+12*s,47,5,2,'slot')
    hose([(x,-245+s*22,31),(x-2,-245+s*40,23),(x+6,-245+s*75,15)],'wire',1)
  for i in range(5):
   x=78+16*i;B('MY2N base',(x,-245,21),(15,70,27),'black')
   B('Coil',(x,-245,46),(12,23,25),'gold')
   B('Relay cover',(x,-245,46),(15,31,32),'glass')
   for s in [-1,1]:
    B('Clamp',(x,-245+s*28,36),(15,13,10),'cream')
    for u in [-3,3]:screw(x+u,-245+s*28,41,4)
    hose([(x,-245+s*32,31),(x-7,-245+s*49,10),(x,-245+s*73,14)],'wire',1)
def regulator():
 x,y=102,236
 B('FRL foot',(x,y,4),(69,109,8))
 for u in [-22,22]:bolt(x+u,y-42,8)
 C('Bowl',x,y,51,35,90,'silver');B('FRL',(x,y,111),(84,49,44),'black')
 C('Neck',x,y,131,41,21)
 C('Set pressure',x,y,163,34,48,'blue')
 for i in range(24):C('Knurl',x+17*cos(i*pi/12),y+17*sin(i*pi/12),163,2,42,'blue','Z',8)
 C('Gauge',x,y-37,109,46,31,'inox','Y');C('Face',x,y-54,109,43,4,'cream','Y')
 ring('Bezel',x,y-56,109,46,41,5,'inox','Y')
 for a,t in enumerate(['0','2','4','6','8','10']):
  ang=pi*1.25-a*pi*.3
  label(t,x+12*cos(ang),y-56.5,109+12*sin(ang),5,4)
 for i in range(31):
  a=pi*1.25-i*pi/20
  B('Graduation',(x+17*cos(a),y-56.4,109+17*sin(a)),(4 if not i%5 else 2,.4,.55),'black').rotation_euler.y=-a
 hose([(x+3,y-57,106),(x-10,y-57,119)],'rubber',.65)
 C('Shutoff',x+32,y-32,108,18,18,'red','Y')
 hose([(x-42,y,111),(x-81,y+20,92),(-34,287,13),(-123,267,12),(-151,136,11),(-152,-116,10),(-107,-158,11)],'rubber',4)
roots=[]
for j,name in enumerate(['DISTRIBUTING','TESTING','PROCESSING']):
 P=None
 P=obj(name,((j-1)*350,0,775));roots.append(P)
 B('Cabinet back',(0,342,-338),(346,14,624),'cream')
 for s in [-1,1]:
  B('Side panel',(s*168,0,-339),(12,698,628),'cream')
  for y in [-305,305]:
   x=s*138
   C('Pivot',x,y,-681,36,38);C('Wheel',x,y,-738,74,32,'rubber','X')
   C('Wheel hub',x,y,-738,44,34,'silver','X');C('Spindle',x,y,-738,16,48,'zinc','X')
   for u in [-19,19]:B('Yoke',(x+u,y,-717),(4,34,49),'inox')
 for x in [-162,162]:
  for z in [-47,-157]:screw(x,-360,z,5,True)
 B('Lower tray',(0,0,-656),(348,700,16),'cream')
 core=B('Profile core',(0,0,-17),(350,700,16),'al')
 for i in range(14):
  y=-325+i*50
  B('Profile plate',(0,y,-4.75),(350,42,9.5),'al',.65)
  for u in [-1,1]:B('Edge lip',(0,y+u*20,-.1),(350,1,.5),'inox')
  if i<13:B('T slot',(0,y+25,-9),(350,7,1),'slot')
 for i in range(16):
  y=-268+random.uniform(-25,25)
  x=random.uniform(-162,154)
  B('Wear',(x,y,.18),(random.uniform(1,8),.13,.06),'silver',0).rotation_euler.z=random.uniform(-.13,.13)
 C('Gland shadow',-139,-192,-25,57,1,'slot')
 tool=C('Construction',-139,-192,-10,58,50,'rubber','Z',64)
 for u in list(S.objects):
  if u.parent!=P or u.type!='MESH' or u.name.split('.')[0] not in ['Profile core','Profile plate','T slot','Edge lip']:continue
  if u!=core and abs(u.location.y+.192)>.058:continue
  mod=u.modifiers.new('Cable opening','BOOLEAN');mod.operation='DIFFERENCE';mod.object=tool
 tool.hide_render=True;tool.hide_viewport=True;tool.hide_set(True)
 ring('Grommet',-139,-192,4,61,47,8,'rubber')
 B('Front edge',(0,-350,-14),(348,8,19),'al')
 label(name,95,-192,.6,72,11,True)
 label('FESTO',96,325,.7,60,13,True,'bcbcb9','125484')
 face();plc(j);terminals(j)
 duct(-331);duct(-148)
 if j<2:
  offset=((-8,-26,0) if j==0 else (5,-70,0))
  regulator()
  offset=(0,0,0)
 print(name,len(S.objects),flush=True)

P=roots[0]
for i in range(2):
 x=13+84*i
 B('Adjuster',(x,74,95),(13,22,24),'zinc')
 C('Stop screw',x,68,94,8,40,'inox','Y')
 for j1 in range(7):C('Thread',x,49+j1*1.15,94,9,.7,'zinc','Y',16)
 C('Lock nut',x,60,94,13,6,'zinc','Y',6)
B('Magazine base',(-110,112,13),(69,221,24),'black',3)
for x in [-125,-95]:B('Slide',(x,98,41),(16,187,10),'black')
for s in [-1,1]:
 B('Channel wall',(-110+s*25,104,55),(7,184,22),'black')
 for y in [28,176]:screw(-110+s*25,y,67,5)
 B('Angle bracket',(-110+s*31,57,32),(4,46,46),'zinc')
 C('Fibre sensor',-110+s*32,40,58,8,15,'inox','X')
 hose([(-110+s*38,40,58),(-110+s*46,34,54),(-110+s*47,-23,15),(-108+s*25,-93,19),(-100,-147,14)],'rubber',1.3)
ring('Feed collar',-110,127,91,61,43,37,'black')
ring('Transparent magazine',-110,127,177,47,43,176,'cyan','Z',80)
ring('Tube rim',-110,127,265,47,43,1,'silver')
for i,col in enumerate(['black','red','inox','red']):puck(-110,127,46+[0,22.5,47.5,72.5][i],col)
puck(-110,40,46,'red')
ring('DSNU 8',-110,228,32,16,8,113,'inox','Y')
for y in [179,279]:
 ring('Cylinder end',-110,y,32,20,8,13,'zinc','Y');fitting(-96,y,32,'X')
 hose([(-86,y,32),(-72,y-4,35),(-52,129,15),(-27,-63,10),(-25,-145,18)],'ivory',2)
old=P;P=joint('Feed',(-110,171,32),'Y',[-87,0]);C('Piston rod',0,35,0,7,110,'inox','Y');B('Feed shoe',(0,-21,11),(11,6,24),'black');P=old
B('DSR base',(55,95,6),(93,97,12),'zinc')
for x in [20,90]:
 for y in [62,126]:bolt(x,y,12)
B('DSR bracket',(55,91,48),(68,9,81),'zinc')
C('DSR 16',55,94,92,72,65,'al','Y')
C('Faceplate',55,62,92,94,7,'zinc','Y')
C('Boss',55,52.5,92,35,12,'inox','Y')
ring('Boss edge',55,49,92,49,39,3,'black','Y')
C('Back disk',55,131,92,66,13,'black','Y')
for a in range(12):
 t=a*pi/6
 B('Knurl',(55+32*cos(t),132,92+32*sin(t)),(6,15,10),'black').rotation_euler.y=-t
for i in range(6):
 a=i*pi/3;screw(55+38*cos(a),57,92+38*sin(a),6,True)
for x in [37,73]:
 fitting(x,126,104)
 hose([(x,126,113),(x-9,148,129),(x-46,178,68),(x-52,84,14),(x-50,-148,21)],'ivory',2.2)
P=joint('Transfer',(55,40,92),'RY',[-90,90])
B('Transfer link',(0,0,81),(23,13,181),'al',2)
for z in [0,49,120,153]:screw(0,-7,z,7,True)
hose([(21,0,165),(39,0,158),(26,-10,111),(22,-16,39),(14,-22,12),(0,-18,0)],'blue',2)
P=joint('Cup orientation',(0,0,165),'RY',[-90,90])
K[P.name].update(follow='negative Transfer angle',basis='virtual leveling aid')
C('Adapter',0,0,0,13,40,'inox','X');C('Stem',0,0,-7,10,12,'zinc')
for i in range(3):C('Vacuum cup',0,0,-13-i*3,11+4*i,4,'rubber')
P=old
for x in [34,76]:B('Stop mount',(x,126,110),(5,27,46),'zinc')
B('Microswitch plate',(55,138,134),(88,21,5),'zinc')
for x in [23,87]:
 B('End switch',(x,135,146),(23,23,19),'black')
 C('Plunger',x,122,147,6,9,'inox','Y')
 screw(x,135,156)
 hose([(x,146,146),(x-4,167,129),(x-43,192,48),(x-41,90,11),(-55,-145,12)],'rubber',1.6)
for x in [-110,55]:
 B('Limit',(x,-24,14),(31,20,24),'silver');label('1B1' if x<0 else '2B1',x,-24,26.5,24,10,True)
 hose([(x,-33,15),(x-12,-57,26),(x+6,-120,9),(x,-148,12)],'rubber',2)
offset=(39,0,0)
B('Vacuum generator',(-7,-247,53),(22,66,47),'black')
fitting(-7,-212,60)
hose([(-7,-212,69),(-13,-174,82),(-17,-93,30),(13,-9,30),(37,28,65),(55,22,92)],'ivory',2.1)
offset=(0,0,0)
for i in range(2):
 x=-39+i*10
 B('Wire clamp',(x,-101,5),(7,9,10),'zinc')
 screw(x,-101,10,4)
P=roots[1]
post(-115,130,365)
for x in [-150,-92]:
 C('Guide shaft',x,88,155,11,293)
 for z in [13,305]:C('Guide nut',x,88,z,17,12,'zinc','Z',6)
B('Top bridge',(-120,89,296),(85,61,8))
B('Foot',(-119,71,6),(87,60,12))
ring('Lift cylinder',-122,88,154,21,11,285)
for z in [225,283]:
 ring('End gland',-122,88,z,25,11,15,'al')
 fitting(-106,88,z,'X')
 hose([(-96,88,z),(-83,95,z+6),(-77,94,z-38),(-82,88,46),(-62,59,18),(-44,-149,13)],'blue',2)
for z in [139,267]:
 B('Reed switch',(-139,111,z),(9,16,22),'black')
 hose([(-139,111,z),(-142,72,z+24),(-159,105,z+15),(-158,122,22),(-63,147,12),(-23,-144,14)],'rubber',1.5)
old=P;P=joint('Lift',(-130,40,46),'Z',[0,169])
B('Retainer',(0,0,-6),(44,47,12),'zinc')
B('Carriage',(0,26,-9),(42,7,22),'al')
B('Traverse',(9,34,-18),(66,5,7),'al')
B('Yoke plate',(8,31,-18),(18,10,5),'al')
ring('Rodless shuttle',8,48,-18,28,22,22,'al')
for x in [-20,38]:
 ring('Bushing',x,48,-18,18,12,15,'zinc')
 B('Ear',(x,38,-18),(10,7.4,5),'al')
B('Back stop',(0,24,9),(41,4,18),'black')
P=old
B('Measuring bracket',(-125,76,338),(41,102,8),'zinc')
ring('Measuring sensor',-130,40,332,24,9,65,'inox')
for z in [328,347]:ring('Nut',-130,40,z,31,10,7,'zinc','Z',6)
hose([(-130,40,362),(-150,23,374),(-163,67,352),(-156,102,233),(-140,136,22),(-45,-145,13)],'rubber',2)
P=joint('Feeler',(-130,40,240),'Z',[0,15])
C('Probe',0,0,33,7,66);C('Tip',0,0,2,17,4,'black');P=old
B('Pneumatic block',(-91,112,172),(31,25,45),'al')
for x in [-162,-98]:
 B('Sensor flag',(x,31,34),(4,39,58),'al');B('Sensor foot',(x,31,3),(16,47,6),'zinc');screw(x+5,12,6)
 C('Recognition',x,35,58,15,15,'blue','X')
 hose([(x,35,58),(x,1,71),(x+15,-26,42),(x+24,-47,17),(x+30,-150,15)],'rubber',1.7)
B('Eject rail support',(-165,56,258),(10,111,7),'zinc')
B('Eject rail tie',(-141,109,258),(57,10,7),'zinc')
B('Slide actuator',(-118,5,248),(109,14,13),'al')
P=joint('Eject',(-155,40,227),'X',[0,65]);B('Paddle',(0,0,0),(6,38,21),'black');B('Link',(0,-25,11.5),(7,21,4.8),'al');B('Runner',(0,-35,11.75),(10,7,5.5),'zinc');B('Riser',(0,-17,10),(6,4,5),'al');P=old
def ramp(n,start,end,c):
 global P
 old=P;P=obj(n,start);delta=Vector(end)-Vector(start);l=delta.length;P.rotation_euler=delta.to_track_quat('X','Z').to_euler()
 B('Bed',(l/2,0,-4),(l,55,8),c)
 for s in [-1,1]:
  B('Lip',(l/2,s*26,8),(l,4,17),c)
  for i in [5,l-5]:screw(i,s*26,17,4)
 if n=='Air slide':
  for i in range(12,int(l),11):C('Air jet',i,0,0,1.4,.3,'slot','Z',8)
  B('Air channel',(l/2,0,-11),(l-28,18,8),'al')
  C('Air fitting',45,0,-20,10,12,'zinc')
 else:
  for i in range(5):puck(35+i*42,0,.2,'black')
  B('Stop',(l-4,0,8),(6,50,16),'white')
 P=old
ramp('Air slide',(-103,40,215),(164,18,118),'al')
ramp('Reject',(-103,40,46),(121,40,21),'white')
post(79,-44,130)
B('Bracket',(79,-8,131),(27,90,9),'zinc');B('Saddle',(79,25,137),(20,18,10),'al')
hose([(-67,40,181),(-68,28,139),(-44,69,57),(-12,108,21),(25,-150,11)],'ivory',2)
for x in [-72,93]:
 z=46-(x+103)*25/224-8
 B('Chute standoff',(x,40,z/2),(24,32,z),'zinc')
 B('Mounting foot',(x,40,3),(29,65,6),'al')
 for y in [14,66]:screw(x,y,6.4)
for i in range(3):
 hose([(-107+i*6,15,29),(-104+i*6,-47,16),(-47,-96,14+5*i),(68,-108,13+5*i),(105+i*6,-148,42),(96+i*12,-189,59),(97+i*13,-206,44)],'ivory',2)
# Articulated cable carrier with two cheek plates on every link
def chain(t):
 if t<110:return (-54,50+t,0)
 if t<110+pi*33:
  a=(t-110)/33;return (-87+33*cos(a),160+33*sin(a),a)
 return (-120,160-(t-110-pi*33),pi)
for i in range(17):
 y,z,a=chain(i*17)
 for x in [-102,-72]:
  B('Chain plate',(x,y,z),(5,19,22),'black',2).rotation_euler.x=a
  C('Hinge',x,y,z,16,6,'rubber','X',16);C('Rivet',x,y,z,7,7,'black','X',12)
 B('Bridge',(-87,y-7*cos(a),z-7*sin(a)),(30,4,7),'rubber').rotation_euler.x=a
for i,c in enumerate(['ivory','rubber','blue','silver']):
 hose([(-119,45,32)]+[(-97+i*6,*chain(t)[:2]) for t in range(0,273,17)]+[(-83+i*6,-134,24),(-69+i*6,-171,12)],c,2.2)

B('Chain base',(-87,-120,49),(39,22,92),'zinc')
B('Anchor',(-87,-54,28),(37,26,52),'al')
for i in range(1):
 x=-69+i*13
 B('Stop angle',(x,40,194),(8,63,8),'al');B('Side bracket',(x,10,200),(9,4,21),'zinc');B('Side bracket',(x,70,200),(9,4,21),'zinc')
 C('Bumper',x,40,204,11,62,'blue','Y')
 fitting(x,11,199,'Y')
 hose([(x,1,199),(x+8,-21,147),(x+15,-29,74),(x+38,-75,33),(-15,-136,14)],'ivory',1.8)
# Retaining clips and flexible line connectors

B('Valve bracket',(-87,-85,17),(21,28,31),'al')
for i in range(3):
 C('Union',-105+i*6,-46,15,8,16,'white','Y')
 hose([(-105+i*6,-48,15),(-102+i*6,-67,22),(-95+i*6,-84,22)],'ivory',2.15)
B('Terminal strip',(61,-245,36),(30,48,23),'green')
for i in range(4):
 for s in [-1,1]:
  screw(50+7*i,-245+s*16,48,4)
  hose([(50+7*i,-245+22*s,35),(52+6*i,-245+36*s,26),(41+i*7,-245+69*s,13)],'wire',1.1)
P=obj('Processing datum',(0,-22,0),parent=roots[2])
C('Gear head',0,40,47,102,94,'black')
C('Hub base',0,40,97,91,20,'al')
C('Motor',68,-11,48,59,111,'al','X')
C('Cover',126,-11,48,57,12,'black','X')
hose([(131,-11,48),(146,-31,38),(124,-67,9),(43,-124,14),(43,-145,11)],'silver',3)
old=P;P=joint('Index',(0,40,114),'RZ',[-60,0])
# Continuous six-spoke milled plate with open recesses
def star():
 pts=[]
 for i in range(6):
  a=i*pi/3
  q=[(86,-46),(91,-40),(98,-38),(172,-38),(177,-36),(180,-31),(180,-17),(175,-15)]
  q+=[(156+23*cos(t),23*sin(t)) for t in np.linspace(-.71,-2*pi+.71,44)]
  q+=[(175,15),(180,17),(180,31),(177,36),(172,38),(98,38),(91,40),(86,46)]
  pts.extend([(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)) for x,y in q])
 n=len(pts);me=b.data.meshes.new('Index plate')
 me.from_pydata([v((x,y,z)) for z in [-4,4] for x,y in pts],[],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
 me.materials.append(M['al']);cache['star']=me
 o=obj('Rotary platter',(0,0,0),me);mod=o.modifiers.new('Machined edge','BEVEL');mod.width=.0007;mod.segments=3
star()
for i in range(6):
 a=i*pi/3;x,y=156*cos(a),156*sin(a)
 B('Seat support',(x,y,-7),(46,49,6),'al',3).rotation_euler.z=a
 ring('Seat liner',x,y,0,45,22,8,'paint')
 C('Optical aperture',x,y,-3.8,21,.5,'slot')
 screw(112*cos(a),112*sin(a),4.5,5)
 screw(26*cos(a),26*sin(a),4.6,8)
 if i==1:puck(x,y,4,'red')
C('Spindle cap',0,0,4,22,2,'silver')
C('Route witness',-122,0,4.5,4,1,'black')
P=old
for s in [-1,1]:
 post(151*s,201,240)
 B('Guide bracket',(133*s,202,172),(41,17,9),'zinc')
 B('Switch',(119*s,202,164),(20,15,11),'black')
 hose([(119*s,202,164),(132*s,170,151),(145*s,174,95),(154*s,155,22),(150*s,69,10),(143*s,-121,12),(92*s,-143,12)],'silver',2)
post(37,248,338)
B('Z axis',(37,238,223),(53,17,200),'al')
for x in [20,54]:C('Linear guide',x,225,235,9,193)
C('Lead screw',37,225,233,10,193)
for i in range(32):C('Thread',37,225,138+i*5,11,1.6,'zinc','Z',16)
C('Drive',37,279,285,42,74,'al','Y')
B('Mount',(37,248,336),(63,57,5),'zinc')
for x in [20,54]:
 for y in [226,266]:screw(x,y,340)
P=joint('Drill',(78,175.1,224),'Z',[-44,0])
B('Drill carriage',(-22,14,12),(80,41,32),'al')
B('Guide shoe',(-41,36,12),(44,5,29),'zinc')
B('Drive bracket',(-41,39,12),(42,3,26),'al')
B('Drill body',(0,0,66),(43,46,105),'navy',5)
B('Motor cap',(0,0,119),(46,47,13),'black',4)
for x in [-11,0,11]:
 for y in [-13,-5,3,11]:C('Vent',x,y,126,4,1,'slot','Z',12)
C('Collar',0,0,8,33,26,'black')
P=joint('Tool spin',(0,0,-9),'RZ',[0,360]);C('Chuck',0,0,-6,23,20,'inox');C('Collet',0,0,-19,15,10,'zinc','Z',6)
C('Drill bit',0,0,-34,6,24,'inox')
for a in [0,pi]:hose([(3*cos(i*.45+a),3*sin(i*.45+a),-24-i) for i in range(22)],'black',.55)
P=old
hose([(78,194,327),(70,214,351),(43,251,346),(13,247,238),(-8,254,55),(-105,184,14),(-124,-146,16)],'silver',3)
post(-103,226,197)
B('Arm',(-91,206,187),(39,43,12),'zinc')
ring('Test solenoid',-78,175,219,34,10,60,'al');C('Cap',-78,175,256,23,16,'inox')
for x in [-139,142]:
 B('Footplate',(x,118,4),(53,35,8),'zinc')
 for y in [108,128]:screw(x+16,y,8.7)
 C('Table brace',x,118,50,21,86,'al')
 C('Runner',x,118,97,25,10,'black')
P=joint('Check',(-78,175.1,164),'Z',[-34,0]);C('Pin',0,0,11,8,39);C('Gauge',0,0,-8,14,8,'black');P=old
hose([(-78,175,259),(-84,179,283),(-131,188,270),(-126,184,50),(-134,37,19),(-123,-147,14)],'silver',3)
post(161,-102,144)
B('Mount',(147,-97,151),(49,44,7),'zinc')
C('Solenoid',134,-95,170,36,37,'black')
C('Cap',134,-95,191,34,6,'al')
C('Rotary output',134,-95,144,11,23,'inox')
P=joint('Reject arm',(134,-95,132),'RZ',[-93,0]);B('Sweeper',(-22,-20,0),(60,9,9),'al').rotation_euler.z=.738;C('Roller',-44,-40,0,14,17,'black');P=old
hose([(134,-95,193),(158,-58,204),(163,-34,128),(161,-67,29),(104,-149,16)],'silver',3)
# Mechatronic equipment on station 3, local to the translated carrier
# CAD-independent reconstruction from the TU/e open-clamp photo and 648813
B('Clamp base',(80,264,6),(46,78,12),'al')
for x in [64,96]:
 for y in [237,291]:bolt(x,y,12)
B('Clamp column',(78,267,66),(24,22,114),'al')
B('Coil support',(78,267,105),(40,30,20),'zinc')
ring('Electric clamp barrel',78,265,130,29,10,61,'inox','Y')
C('Clamp magnet',78,284,130,33,31,'black','Y')
for y in [237,271,295]:ring('Clamp collar',78,y,130,34,11,3,'zinc','Y')
ring('Rod bearing',78,232,130,17,10,10,'zinc','Y',6)
P=joint('Work clamp',(78,215.1,130),'Y',[-16,0])
C('Clamp ram',0,17,0,8,33,'inox','Y')
B('Clamp shoe',(0,0,0),(23,6,12),'al')
B('Pad',(0,-3.5,0),(21,1,11),'rubber')
P=old
B('Sensing bracket',(95,239,122),(6,36,29),'al')
C('Clamp sensor',98,228,131,9,26,'zinc','Y')
C('Sensing tip',98,214,131,8,3,'blue','Y')
for x,y in [(98,241),(78,299)]:
 hose([(x,y,131),(x+18,306,136),(120,315,49),(138,272,14),(118,128,13),(125,-104,11)],'silver',2.25)
for z in [164,286]:
 B('Drill limit switch',(3,210,z),(14,24,20),'black');B('Switch rail',(6,227,z),(16,19,20),'zinc')
 B('Trip lever',(9,191,z),(3,23,4),'zinc')
 C('Limit roller',10,181,z,7,6,'black','X')
 for zz in [-5,5]:screw(1,197,z+zz,4,True)
 hose([(1,220,z),(-10,224,z+8),(-14,208,99),(-8,195,18),(-78,-98,9),(-92,-126,10)],'rubber',1.45)
B('Index pickup foot',(70,-54,6),(28,42,12),'zinc')
C('Inductive switch',70,-54,50,12,78,'inox')
for h in [14,81]:C('Locknut',70,-54,h,19,6,'zinc','Z',6)
C('Probe face',70,-54,90,12,4,'blue')
hose([(70,-54,13),(66,-78,11),(48,-95,12),(35,-130,9)],'rubber',1.8)
for s in [-1,1]:
 for i in range(2):
  y=195+14*i
  screw(150*s,y,240,5)
for i in range(8):
 a=i*pi/4
 C('Motor cooling slot',134+11*cos(a),-95+11*sin(a),194,3,1,'slot','Z',10)


P=None
# Add wear and detail at human viewing distance
for j,P in enumerate(roots):
 for x in [-152,152]:
  for y in [-94,303]:
   B('Slot nut',(x,y-3,1),(16,9,2),'zinc')
   screw(x,y-3,3,6)
 for t in range(13):
  x=random.uniform(-28,95);z=random.uniform(-145,-53)
  B('Scuff',(x,-359.59,z),(random.uniform(.5,7),.08,.16),'paint',0).rotation_euler.y=random.uniform(-.5,.5)
 for i in range(2):
  x=-106+17*i
  B('Cable gland',(x,-205,-45),(17,16,12),'black')
  B('Backplane upper lip',(x,-162,-55),(27,96,5),'al')
 for x in [-129,129]:
  B('Shelf stop',(x,-112,-644),(27,23,7),'zinc');screw(x,-112,-640)

 for i in range(7):
  x=78+i*6
  B('Vent',(x,-49.1,-630),(2,1,17),'slot')
 if j<2:
  x=90 if j==0 else 110
  for i in range(3):
   u=x+i*13-13
   label('1Y'+str(i+1),u,-249,70.2,10,7,True,'202022','dddcc9')
   for s in [-1,1]:screw(u,-245+s*4,70,3)
  offset=((-8,-26,0) if j==0 else (5,-70,0))
  for y in [195,279]:
   for x in [73,131]:
    screw(x,y,8.6)
  for i in range(3):
   x=84+i*14
   B('Valve legend',(x,211,125),(12,1,6),'cream')
 offset=(0,0,0)
 label('24V',37,-50,-578,20,7)
 label('0V',99,-50,-578,19,7)
P=roots[2]
for i in range(5):
 x=78+16*i
 label('K'+str(i+1),x,-245,62.2,12,8,True)
 for u in [-4,4]:
  B('Conductor',(x+u,-245,56),(2,18,6),'gold')
P=b.data.objects['Processing datum']
for x in [-119,119]:
 B('Sensor plate',(x,202,155),(19,11,5),'zinc')
 C('Through beam',x,202,148,8,12,'silver')
 C('Optics',x,202,142,5,2,'hot')
P=roots[1]
for i in range(4):
 B('Switch detail',(3+i*7,-232,62),(4,6,1),'slot')

P=roots[0]
offset=(39,0,0)
for i in range(3):
 x=-14+i*7
 C('Air port',x,-246,80,7,7,'zinc','Z',6)
 C('Plug',x,-246,84,4,2,'slot')
label('VAC',-7,-263,77.2,18,9,True,'25252b','fafafa')
offset=(0,0,0)
# Detail the photographed XMA2, CPV, switches and cabling
for j,P in enumerate(roots):
 for i in range(4):
  x=-104+i*37
  B('Wire marker',(x,-122,13),(12,19,4),'ivory')
  label(['2B1','1B2','B4','1Y2'][i],x,-122,15.3,10,7,True)
  hose([(x-2,-148,13),(x,-130,12),(x+3,-92,8),(x+16,-65,6),(x+19,-26,8),(x+13,10,10),(x+18,46,7),(x+26,114,7)],'wire' if i==2 else 'rubber',1.35)
 for s in [-1,1]:
  x=158*s
  B('B4 bracket',(x,-294,3),(29,33,5),'zinc')
  for dx in [-9,9]:screw(x+dx,-308,6,5)
  for dx in [-9,9]:screw(x+dx,-304.5,19+dx,4.2,True)
  C('Cable nut',x,-280,18,9,9,'zinc','Y',6)
 offset=([39,-10,-39][j],0,0)
 for y in [-275,-260,-232,-217]:
  for i in range(8):
   x=-89+8*i
   B('Terminal cage',(x,y-5.61,41),(5.2,.38,6),'slot')
   B('Wire insert',(x,y-5.84,41),(3.8,.22,3.6),'zinc')
   B('Pitch ridge',(x-3.6,y,49.6),(.44,10,.62),'green')
   if y==-260:label('Q'+str(7-i),x,y-5.95,46,7.4,4)
 for u in [-1,1]:
  B('XMA2 rim',(-70+u*45,-246,34),(2,93,8),'green')
  B('XMA2 rim',(-70,-246+u*45,34),(92,2,8),'green')
  C('D-sub post',-103,-246+u*22,48,8,9,'zinc','Z',6)
  screw(-103,-246+u*22,53,5)
 C('Strain relief',-103,-246,56,15,12,'silver')
 for k in range(4):C('Grip band',-103,-246,52+2*k,16,.75,'zinc')
 for i in range(6):
  x=-86+8*i
  C('Ferrule',x,-284,42,3.1,6,'silver','Y',10)
  hose([(x,-283,42),(x+3,-293,43+i*.7),(x+9,-308,23),(x+16,-330,16)],'rubber' if i%3 else 'wire',1)
 offset=(0,0,0)
 if j<2:
  x=[90,110][j]
  for u in [-1,1]:
   B('Valve end',(x+u*25,-246,55),(9,76,38),'al')
   for dy in [-26,26]:
    screw(x+u*25,-246+dy,74,5)
    C('Bolt',x+u*25,-285,53+dy/2,6,3,'inox','Y')
  for i in range(3):
   u=x+13*i-13
   C('Nut',u,-287,44,11,7,'zinc','Y',6)
   C('Port collet',u,-292,44,8,4,'amber','Y')
   for y in [-262,-230]:
    B('Valve tab',(u,y,73),(10,7,2),'blue')
    C('Manual override',u,y,74.3,3,1,'black')
   B('Pneumatic marker',(u,-298,39),(6,8,5),'ivory')
   label('Y'+str(i),u,-298,41.7,6,5,True)
  offset=((-8,-26,0) if j==0 else (5,-70,0))
  for z in (148,163,178):ring('Cap rib',102,236,z,36.3,33,1.4,'blue')
  for t in range(12):
   a=t*pi/6;B('Knob rib',(102+15*cos(a),236+15*sin(a),187),(5,1,1),'blue').rotation_euler.z=a
  hose([(144,236,111),(153,247,99),(146,280,37),(33,308,12),(-129,310,14),(-152,154,13)],'rubber',3)
  offset=(0,0,0)
 else:
  for i in range(5):
   x=78+16*i
   for t in range(9):C('Winding',x,-245,38+t*1.8,12.5,1.4,'gold')
   for s in [-1,1]:
    y=-245+27*s
    label(str(i*2+(s+1)//2),x,y,42,8,6,True)
    B('Retaining clip',(x,-245+16*s,52),(10,1.5,23),'zinc')
  for i in range(11):
   label(str(i+1),-7+7*i,-245,47,6.7,8,True)
P=roots[0]
for x in [23,87]:
 C('Pivot',x,135,155,12,4,'zinc')
 B('Cam switch',(x,134,147),(22,28,16),'cream')
 label('D413',x,119.5,147,17,8)
 hose([(x,127,151),(x-16,138,166),(x-3,153,157),(x+6,144,151)],'gold',1.1)
for i in range(2):
 x=-52+i*14
 C('Hose T',x,-99,21,8,16,'white','Y')
 C('Push collar',x,-105,21,9,3,'blue','Y')
 hose([(x,-105,21),(x+10,-131,49),(x+51,-185,62),(77+i*13,-208,54)],'ivory',2.1)
 B('Clip',(x,-99,10),(11,8,20),'silver')
for i in range(4):
 x=82+6*i
 hose([(x,-209,44),(x+5,-180,68),(x+21,-131,73),(86+i*6,-43,65),(74+i*4,11,73),(65+i*4,83,102)],'ivory',1.9)
for x,y,z in [(79,-155,68),(96,-43,65),(84,12,73)]:
 B('Tube tie',(x,y,z),(28,3,7),'cream',1.5)
P=roots[1]
for i in range(3):
 hose([(-81+5*i,97,130+35*i),(-85+6*i,86,168+40*i),(-116+4*i,90,238+25*i),(-133,87,265+13*i)],'blue',2.2)
for z in [120,191,238]:
 B('Guide tie',(-111,122,z),(39,33,3.5),'ivory')
 B('Cable saddle',(-88,120,z),(8,19,7),'white')
for i in range(2):
 x=-114+i*8
 hose([(x,38,42),(x+8,-24,71),(x+13,-43,54),(-84,-59,30),(12,-93,14),(102,-139,41),(110+6*i,-202,46)],'ivory',1.9)
P=None


import numpy as np
rng=np.random.default_rng(45)
for key in ['al','paint','inox','black','cream','zinc']:
 m=M[key];nt=m.node_tree
 val=nt.nodes.get('Principled BSDF').inputs['Roughness']
 grain=rng.normal(0,.021,(1024,1024))
 for scale,amp in [(32,.028),(128,.019),(256,.017)]:
  grain+=np.asarray(Image.fromarray(rng.normal(0,amp,(scale,scale)).astype('float32')).resize((1024,1024)))
 for _ in range(270):
  x,y=rng.integers(0,1024,2);grain[y:y+1,x:x+rng.integers(4,83)]+=.042
 if key in ['al','inox']:grain+=rng.normal(0,.028,(1024,1))
 f=os.path.abspath('labels/'+key+'_roughness.png')
 Image.fromarray(np.uint8(np.clip(val.default_value+grain,.08,.85)*255)).save(f)
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(f);tex.image.colorspace_settings.name='Non-Color';tex.image.pack()
 nt.links.new(tex.outputs[0],val)
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.000003;bump.inputs['Strength'].default_value=.07
 nt.links.new(tex.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])
for me in list(cache.values()):
 if me.materials[0] not in [M[k] for k in ('al','paint','inox','black','cream','zinc')]:continue
 uv=me.uv_layers.new()
 for poly in me.polygons:
  az=max(range(3),key=lambda i:abs(poly.normal[i]))
  ia,ib=[i for i in range(3) if i!=az]
  for k in poly.loop_indices:
   q=me.vertices[me.loops[k].vertex_index].co;uv.data[k].uv=(q[ia]*6.3,q[ib]*6.3)
for o in S.objects:
 if o.type=='CURVE' and o.data.materials[0].name=='black':
  if 'rubber' not in M:mat('rubber','202934')
  o.data.materials[0]=M['rubber']
for k,a in K.items():
 if k=='Index':a.update(limits=[-360,0],step_deg=-60,basis='648813 60 degree step, TU/e clockwise')
 a['glb_axis']={'X':'+X','Y':'-Z','Z':'+Y','RY':'-Z','RZ':'+Y'}[a['axis']]
 a['glb_pivot_m']=[a['pivot_mm'][i]*s/1000 for i,s in [(0,1),(2,1),(1,-1)]]
 a['rest_local_blender_mm']=a.pop('pivot_mm')

P=None
b.context.view_layer.update()
with open('Dimensions.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['part','parent','local XYZ mm','local size XYZ mm','rotation radians XYZ','basis'])
 for o in S.objects:
  if o.type=='EMPTY' or o.hide_render:continue
  a=[Vector(q) for q in o.bound_box]
  w.writerow([o.name,o.parent.name,[round(i*1000,3) for i in o.location],[round((max(t)-min(t))*1000,3) for t in zip(*a)],list(o.rotation_euler),'visual estimate; tolerance unknown; see notes'])
json.dump(K,open('Kinematics.json','w'),indent=2)
S.world=b.data.worlds.new('Studio');S.world.color=(.18,.21,.25)
S.world.use_nodes=True
env=S.world.node_tree.nodes.new('ShaderNodeTexEnvironment')
env.image=b.data.images.load(os.path.abspath('references/workshop.hdr'));env.image.pack()
bg=S.world.node_tree.nodes.get('Background')
S.world.node_tree.links.new(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.5
b.context.preferences.filepaths.save_version=0
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.cycles.max_bounces=8
S.render.resolution_percentage=100
S.view_settings.view_transform='AgX'
def light(p,power,size):
 d=b.data.lights.new('Softbox','AREA');d.energy=power;d.shape='DISK';d.size=size
 o=obj('Softbox',p,d);o.rotation_euler=(Vector((0,0,.64))-o.location).to_track_quat('-Z','Y').to_euler()
light((-1250,-980,2180),39,1.72);light((1350,-820,1480),22,1.2);light((-280,980,1700),46,.84)
S.view_settings.exposure=-.38;S.view_settings.look='AgX - Medium High Contrast'
for i,d in enumerate(b.data.lights):
 d.color=[(1,.926,.84),(.78,.88,1),(.77,.89,1)][i]
 if i==2:d.shape='RECTANGLE';d.size=1.4;d.size_y=.44
S.camera=obj('Camera',(0,0,0),b.data.cameras.new('Lens'));S.camera.data.lens=62
def view(n,p,t,w,h):
 S.camera.location=v(p);S.camera.rotation_euler=(v(t)-v(p)).to_track_quat('-Z','Y').to_euler()
 S.render.resolution_x=w;S.render.resolution_y=h;S.render.filepath=os.path.abspath('Renders/'+n+'.png')
view('Overview',(632,-2560,1640),(0,0,568),1680,1520)
S.render.use_persistent_data=True
S.render.image_settings.file_format='PNG'
S.render.film_transparent=False
b.context.view_layer.update()
print('Exporting',len(S.objects),flush=True)
b.ops.export_scene.gltf(filepath=os.path.abspath('Festo_MPS.glb'),export_apply=True,export_yup=True,use_renderable=True)
mat('lab','9b9c99',.15,.48)
B('Floor',(0,0,-13),(24000,24000,20),'floor')
for i in range(-5,6):
 for j in range(-5,6):B('Tile',(i*500,j*500,-2),(498,498,3.8),'lab',.6)
B('Wall',(0,649,448),(10000,38,931),'cream')
B('Skirting',(0,619,42),(10000,21,84),'charcoal')
B('Sill',(0,592,919),(5000,132,27),'al')
for y in [553,582,611,640]:B('Sill rail',(0,y,936),(5000,7,12),'inox')
for x in range(-2550,2551,545):
 B('Mullion',(x,599,1534),(28,50,1200),'al')
 B('Mullion seam',(x+12,572,1534),(2,2,1200),'rubber')
 B('Sash',(x+270,602,963),(520,23,42),'al')
 B('Seal',(x+270,588,984),(520,6,5),'rubber')
 for dx in [-8,8]:screw(x+dx,573,956,4,True)
 B('Catch',(x+192,573,963),(22,36,21),'inox')
 B('Lever',(x+225,555,963),(97,14,12),'inox',4)
for x in [-990,990]:
 B('Returns',(x,300,1235),(48,700,2470),'paint')
for y in [-152,-125]:
 hose([(-930,620,215),(-855,620,150),(-832,620,96),(-623,620,95),(-579,540,75),(-564,230,60),(-516,y,93)],'silver',5)
nt=S.world.node_tree
garden=nt.nodes.new('ShaderNodeTexEnvironment');garden.image=b.data.images.load(os.path.abspath('references/garden.hdr'));garden.image.pack()
mix=nt.nodes.new('ShaderNodeMixRGB');rays=nt.nodes.new('ShaderNodeLightPath')
nt.links.new(rays.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(env.outputs[0],mix.inputs[1]);nt.links.new(garden.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],bg.inputs[0])
light((140,565,1420),26,.8)

S.render.use_persistent_data=False
# Native Blender animation channels
for n,a in K.items():
 o=b.data.objects[n];rotation=a['units']=='deg';idx='XYZ'.index(a['axis'][-1])
 target=b.data.objects['Transfer'] if n=='Cup orientation' else o
 key='Angle (deg)' if rotation else 'Travel (mm)'
 if target==o:
  o[key]=0.;o.id_properties_ui(key).update(min=float(a['limits'][0]),max=float(a['limits'][1]),description=a['basis'])
 fc=o.driver_add('rotation_euler' if rotation else 'location',idx)
 dr=fc.driver;var=dr.variables.new();var.name='q';var.type='SINGLE_PROP';var.targets[0].id=target;var.targets[0].data_path='["'+key+'"]'
 dr.expression=('-' if n=='Cup orientation' else '')+'q*0.0174532925199433' if rotation else str(o.location[idx])+' + q*0.001'
b.context.view_layer.update()
light((0,-908,417),5.5,1.4)
S.render.filepath='//Renders/Overview.png'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Festo_MPS.blend'))
