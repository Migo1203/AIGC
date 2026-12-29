import sys,subprocess,tempfile,time,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageOps,ImageChops,ImageStat
D=Path(__file__).resolve().parent;P=D.parent;A=P/'03_品牌资产';edge=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
svg=(A/'MELDAN_V12_White.svg').read_text(encoding='utf8');assert len(ET.fromstring(svg).findall('.//{*}path'))==6
svg=svg.replace('width="577" height="112" viewBox="0 0 577 112">','width="4520" height="800" viewBox="6 6 565 100"><rect x="0" y="0" width="577" height="112" fill="black"/>');file=D/'print_mask.svg';file.write_text(svg,encoding='utf8')
with tempfile.TemporaryDirectory(dir=D,ignore_cleanup_errors=True) as td:
 dest=Path(td)/'out.png';cmd=[edge,'--headless=new','--disable-background-networking','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--user-data-dir={td}','--window-size=4520,800','--virtual-time-budget=1500',f'--screenshot={dest}',file.as_uri()];run=subprocess.run(cmd,capture_output=True,timeout=65)
 for _ in range(120):
  try:mask=Image.open(dest).convert('L');break
  except Exception:time.sleep(.15)
 else:raise RuntimeError(run.stderr[-700:])
 assert mask.size==(4520,800) and mask.getbbox()==(0,0,4520,800);print('mask',mask.getbbox(),ImageStat.Stat(mask).mean);mask.save(A/'MELDAN_V12_mask.png');mask.resize((904,160),Image.Resampling.LANCZOS).save(D/'mask_check.png')
ref=Image.open(P.parents[1]/'品牌定稿_V13_LD精修与机身工艺/01_预览/M01_A.png').convert('RGB');orig=Image.open(P.parent/'V04.1/M01_V04_1_A.png').convert('RGB');print('Target RGB',ImageStat.Stat(ref,ImageChops.difference(ref,orig).convert('L').point(lambda v:255 if v>65 else 0)).mean)
