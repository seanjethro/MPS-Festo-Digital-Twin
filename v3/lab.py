B('Wall',(0,649,448),(10000,38,931),'cream')
B('Skirting',(0,619,42),(10000,21,84),'charcoal')
B('Sill',(0,592,919),(5000,132,27),'al')
for y in [553,582,611,640]:B('Sill rail',(0,y,936),(5000,7,12),'inox')
for x in range(-2550,2551,545):
 B('Mullion',(x,599,1534),(28,50,1200),'al')
 B('Mullion seam',(x+12,572,1534),(2,2,1200),'rubber')
 B('Sash',(x+270,602,963),(520,23,42),'al')
 B('Seal',(x+270,588,984),(520,6,5),'rubber')
 for dx in [-8,8]:screw(x+dx,573,956,4,True)
 B('Catch',(x+192,573,963),(22,36,21),'inox')
 B('Lever',(x+225,555,963),(97,14,12),'inox',4)
for x in [-990,990]:
 B('Returns',(x,115,1235),(48,1050,2470),'paint')
for y in [-152,-125]:
 hose([(-930,620,215),(-855,620,150),(-832,620,96),(-623,620,95),(-579,540,75),(-564,230,60),(-516,y,93)],'silver',5)
nt=S.world.node_tree
garden=nt.nodes.new('ShaderNodeTexEnvironment');garden.image=b.data.images.load(os.path.abspath('references/garden.hdr'));garden.image.pack()
mix=nt.nodes.new('ShaderNodeMixRGB');rays=nt.nodes.new('ShaderNodeLightPath')
nt.links.new(rays.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(env.outputs[0],mix.inputs[1]);nt.links.new(garden.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],bg.inputs[0])
light((140,565,1420),26,.8)
