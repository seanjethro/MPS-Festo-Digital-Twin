# Mechatronic equipment on station 3, local to the translated carrier
# CAD-independent reconstruction from the TU/e open-clamp photo and 648813
B('Clamp base',(80,264,6),(46,78,12),'al')
for x in [64,96]:
 for y in [237,291]:bolt(x,y,12)
B('Clamp column',(78,267,66),(24,22,114),'al')
B('Coil support',(78,267,110),(40,30,35),'zinc')
C('Electric clamp barrel',78,265,130,29,61,'inox','Y')
C('Clamp magnet',78,284,130,33,31,'black','Y')
for y in [237,271,295]:C('Clamp collar',78,y,130,34,3,'zinc','Y')
C('Rod bearing',78,232,130,17,10,'zinc','Y',6)
P=joint('Work clamp',(78,215.1,130),'Y',[-16,0])
C('Clamp ram',0,15,0,8,34,'inox','Y')
B('Clamp shoe',(0,0,0),(23,6,12),'al')
B('Pad',(0,-3.5,0),(21,1,11),'rubber')
P=old
B('Sensing bracket',(95,239,122),(6,36,29),'al')
C('Clamp sensor',98,228,131,9,26,'zinc','Y')
C('Sensing tip',98,214,131,8,3,'blue','Y')
for x,y in [(98,241),(78,299)]:
 hose([(x,y,131),(x+18,306,136),(120,315,49),(138,272,14),(118,128,13),(125,-104,11)],'silver',2.25)
for z in [164,286]:
 B('Drill limit switch',(3,210,z),(14,24,20),'black')
 B('Trip lever',(9,191,z),(3,23,4),'zinc')
 C('Limit roller',10,181,z,7,6,'black','X')
 for zz in [-5,5]:screw(1,197,z+zz,4,True)
 hose([(1,220,z),(-10,224,z+8),(-14,208,99),(-8,195,18),(-78,-98,9),(-92,-126,10)],'rubber',1.45)
B('Index pickup foot',(70,-54,6),(28,42,12),'zinc')
C('Inductive switch',70,-54,50,12,78,'inox')
for h in [14,81]:C('Locknut',70,-54,h,19,6,'zinc','Z',6)
C('Probe face',70,-54,90,12,4,'blue')
hose([(70,-54,13),(66,-78,11),(48,-95,12),(35,-130,9)],'rubber',1.8)
for s in [-1,1]:
 for i in range(2):
  y=195+14*i
  screw(150*s,y,240,5)
for i in range(8):
 a=i*pi/4
 C('Motor cooling slot',134+11*cos(a),-95+11*sin(a),194,3,1,'slot','Z',10)

