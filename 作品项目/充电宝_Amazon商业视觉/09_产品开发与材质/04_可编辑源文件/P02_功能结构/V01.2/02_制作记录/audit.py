def audit():
 dg=bpy.context.evaluated_depsgraph_get(); parts={}; print('AUDIT',s.name)
 for ob in s.objects:
  if ob.hide_render or ob.type not in ('MESH','CURVE','FONT') or ob.name.startswith('W02'):continue
  obj=ob.evaluated_get(dg);me=obj.to_mesh();bm=bmesh.new();bm.from_mesh(me);bm.transform(obj.matrix_world);bm.normal_update();key=ob.name.split(' /')[0].strip();
  if ob.type=='MESH' and not key.startswith('D07'):
   assert bm.verts and all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>0,ob.name
  if ob==liner:print('L01 volume',bm.calc_volume(), 'min area',min(f.calc_area() for f in bm.faces),'faces',len(bm.faces))
  # Triangulated surface centres as probes, overlapping triangles for intersection tests.
  bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.normal_update();tree=BVHTree.FromBMesh(bm);samples=[(f.calc_center_median(),f.normal.copy()) for f in bm.faces if f.calc_area()>1e-8];parts[ob]=(tree,samples);bm.free();obj.to_mesh_clear()
 pairs=[]
 for i,a in enumerate(parts):
  for b in list(parts)[i+1:]:
   u,v=parts[a][0],parts[b][0];cross=u.overlap(v);hits=0
   for p,q in [(a,b),(b,a)]:
    for xyz,normal in parts[p][1]:
     loc,n,idx,dist=parts[q][0].find_nearest(xyz,.0001)
     if loc is not None and abs(normal.dot(n))>.99999:hits+=1
   if hits:pairs.append((a.name,b.name,hits))
   if (blade in (a,b) or tab in (a,b)) and tab not in (a,b):
    print('Blade intersections',a.name,b.name,len(cross));assert not cross
   if liner in (a,b) and (cap in (a,b) or neck in (a,b)):
    print('Liner intersection',a.name,b.name,len(cross));
    if True:assert not cross
 print('Coplanar probes',pairs,'objects',len(parts))
 if True:assert not pairs
 for t in [26,27,28,29,30]:
  print('X',t,[(a.name[:3],round(hit.z,6) if hit else None) for a in [liner,cap,neck] for hit in [parts[a][0].ray_cast(Vector((t,-2.7,-75)),Vector((0,0,1)))[0]]])
 for a in (cap,neck):
  tree=parts[liner][0];dist=min(tree.find_nearest(p)[3] for p,_ in parts[a][1]);print('Sample clearance',a.name,dist)
 yarns=[ob for ob in s.objects if ob.name.startswith('W02')];hits=0;sampled=0
 for ob in yarns:
  ev=ob.evaluated_get(dg);me=ev.to_mesh()
  for f in me.polygons:
   c=ev.matrix_world@f.center
   if c.x>39:continue
   sampled+=1
   for k in ('L04','L05','L07','L08'):
    loc,n,idx,dist=parts[o(k)][0].find_nearest(c,.0001)
    if loc is not None and abs(f.normal.dot(n))>.99999:hits+=1
  ev.to_mesh_clear()
 print('weave ends',len(yarns),'strands, probes',sampled,'coplanar hits',hits);assert not hits and len(yarns)==48
 print('AUDIT END',flush=True)

