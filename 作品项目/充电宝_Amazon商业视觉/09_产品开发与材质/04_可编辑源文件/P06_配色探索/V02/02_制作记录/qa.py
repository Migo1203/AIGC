from pathlib import Path
from PIL import Image, ImageChops, ImageStat
import json,subprocess,hashlib,tempfile,sys,time
D=Path(__file__).resolve().parent;P=D.parent;raw=P/'01_配色渲染';v1=P.parent/'V01'
assert hashlib.sha256((v1/'P06_Color_V01.blend').read_bytes()).hexdigest()=='58e454b465ff1b545d0677bbe79cf5b4532c83bb2bf3fcebfa38a510dc248faf'
images=sorted(raw.glob('*.png'));prev=sorted((v1/'01_配色渲染').glob('*.png'));assert len(images)==28 and len(prev)==8
for j,f in enumerate(images,1):
 with Image.open(f) as im:
  assert f.name.startswith(f'{j:02d}_') and im.size==(1200,1080);im.verify()
 assert max(ImageStat.Stat(Image.open(f).convert('RGB')).stddev)>6
for i in (0,7,14,21):
 for a,b in ((0,4),(2,5),(3,6)):
  diff=ImageChops.difference(*[Image.open(images[i+x]).convert('RGB') for x in [a,b]]);ext=diff.getextrema();assert max(t[1] for t in ext)>12,(i,a,ext)
  print(i,a,ext,round(sum(ImageStat.Stat(diff).mean)/3,3))
print('PASS V01 hash / 28 frames / 12 variant pairs')
html=(D/'review.template.html').read_text(encoding='utf-8-sig').replace('__FILES__',json.dumps([f.relative_to(P).as_posix() for f in images],ensure_ascii=False)).replace('__OLD__',json.dumps(['../V01/'+f.relative_to(v1).as_posix() for f in prev],ensure_ascii=False));(P/'P06_V02_Compare.html').write_text(html,encoding='utf8')
test='''
const verify=(a)=>{if(!a)throw Error('QA')};
for(let c=0;c<4;c++)for(let v=0;v<4;v++){
 document.querySelectorAll('#variants button')[c].click();document.querySelectorAll('#views button')[v].click();mode.value='acc';mode.dispatchEvent(new Event('change'));
 verify($('#pair').dataset.single===String(c===1));verify($('img').getAttribute('src')===files[7*v+c]);verify(document.querySelectorAll('img')[1].getAttribute('src')===files[7*v+slot[c]]);
 if(v<2){mode.value='base';mode.dispatchEvent(new Event('change'));verify($('img').getAttribute('src')===old[v*4+c]);verify(document.querySelectorAll('img')[1].getAttribute('src')===files[7*v+c])}}
 color=1;view=1;mode.value='base';show();window.onload=()=>{verify(Array.from(document.images).every(i=>i.naturalWidth===1200));document.body.insertAdjacentHTML('beforeend','<div style="position:fixed;left:0;top:0;width:6px;height:6px;background:#00dc51"></div>')};'''
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as u:
 h=Path(u)/'test.html';h.write_text(html.replace('<title>',f'<base href="{P.as_uri()}/"><title>').replace('</script>',test+'</script>'),encoding='utf8');dest=Path(u)/'review.png';run=subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu',f'--user-data-dir={u}/profile','--virtual-time-budget=3500','--hide-scrollbars','--window-size=1320,880',f'--screenshot={dest}',h.as_uri()],timeout=120,capture_output=True)
 for _ in range(150):
  if dest.exists() and dest.stat().st_size>1000:
   try:im=Image.open(dest).convert('RGB');break
   except Exception:pass
  time.sleep(.15)
 else:raise RuntimeError(str(run.stderr[-500:]))
 im.thumbnail((1060,900));im.save(D/'review.jpg',quality=93);assert im.getpixel((1,1))==(0,220,81)
print('PASS all view and comparison controls in Edge')
