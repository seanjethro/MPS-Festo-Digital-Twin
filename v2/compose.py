from pathlib import Path
s=Path('../build.py').read_text()
a=s[:s.index('def tag')].replace('cu.resolution_u=9','cu.resolution_u=5').replace('cu.bevel_resolution=2','cu.bevel_resolution=1')
z=s[s.index('import numpy as np'):]
z=z.replace("['al','paint','inox','black']","['al','paint','inox','black','cream','zinc']").replace("('al','paint','inox','black')","('al','paint','inox','black','cream','zinc')")
z=z.replace("grain=rng.normal(0,.026,(1024,1024))","""grain=rng.normal(0,.04,(1024,1024))
 for scale,amp in [(32,.028),(128,.019),(256,.017)]:
  grain+=np.asarray(Image.fromarray(rng.normal(0,amp,(scale,scale)).astype('float32')).resize((1024,1024)))
 for _ in range(270):
  x,y=rng.integers(0,1024,2);grain[y:y+1,x:x+rng.integers(4,83)]+=.14""")
z=z.replace("nt.links.new(tex.outputs[0],val)","""nt.links.new(tex.outputs[0],val)
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.000019;bump.inputs['Strength'].default_value=.28
 nt.links.new(tex.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])""")
z=z.replace('S.world.color=(.45,.5,.56)','S.world.color=(.18,.21,.25)').replace("S.cycles.samples=10","S.cycles.samples=9").replace('max_bounces=4','max_bounces=8')
z=z.replace("light((-1250,-980,2180),95,1.45);light((1150,-620,1550),61,1);light((220,1130,1900),115,1)","""light((-1250,-980,2180),55,1.52);light((1350,-820,1480),26,1);light((-280,980,1700),53,.84)
S.view_settings.look='AgX - Medium High Contrast'""")
z=z.replace("view('Overview',(1080,-2670,1820),(0,0,522),1536,1344)","view('Overview',(632,-2560,1640),(0,0,568),1680,1520)")
z=z.replace("view(n,(x+360,-819,1430),(x,0,891),1152,1024)","view(n,(x+117,-801,1750),(x,0,880),1152,1376)")
z=z.replace("B('Studio floor',(0,0,-11),(24000,24000,20),'floor')","""mat('lab','9b9c99',.15,.48)
B('Floor',(0,0,-13),(24000,24000,20),'floor')
for i in range(-5,6):
 for j in range(-5,6):B('Tile',(i*500,j*500,-2),(498,498,3.8),'lab',.6)
B('Wall',(0,1550,1000),(10000,22,2400),'paint')
B('Skirting',(0,1532,58),(10000,21,116),'black')""")
z=z.replace("S.view_settings.look=","S.view_settings.exposure=-.35;S.view_settings.look=")
z=z.replace("S.camera=obj", """for i,d in enumerate(b.data.lights):
 d.color=[(1,.926,.84),(.78,.88,1),(.77,.89,1)][i]
 if i==2:d.shape='RECTANGLE';d.size=1.4;d.size_y=.44
S.camera=obj""")
z=z.replace("S.render.use_persistent_data=False","""for x in [-1150,0,1150]:
 B('Window',(x,1520,1640),(1128,26,1110),'glass')
 B('Mullion',(x+573,1494,1640),(31,83,1110),'al')
B('Sill',(0,1482,1062),(4000,146,41),'al')
S.render.use_persistent_data=False""")
z+="""
for n,p,t,w,h in [('Line',(140,-1810,1880),(0,10,911),1920,1160),('Controls',(-420,-1112,1087),(-338,-262,714),1152,864),('Cabinet',(-50,-1080,422),(0,-145,415),1100,860)]:
 view(n,p,t,w,h);b.ops.render.render(write_still=True)
"""
z=z.replace("b.ops.wm.save_as_mainfile", """# Native Blender animation channels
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
S.render.filepath='//Renders/Overview.png'
b.ops.wm.save_as_mainfile""")
Path('build.py').write_text(a+Path('body.py').read_text()+z)

