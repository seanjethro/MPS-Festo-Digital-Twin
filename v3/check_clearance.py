import bpy as b,os,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
b.ops.wm.open_mainfile(filepath=os.path.abspath('Festo_MPS.blend'))
s=b.context.scene;k=json.load(open('Kinematics.json'))
def refresh(n,t):
 o=b.data.objects[n];o['Angle (deg)' if k[n]['units']=='deg' else 'Travel (mm)']=float(t);o.update_tag();b.context.view_layer.update()
def info(o):
 verts=[o.matrix_world @ Vector(q) for q in o.bound_box]
 return [(min(a),max(a)) for a in zip(*verts)]
def tree(o):
 m=o.data
 return BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
targets=[o for o in s.objects if o.type=='MESH' and o.parent and not o.hide_render and max(x[1] for x in info(o)[2:])>.77]
for n in ['Index','Work clamp','Drill','Check','Lift','Transfer','Feed','Reject arm','Eject','Feeler','Tool spin']:
 if n=='Drill':refresh('Work clamp',-16)
 kids=set(b.data.objects[n].children_recursive)
 moving=[o for o in targets if o in kids]
 others={o:info(o) for o in targets if o not in kids and not (n=='Feed' and o.parent.name.startswith('Workpiece'))}
 fixed={};hits=Counter()
 # Retain every surrounding mesh within the maximum index envelope
 if n=='Index':others={o:t for o,t in others.items() if t[0][1]>.155 and t[2][0]<.18 and t[2][1]>-.22 and t[1][1]>.87 and t[1][0]<.93}
 a,z=k[n]['limits']
 steps=72 if n=="Index" else 12
 for i in range(steps+1):
  refresh(n,a+(z-a)*i/steps)
  for o in moving:
   bounds=info(o);x=None
   for u,t in others.items():
    if any(min(s[1],r[1])-max(s[0],r[0])<.00008 for s,r in zip(bounds,t)):continue
    if u not in fixed:fixed[u]=tree(u)
    if x is None:x=tree(o)
    if x.overlap(fixed[u]):hits[o.name.split('.')[0],u.name.split('.')[0]]+=1
 print(n,len(moving),len(hits),hits.most_common(18),flush=True)
 refresh(n,0)
 if n=='Drill':refresh('Work clamp',0)

