from PIL import Image, ImageCms, ImageFilter, ImageChops
from pathlib import Path
import io,base64,struct,sys,xml.etree.ElementTree as ET
P=Path(__file__).resolve().parents[1];R=P/'01_透明原片';out=P/'03_双视图';out.mkdir(exist_ok=True);icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes();S=2600
# Non-destructive source workflow: adjustments are applied to derived images only.
curve=[(0,0),(13,13),(34,31),(66,67),(107,117),(153,160),(224,224),(255,255)]
lut=[round(b+(i-a)*(d-b)/(c-a)) for (a,b),(c,d) in zip(curve,curve[1:]) for i in range(a,c)]+[255]
def prepare(f):
 im=Image.open(R/(f+'.png'));alpha=im.getchannel('A');im=im.convert('RGB').point(lut*3).filter(ImageFilter.UnsharpMask(1.18,54,3))
 if f.startswith('14'):
  for y in range(1930,2060):
   for x in range(1330,1550):
    r,g,b=im.getpixel((x,y));w=min(1,max(0,(r-g-7)/30))*min(1,max(0,(r-b-10)/44))
    if w:im.putpixel((x,y),tuple(round(min(255,q))for q in (r*(1+.255*w),g+w*(.527*r-g),b+w*(.049*r-b*.6))))
 im.putalpha(alpha);im.save(out/(f+'_sRGB.png'),icc_profile=icc);return im.crop(im.getbbox())
# PSD v1 RGB 8-bit, independent transparency channels, uncompressed, sRGB.
def u(n):return struct.pack('>I',n)
def h(n):return struct.pack('>H',n)
def block(b):return u(len(b))+b
def psd(layers,base):
 records=b'';pixels=b''
 for name,x,y,im in layers[::-1]:
  w,ht=im.size;ch=[(j,im.getchannel(c).tobytes()) for j,c in [(-1,'A'),(0,'R'),(1,'G'),(2,'B')]]
  nm=bytes([len(name)])+name.encode();nm+=bytes(-len(nm)%4);records+=struct.pack('>4iH',y,x,y+ht,x+w,4)+b''.join(struct.pack('>hI',j,len(data)+2)for j,data in ch)+b'8BIMnorm\xff\x00\x00\x00'+block(bytes(8)+nm);pixels+=b''.join(h(0)+data for _,data in ch)
 res=b'8BIM'+h(1039)+bytes(2)+block(icc)+bytes(len(icc)%2);layer=block(h(len(layers))+records+pixels)+u(0)
 f=out/'M01_Loop_10K_A.psd';f.write_bytes(b'8BPS'+h(1)+bytes(6)+h(3)+u(S)+u(S)+h(8)+h(3)+u(0)+block(res)+block(layer)+h(0)+b''.join(c.tobytes() for c in base.split()))
 with Image.open(f) as check:
  assert check.size==(S,S) and check.n_frames==3 and ImageChops.difference(check.convert('RGB'),base).getbbox() is None;print('PSD:',check.n_frames,'layers; composite verified')
base=Image.new('RGBA',(S,S),'white');layers=[('White',0,0,base.copy())];svg='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2600" height="2600" viewBox="0 0 2600 2600"><rect width="2600" height="2600" fill="white"/>';occupied=Image.new('L',base.size)
for name,x,y,w,ht in [('19_Solo',78,172,978,1867),('14_Hold',754,83,1779,2434)]:
 img=prepare(name);assert abs(img.width/img.height-w/ht)<.002;im=img.resize((w,ht),Image.Resampling.LANCZOS);mask=Image.new('L',base.size);mask.paste(im.getchannel('A'),(x,y));assert not ImageChops.multiply(mask,occupied).getbbox();occupied=ImageChops.lighter(occupied,mask);base.alpha_composite(im,(x,y));layers.append((name,x,y,im));buf=io.BytesIO();im.save(buf,'PNG');svg+=f'<image id="view_{name}" x="{x}" y="{y}" width="{w}" height="{ht}" xlink:href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'
svg+='</svg>';ET.fromstring(svg);(out/'M01_Loop_10K_A.svg').write_text(svg,encoding='utf8');base=base.convert('RGB');base.save(out/'M01_Loop_10K_A.png',icc_profile=icc);base.resize((1150,1150),Image.Resampling.LANCZOS).save(P/'M01_Loop_10K_A.jpg',quality=96,subsampling=0);psd(layers,base)
