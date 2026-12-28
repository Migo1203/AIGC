import bpy, bmesh, sys, math, hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene;D=Path(__file__).resolve().parent
getob=lambda k:next(a for a in s.objects if a.name.startswith(k))
main,lining,blade,root,phonebody,core,orangeband=map(getob,('01   Shell','L01','S02','USB-C |','M01','W01','L07'))
problems=[]
assert abs(blade.dimensions.z-61.6)<.001 and abs(blade.dimensions.x-21.76)<.001
assert len([a for a in s.objects if a.name.startswith('W02')])==80
for frame in [1,2,3,4,5]:
 s.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();obs=[]
 print('STATE',frame,s.camera.name,root.location[:],phonebody.hide_viewport,flush=True)
 assert bool(phonebody.hide_render)==bool(phonebody.hide_viewport)==(frame not in [3,5]);assert s.camera.name[0]=='ABCBC'[frame-1]
 # Evaluate the cord centreline from the stored per-state shape keys.
 cu=core.data;keys=cu.shape_keys.key_blocks;weights=[k.value for k in keys];print('weights',weights);assert weights[1:]==[[0,0],[1,0],[0,1],[1,0],[0,1]][frame-1]
 pts=[v.co.copy() for v in keys[[0,1,2,1,2][frame-1]].data];l=sum((b-a).length for a,b in zip(pts,pts[1:]));err=(pts[-1]-root.matrix_world@Vector((14.76,0,-5.84))).length
 print('Lowest core Z',min(p.z for p in pts),'max X',max(p.x for p in pts));print('Cable length',round(l,5),'seating error',err);assert abs(l-132)<.01 and err<.001 and (pts[0]-Vector((38.28,-2.7,-29))).length<.001
 if frame>3:continue
 for a in s.objects:
  if a.hide_render or a.name.startswith('W02') or a.type not in ('MESH','CURVE','FONT'):continue
  ev=a.evaluated_get(dg);mesh=ev.to_mesh();bm=bmesh.new();bm.from_mesh(mesh);bm.transform(ev.matrix_world);bm.normal_update()
  if a.type=='MESH' and not a.name.startswith('D07'):
   if not bm.verts or any(not e.is_manifold or not e.is_contiguous for e in bm.edges) or bm.calc_volume(signed=True)<=0:problems.append(('non-solid',frame,a.name,bm.calc_volume(signed=True)))
  bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.normal_update();tree=BVHTree.FromBMesh(bm);centres=[(f.calc_center_median(),f.normal.copy()) for f in bm.faces if f.calc_area()>1e-8];bounds=[(min(v.co[i] for v in bm.verts),max(v.co[i] for v in bm.verts)) for i in range(3)];obs.append((a,tree,centres,bounds));bm.free();ev.to_mesh_clear()
 for i,(a,t,ac,aa) in enumerate(obs):
  for b,u,bc,bb in obs[:i]:
   if any(h<x-.0001 or l>y+.0001 for (l,h),(x,y) in zip(aa,bb)):continue
   if (a.parent==root and b in (main,lining,phonebody)) or (b.parent==root and a in (main,lining,phonebody)) or (core in (a,b) and any(n in (a,b) for n in (main,lining,phonebody))) or (blade in (a,b) and main in (a,b)):
    hits=t.overlap(u)
    if hits:print('hit range',[(min(ac[ij[0]][0][k] for ij in hits),max(ac[ij[0]][0][k] for ij in hits)) for k in range(3)])
    if hits:problems.append(('crossing',frame,a.name,b.name,len(hits)))
   if (a==getob('M02') and b==getob('03   Contact')) or (b==getob('M02') and a==getob('03   Contact')):continue
   cnt=0
   for tr,points in [(t,bc),(u,ac)]:
    for xyz,n in points:
     p,v,idx,d=tr.find_nearest(xyz,.0001)
     if p is not None and abs(n.dot(v))>.99999:cnt+=1
   if cnt:problems.append(('coincident',frame,a.name,b.name,cnt))
 # Swept envelope of the actual braid vs case and phone, radius includes yarn thickness.
 for ob,tr,_,_ in obs:
  if ob not in (main,phonebody,lining):continue
  dist=min(tr.find_nearest(p)[3] for p in pts);print('core distance',ob.name,dist);assert dist>1.73
 for a in [o for o in s.objects if o.name.startswith('W02')]:
  sts=a.data.shape_keys.key_blocks;assert [k.value for k in sts][1:]==weights[1:];k=sts[[0,1,2][frame-1]];assert 1.4<(k.data[-1].co-pts[-1]).length<1.7 and 1.4<(k.data[0].co-pts[0]).length<1.7
print('ISSUES',problems,flush=True)
if 'strict' in sys.argv:assert not problems

