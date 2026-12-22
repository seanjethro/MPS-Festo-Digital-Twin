import zipfile,os
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
import trimesh as tr
z=zipfile.ZipFile('references/fx.zip')
f=z.extract('fx3u-32m_a.stp','references')
r=STEPControl_Reader();print(r.ReadFile('references/fx3u-32m_a.stp'));r.TransferRoots()
s=r.OneShape()
BRepMesh_IncrementalMesh(s,.07,False,.24,True)
w=StlAPI_Writer();w.ASCIIMode=False;w.Write(s,'references/fx.stl')
m=tr.load('references/fx.stl');print(m.bounds,m.extents,len(m.faces))
for a in sorted(m.split(only_watertight=False),key=lambda o:-o.area)[:8]:print(a.bounds.round(2))
