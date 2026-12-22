# Detail the photographed XMA2, CPV, switches and cabling
for j,P in enumerate(roots):
 for s in [-1,1]:
  x=158*s
  B('B4 bracket',(x,-294,3),(29,33,5),'zinc')
  for dx in [-9,9]:screw(x+dx,-308,6,5)
  for dx in [-9,9]:screw(x+dx,-304.5,19+dx,4.2,True)
  C('Cable nut',x,-280,18,9,9,'zinc','Y',6)
 for y in [-275,-260,-232,-217]:
  for i in range(8):
   x=-89+8*i
   B('Terminal cage',(x,y-5.61,41),(5.2,.38,6),'slot')
   B('Wire insert',(x,y-5.84,41),(3.8,.22,3.6),'zinc')
   B('Pitch ridge',(x-3.6,y,49.6),(.44,10,.62),'green')
   if y==-260:label('Q'+str(7-i),x,y-5.95,46,7.4,4)
 for u in [-1,1]:
  B('XMA2 rim',(-70+u*45,-246,34),(2,93,8),'green')
  B('XMA2 rim',(-70,-246+u*45,34),(92,2,8),'green')
  C('D-sub post',-103,-246+u*22,48,8,9,'zinc','Z',6)
  screw(-103,-246+u*22,53,5)
 C('Strain relief',-103,-246,56,15,12,'silver')
 for k in range(4):C('Grip band',-103,-246,52+2*k,16,.75,'zinc')
 for i in range(6):
  x=-86+8*i
  C('Ferrule',x,-284,42,3.1,6,'silver','Y',10)
  hose([(x,-283,42),(x+3,-293,43+i*.7),(x+9,-308,23),(x+16,-330,16)],'rubber' if i%3 else 'wire',1)
 if j<2:
  x=[53,110][j]
  for u in [-1,1]:
   B('Valve end',(x+u*25,-246,55),(9,76,38),'al')
   for dy in [-26,26]:
    screw(x+u*25,-246+dy,74,5)
    C('Bolt',x+u*25,-285,53+dy/2,6,3,'inox','Y')
  for i in range(3):
   u=x+13*i-13
   C('Nut',u,-287,44,11,7,'zinc','Y',6)
   C('Port collet',u,-292,44,8,4,'amber','Y')
   for y in [-262,-230]:
    B('Valve tab',(u,y,73),(10,7,2),'blue')
    C('Manual override',u,y,74.3,3,1,'black')
   B('Pneumatic marker',(u,-298,39),(6,8,5),'ivory')
   label('Y'+str(i),u,-298,41.7,6,5,True)
  for z in (148,163,178):ring('Cap rib',102,236,z,36.3,33,1.4,'blue')
  for t in range(12):
   a=t*pi/6;B('Knob rib',(102+15*cos(a),236+15*sin(a),187),(5,1,1),'blue').rotation_euler.z=a
  hose([(144,236,111),(153,247,99),(146,280,37),(33,308,12),(-129,310,14),(-152,154,13)],'rubber',3)
 else:
  for i in range(5):
   x=78+16*i
   for t in range(9):C('Winding',x,-245,38+t*1.8,12.5,1.4,'gold')
   for s in [-1,1]:
    y=-245+27*s
    label(str(i*2+(s+1)//2),x,y,42,8,6,True)
    B('Retaining clip',(x,-245+16*s,52),(10,1.5,23),'zinc')
  for i in range(11):
   label(str(i+1),-7+7*i,-245,47,6.7,8,True)
P=roots[0]
for x in [23,87]:
 C('Pivot',x,135,155,12,4,'zinc')
 B('Cam switch',(x,134,147),(22,28,16),'cream')
 label('D413',x,119.5,147,17,8)
 hose([(x,127,151),(x-16,138,166),(x-3,153,157),(x+6,144,151)],'gold',1.1)
for i in range(2):
 x=-52+i*14
 C('Hose T',x,-99,21,8,16,'white','Y')
 C('Push collar',x,-105,21,9,3,'blue','Y')
 hose([(x,-105,21),(x+10,-131,49),(x+51,-185,62),(40+i*13,-208,54)],'ivory',2.1)
 B('Clip',(x,-99,10),(11,8,20),'silver')
for i in range(4):
 x=45+6*i
 hose([(x,-209,44),(x+5,-180,68),(x+21,-131,73),(86+i*6,-43,65),(74+i*4,11,73),(65+i*4,83,102)],'ivory',1.9)
for x,y,z in [(79,-155,68),(96,-43,65),(84,12,73)]:
 B('Tube tie',(x,y,z),(28,3,7),'cream',1.5)
P=roots[1]
for i in range(3):
 hose([(-81+5*i,97,130+35*i),(-85+6*i,86,168+40*i),(-116+4*i,90,238+25*i),(-133,87,265+13*i)],'blue',2.2)
for z in [120,191,238]:
 B('Guide tie',(-111,114,z),(39,33,3.5),'ivory')
 B('Cable saddle',(-88,107,z),(8,19,7),'white')
for i in range(2):
 x=-114+i*8
 hose([(x,38,42),(x+8,-24,71),(x+13,-43,54),(-84,-59,30),(12,-93,14),(102,-139,41),(110+6*i,-202,46)],'ivory',1.9)
P=None

