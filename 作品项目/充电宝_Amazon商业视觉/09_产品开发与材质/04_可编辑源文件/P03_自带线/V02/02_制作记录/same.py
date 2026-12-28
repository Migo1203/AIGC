# Read the two saved snapshots and verify what stayed the same. No edits to either .blend.
import bpy,hashlib,struct,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;v=D.parent;s=bpy.context.scene
assert Path(bpy.data.filepath)==v/'P03_Cable_V02.blend'
source=v.parent/'V01'/'P03_Cable_V01.blend'
def fingerprint(ob):
 return hashlib.sha256(b''.join(struct.pack('fff',*pt.co) for pt in ob.data.vertices)).hexdigest()
ids=('01   Shell','03   Contact','L07 /','L11 /','S02 /','L04 /','M01 /')
objs=[next(o for o in s.objects if o.name.startswith(n)) for n in ids]
with bpy.data.libraries.load(str(source),link=False) as (have,want):want.objects=[o.name for o in objs]
for a,b in zip(objs,want.objects):
 print('mesh check',a.name, fingerprint(a)==fingerprint(b));assert fingerprint(a)==fingerprint(b)
 if a.name.startswith('L07'):
  assert a.data.materials[0].diffuse_color[:]==b.data.materials[0].diffuse_color[:];print('Same orange material parameters; stalk shifted Z by',round(a.location.z-b.location.z,3))
print('CHECKED')
