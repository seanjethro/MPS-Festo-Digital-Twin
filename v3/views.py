import bpy as b,json,sys,os,math
from mathutils import Matrix,Vector
from pathlib import Path
d=json.load(open('cameras.json'))
mode=sys.argv[1];out=Path('Renders' if mode=='final' else mode)
out.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=os.path.abspath(('../v2/' if mode=='before' else '')+'Festo_MPS.blend'))
s=b.context.scene
s.render.threads_mode='FIXED';s.render.threads=max(4,os.cpu_count()-2)
s.cycles.samples=10 if mode=='final' else 2;s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.camera.data.sensor_fit='AUTO'
for n in sys.argv[2:]:
 if n in d:
  a=d[n];m=Matrix(a['matrix']);m.translation.z+=.775;s.camera.matrix_world=m;s.camera.data.lens=a['lens']
  w,h=a['width'],a['height']
  scale=(1 if w>h else 2) if mode=='final' else (.5 if w>h else 1)
  w,h=int(w*scale),int(h*scale)
 else:
  p,t,w,h,lens={'Overview':((790,-2640,1670),(0,0,581),1780,1580,62),'Console':((-397,-1112,1030),(-350,-262,714),1350,940,62),'Panel':((-322,-880,473),(-350,-191,462),1300,900,70),'Mechanism':((796,-196,1340),(412,185,958),1320,1060,59),'Wiring':((-336,-664,1143),(-343,-250,802),1410,900,63),'Lift':((235,-627,1230),(-45,30,953),1280,1100,64)}[n]
  s.camera.data.lens=lens;s.camera.location=Vector(p)*.001;s.camera.rotation_euler=(Vector(t)*.001-s.camera.location).to_track_quat('-Z','Y').to_euler()
  if mode!='final':w//=2;h//=2
 if n in ['Panel','Mechanism','Console','Wiring','Lift']:s.cycles.samples=7 if mode=='final' else 2
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=os.path.abspath(str(out/(n+'.png')))
 b.ops.render.render(write_still=True)


