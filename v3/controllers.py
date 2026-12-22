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
  B('Terminal comb',(0,-199,z),(w-4,8,15),'black',.4)
  for i in range(24):
   x=(i-11.5)*(w-11)/23
   B('Clamp shield',(x-2.7,-204,z),(.55,6,12),'charcoal')
   screw(x,-204,z,4.3,True)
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

