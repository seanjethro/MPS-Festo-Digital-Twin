import bpy as b,os,json,math
from mathutils import Vector
b.ops.wm.open_mainfile(filepath=os.path.abspath('Festo_MPS.blend'))
S=b.context.scene
k=json.load(open('Kinematics.json'))
assert all(i.packed_file for i in b.data.images if i.source=='FILE' and i.filepath)
print('Blender',b.app.version_string,'packed images',sum(bool(i.packed_file) for i in b.data.images))
def refresh(o):
 o.update_tag();b.context.view_layer.update()
for n,a in k.items():
 if n=='Cup orientation':continue
 o=b.data.objects[n];r=a['units']=='deg';key='Angle (deg)' if r else 'Travel (mm)'
 idx='XYZ'.index(a['axis'][-1])
 for q in [a['limits'][0],sum(a['limits'])/2,a['limits'][1],0.]:
  o[key]=float(q);refresh(o)
  got=math.degrees(o.rotation_euler[idx]) if r else o.location[idx]*1000-a['rest_local_blender_mm'][idx]
  assert abs(got-q)<.001,(n,got,q)
  if n=='Transfer':
   head=b.data.objects['Cup orientation']
   assert abs(head.matrix_world.to_euler().y)<.001
   print('Transfer deg',q,'cup tip mm',list((head.matrix_world@Vector((0,0,-.021)))*1000))
 print('Native controls passed',n)
for root in ('DISTRIBUTING','TESTING','PROCESSING'):
 wires=[o for o in S.objects if o.parent and o.parent.name==root and o.type=='CURVE' and min(v[2] for v in o.bound_box)<-.35]
 dg=b.context.evaluated_depsgraph_get()
 mins=[(min(p.co.z for p in o.evaluated_get(dg).to_mesh().vertices)*1000,o.name) for o in wires]
 print(root,'lowest harness Z mm relative to top, tray top -648',sorted(mins)[:6])
print('Control samples checked. No changes saved.')

