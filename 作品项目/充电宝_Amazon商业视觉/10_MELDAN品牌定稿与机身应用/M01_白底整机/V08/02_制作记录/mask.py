from pathlib import Path
import tempfile,subprocess,time
from PIL import Image
P=Path(__file__).resolve().parents[1];A=P/'03_品牌资产'
def preview(svg,w,h):
 with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
  dest=Path(tmp)/'proof.png'
  subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--user-data-dir={tmp}',f'--window-size={w},{h}','--virtual-time-budget=1800',f'--screenshot={dest}',svg.as_uri()],capture_output=True,timeout=60,check=True)
  for _ in range(120):
   if dest.is_file() and dest.stat().st_size>1000: break
   time.sleep(.15)
  img=Image.open(dest).convert('RGB');assert img.size==(w,h);return img

if __name__=='__main__':
 from PIL import ImageChops
 from xml.etree import ElementTree as ET
 f=A/'MELDAN_L10.svg';lines=[a.text for a in ET.parse(f).findall('.//{*}text')];assert lines==['MELDAN L10 Magnetic Power Bank','10,000 mAh  ·  USB-C 30 W  ·  Wireless 15 W']
 im=preview(f,4000,600).convert('L'); assert im.getbbox()==(157,63,3860,521)
 old=Image.open(P.parent/'V07/03_品牌资产/MELDAN_spec.png').convert('L');delta=ImageChops.difference(old,im).getbbox();print('changed:',delta);assert delta and delta[3]<300
 im.save(A/'MELDAN_L10.png');im.resize((1000,150),Image.Resampling.LANCZOS).save(P/'02_制作记录/mask_preview.png')
