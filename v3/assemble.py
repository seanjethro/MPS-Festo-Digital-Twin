from pathlib import Path
p=Path('../v2/build.py').read_text()
def edit(a,b):
 global p
 assert a in p,a
 p=p.replace(a,b)
def cut(a,b,t):
 global p
 i=p.index(a);p=p[:i]+t+'\n'+p[p.index(b,i):]
cut(" B('PLC',"," for i in range(2):\n  x=-131"," plcbody(j)")
cut('def console():','def terminals(j):',"mat('charcoal','454548',.22,.43)\n"+Path('controllers.py').read_text())
edit('console();plc(j)','face();plc(j)')
cut(' for i in range(2):\n  x=-67',' for i in range(7):\n  x=78','')
edit("P=roots[2]\nC('Gear head'","P=obj('Processing datum',(0,-22,0),parent=roots[2])\nC('Gear head'")
edit("ramp('Air slide',(-103,40,215),(169,40,118)","ramp('Air slide',(-103,40,215),(164,18,118)")
edit("post(79,84,139)","post(79,84,139)")
edit("(79,60,131),(27,66,9)","(79,52,131),(27,84,9)")
edit("(79,40,137)","(79,25,137)")
edit("'Index',(0,40,114),'RZ',[0,60]","'Index',(0,40,114),'RZ',[-60,0]")
edit("C('Spindle cap',0,0,4,22,2,'silver')","C('Spindle cap',0,0,4,22,2,'silver')\nC('Route witness',-122,0,4.5,4,1,'black')")
edit("post(37,224,338)","post(37,248,338)")
edit("(37,202,223),(53,17,218)","(37,228,223),(53,17,200)")
edit("x,187,231,9,207","x,218,235,9,193")
edit("37,189,225,10,203","37,217,233,10,193")
edit("37,189,138+i*5","37,217,138+i*5")
edit("37,247,285","37,279,285")
edit("(37,224,336)","(37,248,336)")
edit("[202,242]","[226,266]")
edit("(-22,0,11),(80,21,37)","(-22,17,11),(80,50,37)")
edit("post(-103,222,197)","post(-103,226,197)")
edit("(-78,175.1,164)","(-78,175.1,164)")
edit("post(146,-98,144)","post(152,-91,144)")
edit("(-30,0,0),(60,9,9)","(-26,-17,0),(61,9,9)")
edit("'al');C('Roller',-59,0,0,14,17,'black'","'al').rotation_euler.z=.58;C('Roller',-51,-34,0,14,17,'black'")
edit("P=None\n# Add wear",Path('mechanisms.py').read_text()+"\nP=None\n# Add wear")
edit("for x in [-103,103]:\n B('Sensor plate'","P=b.data.objects['Processing datum']\nfor x in [-103,103]:\n B('Sensor plate'")
edit('P=None\n\nimport numpy as np',Path('details.py').read_text()+'\nimport numpy as np') if 'P=None\n\nimport numpy as np' in p else edit('rng=np.random.default_rng(45)',Path('details.py').read_text()+'\nrng=np.random.default_rng(45)')
edit("me.materials[0].name not in ('al','paint','inox','black','cream','zinc')","me.materials[0] not in [M[k] for k in ('al','paint','inox','black','cream','zinc')]")
edit('q[ia]*4,q[ib]*4','q[ia]*6.3,q[ib]*6.3')
edit("grain+=rng.normal(0,.052,(1024,1))","grain+=rng.normal(0,.075,(1024,1))")
edit("b.context.preferences.filepaths.save_version=0","""S.world.use_nodes=True
env=S.world.node_tree.nodes.new('ShaderNodeTexEnvironment')
env.image=b.data.images.load(os.path.abspath('references/workshop.hdr'));env.image.pack()
bg=S.world.node_tree.nodes.get('Background')
S.world.node_tree.links.new(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.5
b.context.preferences.filepaths.save_version=0""")
edit("S.cycles.samples=9","S.cycles.samples=5")
edit("light((-1250,-980,2180),55,1.52);light((1350,-820,1480),26,1);light((-280,980,1700),53,.84)","light((-1250,-980,2180),39,1.72);light((1350,-820,1480),22,1.2);light((-280,980,1700),72,.84)")
edit("S.view_settings.exposure=-.35","S.view_settings.exposure=-.42")
edit("S.render.filepath='//Renders/Overview.png'","""light((0,-908,417),5.5,1.4)
S.render.filepath='//Renders/Overview.png'""")
edit("if o.type=='EMPTY':continue","if o.type=='EMPTY':continue")
edit("if k:bmesh.ops.create_cone","if k:bmesh.ops.create_cone")
edit("B('Window',(x,1520,1640),(1128,26,1110),'glass')","B('Window',(x,1520,1640),(1128,26,1110),'glass')")
p=p[:p.index('b.ops.render.render(write_still=True)')]
Path('build.py').write_text(p)

