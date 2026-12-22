import bpy as b,os
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.fbx(filepath=os.path.abspath('references/community.fbx'),use_image_search=False)
for o in b.context.scene.objects:print(o.name,o.type,len(o.data.polygons) if o.type=='MESH' else '',[round(x,4) for x in o.dimensions])
