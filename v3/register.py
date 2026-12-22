import csv,json,struct,math,ast
from pathlib import Path
p=Path('Dimensions.csv')
rows=list(csv.reader(p.open()))
if len(rows[0])>6:quit()
k=json.load(open('Kinematics.json'))
f=open('Festo_MPS.glb','rb');f.seek(12);l=int.from_bytes(f.read(4),'little');f.read(4);g=json.loads(f.read(l))
parents={g['nodes'][i]['name']:n['name'] for n in g['nodes'] for i in n.get('children',[])}
roots=['DISTRIBUTING','TESTING','PROCESSING']
def root(n):
 while n in parents:n=parents[n]
 return n
rows[0]+=['station','primary reference','status','uncertainty']
for row in rows[1:]:
 n=row[0].split('.')[0];r=root(row[1]);idx=roots.index(r)
 ref=['photo_st1_distributing.jpg + 648811','photo_st2_testing.jpg + 648812','photo_st3_processing.jpg + 648813'][idx]
 status='proportioned by eye from photos and assembly views'
 if ast.literal_eval(row[2])[2]<-25 and row[1]==r:
  ref='photo_mps_overview.jpg + photo_plc_cabinet_psu.jpg'
 if n in ['Profile core','Profile plate','Side panel','Cabinet back']:
  ref='8033248 reference envelope and manual mounting drawing'
  status='nominal 350 x 700 footprint, stack, shell and slot section estimated'
 if n=='Base' and row[1].startswith('Workpiece'):
  ref='648812 pp83,95 and photo_st2_reject_chute.jpg'
  status='overall height nominal 22.5 black, 25 red/silver. Component sections estimated'
 if n in ['XMA2','Terminal','Socket shell','Clamp','Wire marker','Indicator']:ref='photo_xma2_closeup.jpg and station photos'
 if n in ['Chain plate','Bridge','Hinge','Rivet']:ref='photo_st2_lift_tubing.jpg'
 if n in ['Cable','Tube','Air jet','Scuff','Wear','Screw','Drive','Pan head','Wire clamp','Slot nut']:status='illustrative routing or surface detail'
 if n=='PLC FX3U-32M CAD':
  ref='Mitsubishi STEP fx3u-32m_a.stp, dimensions JY997D16501Y 4.6.1'
  status='manufacturer reference geometry, installed variant unverified'
 if n=='PLC Delta ES2':
  ref='Delta DVP-ES2 reference catalog, DVP32ES200T'
  status='145 mm catalog width, estimated case features'
 if n in ['Festo lab panel','FX3U installed front','Input strip','Output strip']:
  ref='photo_console_panel.png or photo_fx3u_closeup.png';status='UV mapped from local photo'
 if n in ['Clamp shoe','Electric clamp barrel','Clamp ram','Clamp collar','Rod bearing','Sensing tip','Clamp sensor','Drill limit switch']:
  ref='648813 p75 and TU/e product clamping and machining';status='mechanism reference, dimensions estimated'
 if n in ['DSR 16','Faceplate','Transfer link','Adjuster','Stop screw']:
  ref='648811 and Festo 11910';status='adjustable 180 degree range, dimensions estimated'
 if n in ['Air jet','Scuff','Wear','Screw','Drive','Pan head','Wire clamp','Slot nut','Cable','Tube']:
  status='illustrative routing or surface detail'
 row[5:]=['reference CAD' if n=='PLC FX3U-32M CAD' else 'reconstruction',r,ref,status,'unknown']
for n,d,ref,note in [('Trolley W D H',[350,700,750],'Festo 8033248 technical data pp19 and 22','including casters, revision unconfirmed'),('Measuring module mounting distance',[240],'648812 p95','applied as raised workpiece top, bracket reference uncertain'),('Red and silver height',[25],'648812 pp83,95','nominal'),('Black height',[22.5],'648812 pp83,95','25 minus 2.5'),('plate feedthrough diameter',[58],'8033248 p22','boolean cut plus surface grommet')]:
 rows.append([n,'reference','',str(d),'','source values','',ref,note,'not specified'])
with p.open('w',newline='',encoding='utf-8-sig') as fp:csv.writer(fp).writerows(rows)
for n,a in k.items():
 a['native_property']='Angle (deg)' if a['units']=='deg' else 'Travel (mm)'
 if n=='Cup orientation':a['native_property']='driven by Transfer'
 a['glb_note']='Apply delta from local rest. metre units. angles in degrees before conversion.'
json.dump(k,open('Kinematics.json','w'),indent=2)
print(len(rows)-6,'component rows and',len(k),'motion entries')

