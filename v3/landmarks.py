import numpy as np, csv,json,trimesh
c=json.load(open('cameras.json'))
G=[trimesh.load_scene(x+'Festo_MPS.glb').graph for x in ['../v2/','']]
def proj(cam,node,graph):
 v=graph[node][0][:3,3]
 pt=np.array([v[0],-v[2],v[1]-.775,1])
 m=np.linalg.inv(np.array(cam['matrix']))@pt
 return np.array([cam['width']/2,cam['height']/2])+cam['f']*np.array([m[0],-m[1]])/-m[2]
marks={'Distribution':{'Grommet':(126,526),'XMA2':(217,570),'Faceplate':(309,304),'Tube rim':(126,154),'Set pressure':(335,147)},'Testing':{'Grommet.001':(188,531),'XMA2.002':(220,578),'Set pressure.001':(384,246),'Flange.001':(351,439)},'Processing':{'Grommet.002':(162,515),'XMA2.004':(176,566),'Spindle cap':(270,344),'Seat liner.003':(146,344),'Seat liner':(392,346),'Seat liner.002':(209,250),'Seat liner.005':(335,454)},'Line':{'Grommet':(343,448),'Grommet.001':(625,445),'Grommet.002':(899,445),'Set pressure.001':(816,223),'Faceplate':(546,322),'Motor cap':(1052,102)}}
with open('Landmarks.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['camera','node','reference u','reference v','v2 u','v2 v','v3 u','v3 v','v2 distance px','v3 distance px'])
 for name,pts in marks.items():
  a=c[name];ds=[]
  for node,p in pts.items():
   q=[proj(a,node,g) for g in G];e=np.linalg.norm(np.array(q)-p,axis=1)
   ds.append(e);w.writerow([name,node,*p,*q[0].round(2),*q[1].round(2),*e.round(2)])
   print(name,node,p,q[1].round(1),e.round(1))
  print('mean',np.mean(ds,axis=0))

