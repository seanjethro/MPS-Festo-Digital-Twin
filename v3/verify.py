import trimesh as tr,numpy as np,json,struct,math,pathlib
from PIL import Image
from io import BytesIO
f=open('Festo_MPS.glb','rb')
magic,ver,length=struct.unpack('<4sII',f.read(12));assert magic==b'glTF' and ver==2 and length==pathlib.Path(f.name).stat().st_size
n=struct.unpack('<I',f.read(4))[0];f.read(4);d=json.loads(f.read(n));f.read(8);data=f.read()
for im in d['images']:
 r=d['bufferViews'][im['bufferView']];offset=r.get('byteOffset',0)
 Image.open(BytesIO(data[offset:offset+r['byteLength']])).verify()
print('Decoded embedded images',len(d['images']),'nodes',len(d['nodes']),'meshes',len(d['meshes']),'materials',len(d['materials']))
print('Materials with metal/roughness maps',[m['name'] for m in d['materials'] if 'metallicRoughnessTexture' in m.get('pbrMetallicRoughness',{})])
print('Extensions',d.get('extensionsUsed'))
s=tr.load_scene(f.name);G=s.graph
k=json.load(open('Kinematics.json'))
print('Envelope mm',s.bounds*1000)
def pos(n):return G[n][0][:3,3]*1000
def check(a,b):assert np.allclose(a,b,atol=.015),(a,b)
for i,n in enumerate(['DISTRIBUTING','TESTING','PROCESSING']):
 check(pos(n),[(i-1)*350,775,0]);print(n,'origin',pos(n))
 name='Profile core'+('' if not i else '.00'+str(i))
 check(s.geometry[G[name][1]].extents*1000,[350,16,700]);check(pos(name),[(i-1)*350,758,0])
for name in G.nodes_geometry:
 m,ref=G[name]
 assert np.isfinite(m).all() and np.isfinite(s.geometry[ref].vertices).all(),name
print('All geometric nodes and vertices finite')
for name,a in k.items():
 m=G.get(name,frame_from=a['parent'])[0];check(m[:3,3]*1000,np.array(a['glb_pivot_m'])*1000)
 children=[i for i in G.nodes_geometry if G.transforms.parents.get(i)==name]
 assert children,name
 axis=np.eye(3)['XYZ'.index(a['glb_axis'][-1])]*(-1 if '-' in a['glb_axis'] else 1)
 pts=tr.transform_points(s.geometry[G[children[0]][1]].vertices,G.get(children[0],frame_from=name)[0])
 moved=False
 for q in np.linspace(*a['limits'],9):
  w=tr.transformations.rotation_matrix(np.deg2rad(q),axis) if a['units']=='deg' else tr.transformations.translation_matrix(axis*q/1000)
  new=tr.transform_points(pts,w)
  assert np.isfinite(new).all();moved|=np.max(abs(new-pts))>1e-6
  if name=='Transfer' and abs(q)==90:
   tip=pos(name)+w[:3,:3]@(pos('Cup orientation')-pos(name))-[0,21,0]
   check(tip,[-460 if q<0 else -130,846,-40]);print('Leveled pickup tip',tip)
 assert moved
 print(name,'pivot and sample child motion OK',a['limits'],a['units'],a['glb_axis'])
air=G['Air slide'][0]
end=air[:3,3]*1000+air[:3,0]*s.geometry[G['Bed'][1]].extents[0]*1000
check(end,[164,893,-18]);print('Air slide exit mm',end)
check(pos('Lift')+[0,169,0],[-130,990,-40])
check(pos('Index')+[-156,4,0],[194,893,-18])
for i in range(6):
 a=math.pi*i/3
 check(pos('Seat liner'+('.%03d'%i if i else '')),[350+156*math.cos(a),889,-18-156*math.sin(a)])
for n in ['Drill','Check']:
 print(n,'horizontal centre mismatch mm',abs(abs(pos(n)[2]+18)-156*math.sin(math.pi/3)))
for n,width in [('PLC FX3U-32M CAD',150),('PLC FX3U-32M CAD.001',150),('PLC Delta ES2',145)]:
 extent=s.geometry[G[n][1]].extents*1000
 check(extent[0],width);print(n,extent)
for i,t in enumerate(['Check','Drill']):
 phi=np.deg2rad(k['Index']['step_deg']*(i+1))
 assert phi<0
 offset=pos('Seat liner.003')-pos('Index')
 xy=pos('Index')+tr.transformations.rotation_matrix(phi,[0,1,0])[:3,:3]@offset
 check(xy[[0,2]],pos(t)[[0,2]]);print('clockwise',round(np.rad2deg(phi)),'arrives under',t,xy)
check(pos('Pad')[2]+16+0.5,pos('Drill')[2]-20)
print('PASS for geometry, hierarchy, image and datum checks. No full swept-volume, contact or transport validation.')

