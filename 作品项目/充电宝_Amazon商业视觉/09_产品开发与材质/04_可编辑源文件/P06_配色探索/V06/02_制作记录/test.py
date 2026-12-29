from pathlib import Path
from PIL import Image
import tempfile,subprocess
D=Path(__file__).resolve().parent;P=D.parent
html=(P/'P06_V06_Compare.html').read_text(encoding='utf8')
test='''
for(let i=0;i<4;i++){
 document.querySelectorAll('#views button')[i].click();for(const [button,a,b] of [['orange',5,0],['wine',6,1],['reset',0,1]]){document.getElementById(button).click();if(document.images[0].getAttribute('src')!==data[a][i]||document.images[1].getAttribute('src')!==data[b][i])throw Error('mismatch')}}
document.querySelectorAll('#views button')[0].click();window.onload=()=>{if(Array.from(document.images).every(i=>i.naturalWidth===1200))document.body.style.borderTop='6px solid #00dc51'};
'''
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as u:
 h=Path(u)/'qa.html';dest=Path(u)/'s.png';h.write_text(html.replace('<title>',f'<base href="{P.as_uri()}/"><title>').replace('</script>',test+'</script>'),encoding='utf8');subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu',f'--user-data-dir={u}/profile','--virtual-time-budget=3000','--hide-scrollbars','--window-size=1280,900',f'--screenshot={dest}',h.as_uri()],timeout=65,capture_output=True)
 import time
 for _ in range(110):
  if dest.exists() and dest.stat().st_size>1000:break
  time.sleep(.15)
 im=Image.open(dest).convert('RGB');assert im.getpixel((1,1))==(0,220,81);im=im.crop((0,6,1280,900));im.thumbnail((850,660));im.save(D/'review.jpg',quality=94);print('PASS 12 control states and original sizes')



