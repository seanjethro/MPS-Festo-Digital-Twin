import bpy as b,os,json
b.ops.wm.open_mainfile(filepath=os.path.abspath('Festo_MPS.blend'))
S=b.context.scene
k=json.load(open('Kinematics.json'))
b.context.preferences.filepaths.save_version=0
def collection(n):
 c=b.data.collections.new(n);S.collection.children.link(c);return c
stations={n:collection('0%d   %s'%(i+1,n.title())) for i,n in enumerate(['DISTRIBUTING','TESTING','PROCESSING'])}
lab=collection('04   Lighting and lab')
controls=collection('00   Motion controls')
for o in list(S.objects):
 root=o
 while root.parent:root=root.parent
 c=stations.get(root.name,lab)
 c.objects.link(o);S.collection.objects.unlink(o)
 if o.type=='EMPTY':
  o.empty_display_size=.021 if o.name in k else .006
  if o.name in k:
   o.empty_display_type='ARROWS'
   if o.name!='Cup orientation':controls.objects.link(o)
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.overlay.show_overlays=False
   space.shading.color_type='MATERIAL'
   space.shading.light='STUDIO'
   space.clip_start=.001
   space.region_3d.view_distance=2.24
   space.region_3d.view_location=(0,0,.57)
   space.region_3d.view_rotation=S.camera.rotation_euler.to_quaternion()
   space.region_3d.view_perspective='PERSP'
for m in b.data.materials:
 if m.use_nodes:
  node=m.node_tree.nodes.get('Principled BSDF')
  if node:m.diffuse_color=node.inputs['Base Color'].default_value
S.render.filepath='//Renders/Overview.png'
S.cycles.samples=48
S.cycles.use_adaptive_sampling=True
S.cycles.adaptive_threshold=.035
b.context.view_layer.update()
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Festo_MPS.blend'))
print('Saved',[(c.name,len(c.objects)) for c in S.collection.children])

