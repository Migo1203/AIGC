from pathlib import Path
from PIL import Image
import hashlib, re, tempfile, subprocess
D=Path(__file__).resolve().parent;P=D.parent
assert hashlib.sha256((P.parent/'V02'/'P05_Finish_V02.blend').read_bytes()).hexdigest()=='86c05e0335d9729aa071f86a0d3549e19f399a3b939238259b7997486c037295'
for link in re.findall(r'\]\(([^)]+)\)',(P/'README.md').read_text(encoding='utf8')): assert (P/link).exists(),link
images=sorted((P/'01_材质渲染').glob('*.png')); assert len(images)==18
for num,file in enumerate(images,1):
    with Image.open(file) as im:assert file.name.startswith(f'{num:02d}_') and im.size==(1200,1080);im.verify()
print('PASS 18 sources, version 02 SHA256 and README links')
html=(P/'P05_V03_Compare.html').read_text(encoding='utf8')
test='''
let n=0;function check(v){if(!v)throw new Error('Invalid state')}
check(data.length===4);
for (let i=0;i<4;i++) {
 document.querySelectorAll('nav button')[i].click();
 for (let j=0;j<data[i][1].length;j++){
  selects[1].selectedIndex=j;selects[1].dispatchEvent(new Event('change'));
  check(q('#right').getAttribute('src')===data[i][1][j][1]);q('#swap').click();check(q('#left').getAttribute('src')===data[i][1][j][1]);n++;
 }
}
slider.value=25;slider.dispatchEvent(new Event('input'));check(q('figure').style.getPropertyValue('--x')==='25%');q('figure').dispatchEvent(new Event('dblclick'));check(slider.value==='50');show(0);
window.onload=()=>{check(q('#left').naturalWidth===1200&&q('#right').naturalWidth===1200);check(n===22);document.body.insertAdjacentHTML('beforeend','<div style="position:fixed;inset:0 auto auto 0;width:6px;height:6px;background:#00dc51"></div>');};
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
print('PASS four tabs, 22 options, swap, slider, reset and default image loading')
