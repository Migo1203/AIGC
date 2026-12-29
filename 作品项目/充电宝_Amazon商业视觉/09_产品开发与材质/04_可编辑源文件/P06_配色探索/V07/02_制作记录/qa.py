from review import *
import time,re
from PIL import ImageChops
page=(D/'compare.html.in').read_text(encoding='utf-8-sig')
for marker,items in [('FILES',[f.relative_to(P).as_posix() for f in files]),('NAMES',names),('CODES',codes),('SWATCH',swatches),('FIN',fin)]:page=page.replace('__'+marker+'__',json.dumps(items,ensure_ascii=False))
(P/'P06_V07_Compare.html').write_text(page,encoding='utf8')
if 'early' not in sys.argv:
 assert len(list(raw.glob('*.png')))==48
 for j,f in enumerate(files,1):
  with Image.open(f) as im:assert im.size==(1200,1080) and max(ImageStat.Stat(im.convert('RGB')).stddev)>6,(f,im.size)
 for a,b in [(29+i,36+i)for i in range(6)]+[(1+i*3+u,2+i*3+u)for u in range(2)for i in range(7)]:
  diff=ImageChops.difference(*[Image.open(files[k-1]).convert('RGB')for k in (a,b)]);assert max(x[1]for x in diff.getextrema())>5,(a,b)
 print('PASS 48 original PNGs, 14 material and 6 liner comparisons')
 for link in re.findall(r'\]\(([^)]+)\)',(P/'README.md').read_text(encoding='utf-8-sig')):assert (P/link).exists(),link
 if 'skipbrowser' in sys.argv:sys.exit()
test='''
const check=(flag)=>{if(!flag)throw Error('QA')};const seen=new Set();function inspect(){document.querySelectorAll('#view img').forEach(img=>{const path=img.getAttribute('src');check(files.includes(path));seen.add(path)})}
for(let i=0;i<7;i++){
 document.querySelectorAll('#colors button')[i].click();check(col===i);
 for(let n=0;n<3;n++){
 document.querySelectorAll('nav button')[n].click();check(mode===n);inspect();
 if(n===2)for(let j=0;j<7;j++){const sel=document.querySelectorAll('select')[1];sel.selectedIndex=j;sel.dispatchEvent(new Event('change'));check(camera===j);inspect();check(document.querySelectorAll('img').length===2)}
 }}check(seen.size===48);mode=0;col=1;show();window.onload=()=>{if(Array.from(document.images).every(i=>i.naturalWidth===1200))document.body.style.borderTop='6px solid #00dc51'};
'''
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as u:
 h=Path(u)/'qa.html';dest=Path(u)/'s.png';h.write_text(page.replace('<title>',f'<base href="{P.as_uri()}/"><title>').replace('</script>',test+'</script>'),encoding='utf8');run=subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu',f'--user-data-dir={u}/profile','--virtual-time-budget=3500','--hide-scrollbars','--window-size=1340,1070',f'--screenshot={dest}',h.as_uri()],timeout=120,capture_output=True)
 for _ in range(200):
  try:im=Image.open(dest).convert('RGB');break
  except Exception:time.sleep(.15)
 else:raise Exception(str(run.stderr[-300:]))
 im.thumbnail((1000,840));im.save(D/'review.jpg',quality=95);assert im.getpixel((1,1))==(0,220,81);print('PASS 3 modes, 7 swatches, 7 pair views, 48 reachable originals')
