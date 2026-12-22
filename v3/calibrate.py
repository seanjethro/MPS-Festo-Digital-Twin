import cv2 as c,numpy as np,json
from pathlib import Path
V={}
def solve(name,w,h,p):
 X=np.array([a[:3] for a in p],float);xy=np.array([a[3:] for a in p],float)
 def score(f):
  K=np.array([[f,0,w/2],[0,f,h/2],[0,0,1.]])
  ok,r,t=c.solvePnP(X,xy,K,None,flags=c.SOLVEPNP_SQPNP)
  r,t=c.solvePnPRefineLM(X,xy,K,None,r,t)
  R=c.Rodrigues(r)[0]
  err=np.linalg.norm(c.projectPoints(X,r,t,K,None)[0][:,0]-xy,axis=1)
  return np.mean(err**2)+((f/max(w,h)-.8)*14)**2,err,f,K,R,t
 _,err,f,K,R,t=min((score(f) for f in range(int(max(w,h)*.71),int(max(w,h)*1.21),2)),key=lambda el:el[0])
 P=-R.T@t;T=np.eye(4);T[:3,:3]=R.T@np.diag([1,-1,-1]);T[:3,3]=P.ravel()/1000
 V[name]=dict(width=w,height=h,matrix=T.tolist(),lens=f*36/max(w,h),f=f,rms_px=np.mean(err**2)**.5,anchors=p)
 print(name,'f',f,'err',err.round(1),'cam',P.ravel().round())
 def back(x,y,z):
  d=R.T@np.linalg.inv(K)@[x,y,1];return (P.ravel()+(z-P[2,0])/d[2]*d).round(1)
 return back
a=solve('Line',1600,900,[(x,350,0,u,v) for x,u,v in [(-525,415,290),(-175,623,290),(175,843,290),(525,1060,291)]]+[(x,y,z,u,v) for y,z,points in [(-331,38,[(226,493),(567,495),(878,495),(1192,495)]),(-148,38,[(320,409),(598,410),(870,410),(1144,412)]),(-360,-157,[(283,668),(585,671),(876,672),(1161,674)])] for x,(u,v) in zip([-525,-175,175,525],points)])
for p in [(427,284,285),(559,358,92),(614,72,365),(1056,129,300),(791,284,140),(817,216,181)]:print(p,a(*p))
for n,x,pts in [('Distribution',-350,[(135,145),(404,145),(91,470),(397,477),(74,679),(414,683)]),('Testing',0,[(192,196),(408,195),(157,483),(429,503),(135,664),(446,681)]),('Processing',350,[(157,211),(374,210),(134,482),(410,478),(121,669),(429,669)])]:
 p=[[x+u,y,z,*xy] for (u,y,z),xy in zip([(-175,350,0),(175,350,0),(-175,-148,38),(175,-148,38),(-175,-331,38),(175,-331,38)],pts)]
 b=solve(n,535,713,p)
 for u,v,z in {'Distribution':[(128,153,285),(309,304,92),(326,144,180),(215,570,50)],'Testing':[(269,395,118),(386,235,180),(223,580,50),(34,273,365)],'Processing':[(271,344,118),(146,342,118),(392,347,118),(207,250,118),(332,251,118),(167,563,50)]}[n]:
  print(u,v,z,b(u,v,z)-[x,0,0])
Path('cameras.json').write_text(json.dumps(V,indent=2))
