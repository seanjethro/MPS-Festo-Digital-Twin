import bpy as b,os
from mathutils import Vector
b.ops.wm.open_mainfile(filepath=os.path.abspath('Festo_MPS.blend'))
s=b.context.scene
d=b.data.lights.new('Inspection','AREA');d.energy=5;d.size=.48
o=b.data.objects.new('Inspection',d);s.collection.objects.link(o);o.location=(-.19,-.71,.403);o.rotation_euler=(Vector((0,-.14,.38))-o.location).to_track_quat('-Z','Y').to_euler()
s.camera.location=(.032,-1.26,.375);s.camera.rotation_euler=(Vector((0,-.145,.37))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=1032;s.render.resolution_y=1216;s.cycles.samples=7;s.render.filepath=os.path.abspath('Renders/Cabinet.png')
b.ops.render.render(write_still=True)
