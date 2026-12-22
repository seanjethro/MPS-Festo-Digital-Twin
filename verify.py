import trimesh as tr,numpy as np,json,struct
s=tr.load_scene('Festo_MPS.glb');G=s.graph
k=json.load(open('Kinematics.json'))
f=open('Festo_MPS.glb','rb');f.seek(12);n=struct.unpack('<I',f.read(4))[0];f.read(4);d=json.loads(f.read(n))
print('Nodes',len(d['nodes']),'embedded images',len(d['images']),'materials',len(d['materials']))
assert all('bufferView' in i for i in d['images'])
print('Bounds mm',s.bounds*1000)
def pos(n):return G[n][0][:3,3]*1000
def check(a,b):
 assert np.allclose(a,b,atol=.01),(a,b)
for n,a in k.items():
 m=G.get(n,frame_from=a['parent'])[0];check(m[:3,3]*1000,np.array(a['glb_pivot_m'])*1000)
 axis=np.eye(3)['XYZ'.index(a['glb_axis'][-1])]*(-1 if '-' in a['glb_axis'] else 1)
 for q in a['limits']:
  w=tr.transformations.rotation_matrix(np.deg2rad(q),axis) if a['units']=='deg' else tr.transformations.translation_matrix(axis*q/1000)
  check(np.linalg.det(w),1)
  if n=='Transfer':
   cup=pos(n)+w[:3,:3]@(pos('Cup orientation')-pos(n))-[0,21,0]
   check(cup,[-480 if q<0 else -120,848,0]);print('Cup tip mm with counter rotation',cup)
 print(n,'local pivot verified, applied test transforms',a['limits'],a['units'],a['glb_axis'])
for n in ['Profile core','Profile core.001','Profile core.002']:
 check(s.geometry[G[n][1]].extents*1000,[350,16,700])
print('Air slide',G['Air slide'][0]);print('Lift top',pos('Lift')+[0,167,0]);print('Index input',pos('Index')+[-120,9,0])
for n in ['Bed','Bed.001']:
 me=s.geometry[G[n][1]];print(n,me.extents, pos(n))
print('Transform checks only. No collision or physical qualification.')

air=G['Air slide'][0]
end=air[:3,3]*1000+air[:3,0]*s.geometry[G['Bed'][1]].extents[0]*1000
check(end,[188,888,0])
check(pos('Lift')+[0,167,0],[-120,990,0])
check(pos('Index')+[-120,9,0],[230,888,0])
for name,a in k.items():
 children=[i for i in G.nodes_geometry if G.transforms.parents.get(i)==name]
 assert children,name
 axis=np.eye(3)['XYZ'.index(a['glb_axis'][-1])]*(-1 if '-' in a['glb_axis'] else 1)
 for q in a['limits']:
  if not q:continue
  w=tr.transformations.rotation_matrix(np.deg2rad(q),axis) if a['units']=='deg' else tr.transformations.translation_matrix(axis*q/1000)
  pts=tr.transform_points(s.geometry[G[children[0]][1]].vertices,G.get(children[0],frame_from=name)[0])
  new=tr.transform_points(pts,w)
  assert np.isfinite(new).all() and np.max(abs(new-pts))>1e-6
print('PASS: 3 plate footprints, 11 joint child motion tests and modeled handoff coordinates')
