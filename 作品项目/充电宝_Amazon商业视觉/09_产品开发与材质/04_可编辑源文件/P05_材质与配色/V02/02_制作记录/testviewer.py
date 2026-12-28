from pathlib import Path
import tempfile,subprocess
D=Path(__file__).resolve().parent; P=D.parent;edge=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
h=(P/'P05_V02_Compare.html').read_text(encoding='utf-8-sig');js='''<script>window.onload=async()=>{let imgs=[...document.images]; let test=()=>imgs.every(im=>im.complete&&im.naturalWidth==1200);if(!test())return;tabs[1].click(); slider.value='70';slider.dispatchEvent(new Event('input')); await new Promise(r=>setTimeout(r,500)); if(test()&&imgs[0].src.endsWith('02_Shoulder.png')&&imgs[1].src.endsWith('B_Detail.png')&&getComputedStyle(q('figure')).getPropertyValue('--x').trim()=='70%'){q('#hint').textContent='PASS: slider at 70% / both views loaded';}};</script>'''
with tempfile.TemporaryDirectory(dir=D,ignore_cleanup_errors=True) as t:
 t=Path(t);f=t/'preview.html';f.write_text(h.replace('<title>',f'<base href="{P.as_uri()}/"><title>').replace('</html>',js+'</html>'),encoding='utf8');res=subprocess.run([edge,'--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu',f'--user-data-dir={t}/edge','--window-size=980,1100','--virtual-time-budget=5000',f'--screenshot={t}/viewer.png',f.as_uri()],capture_output=True,timeout=90)

 import time
 from PIL import Image
 for i in range(130):
  try:
   im=Image.open(t/'viewer.png').convert('RGB');im.thumbnail((620,750));im.save(D/'viewer.jpg', quality=94);break
  except Exception:time.sleep(.12)
 else:print('Edge',res.returncode,res.stderr[-420:]);raise Exception('no file')
