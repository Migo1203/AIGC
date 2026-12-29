from pathlib import Path
from PIL import Image
import tempfile,subprocess
D=Path(__file__).resolve().parent;P=D.parent
html=(P/'P06_V03_Compare.html').read_text(encoding='utf8')
test='''
for(let a=0;a<2;a++)for(let i=0;i<4;i++)for(let m=0;m<3;m++){
 document.querySelectorAll('#variants button')[a].click();document.querySelectorAll('#views button')[i].click();mode.value=String(m);mode.dispatchEvent(new Event('change'));
 if(document.images[0].getAttribute('src')!==data[m===2?0:a][i][m]||document.images[1].getAttribute('src')!==data[m===2?1:a][i][2])throw Error('pair mismatch')}
c=1;v=2;mode.value='1';show();window.onload=()=>{if(Array.from(document.images).every(i=>i.naturalWidth===1200))document.body.style.borderTop='6px solid #00dc51'};
'''
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as u:
 h=Path(u)/'qa.html';dest=Path(u)/'s.png';h.write_text(html.replace('<title>',f'<base href="{P.as_uri()}/"><title>').replace('</script>',test+'</script>'),encoding='utf8');subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu',f'--user-data-dir={u}/profile','--virtual-time-budget=3000','--hide-scrollbars','--window-size=1280,900',f'--screenshot={dest}',h.as_uri()],timeout=65,capture_output=True)
 import time
 for _ in range(110):
  if dest.exists() and dest.stat().st_size>1000:break
  time.sleep(.15)
 im=Image.open(dest).convert('RGB');assert im.getpixel((1,1))==(0,220,81);im=im.crop((0,6,1280,900));im.thumbnail((850,660));im.save(D/'review.jpg',quality=94);print('PASS 24 control states and original sizes')

