from pathlib import Path
from PIL import Image
import hashlib, re, tempfile, subprocess
D=Path(__file__).resolve().parent;P=D.parent
assert hashlib.sha256((P.parents[1]/'P05_材质与配色'/'V04'/'P05_Finish_V04.blend').read_bytes()).hexdigest()=='38f737ee9c8113e9251ecd6332d93daffea4508765f22d337e99a40c7720a684'
for link in re.findall(r'\]\(([^)]+)\)',(P/'README.md').read_text(encoding='utf8')): assert (P/link).exists(),link
images=sorted((P/'01_配色渲染').glob('*.png')); assert len(images)==8
for num,file in enumerate(images,1):
    with Image.open(file) as im:assert file.name.startswith(f'{num:02d}_') and im.size==(1200,1080);im.verify()
print('PASS 8 sources, version 04 SHA256 and README links')
html=(P/'P06_V01_Compare.html').read_text(encoding='utf8')
test='''
let n=0;function check(v){if(!v)throw new Error('Invalid state')}
check(data.length===2);
for (let i=0;i<2;i++) {
 document.querySelectorAll('nav button')[i].click();
 for (let j=0;j<data[i][1].length;j++){
  selects[1].selectedIndex=j;selects[1].dispatchEvent(new Event('change'));
  check(q('#right').getAttribute('src')===data[i][1][j][1]);q('#swap').click();check(q('#left').getAttribute('src')===data[i][1][j][1]);n++;
 }
}
slider.value=25;slider.dispatchEvent(new Event('input'));check(q('figure').style.getPropertyValue('--x')==='25%');q('figure').dispatchEvent(new Event('dblclick'));check(slider.value==='50');show(0);
window.onload=()=>{check(q('#left').naturalWidth===1200&&q('#right').naturalWidth===1200);check(n===8);document.body.insertAdjacentHTML('beforeend','<div style="position:fixed;inset:0 auto auto 0;width:6px;height:6px;background:#00dc51"></div>');};
'''
with tempfile.TemporaryDirectory(dir=P.parents[4]/'tmp',ignore_cleanup_errors=True) as u:
    h=Path(u)/'test.html';h.write_text(html.replace('<title>',f'<base href="{P.as_uri()}/"><title>').replace('</script>',test+'</script>'),encoding='utf8')
    run=subprocess.run([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu',f'--user-data-dir={u}/profile','--virtual-time-budget=3500','--hide-scrollbars','--window-size=1280,900',f'--screenshot={u}/page.png',h.as_uri()],timeout=85,capture_output=True)
    import time
    for _ in range(200):
        try:
            snap=Image.open(Path(u)/'page.png').convert('RGB');break
        except OSError:time.sleep(.1)
    else:raise Exception('no image')
    snap.save(D/'page.jpg',quality=90);assert snap.getpixel((2,2))==(0,220,81),snap.getpixel((2,2))
print('PASS two tabs, 8 options, swap, slider, reset and default image loading')
