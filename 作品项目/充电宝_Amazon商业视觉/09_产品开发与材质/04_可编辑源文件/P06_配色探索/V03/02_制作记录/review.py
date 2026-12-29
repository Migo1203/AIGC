import sys,subprocess,base64,os,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageStat
P=Path(__file__).resolve().parents[1]; raw=P/'01_配色渲染'; svgs=P; png=P; tmp=P/'02_制作记录'
ink='#17202a'; dim='#505c67'; hot='#f66c28'; paper='#f6f5f1'
def rect(x,y,w,h,c): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def dot(x,y,r,c): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def text(x,y,v,sz,col=ink,wt=400,k=0,anchor='start',family='Arial, Microsoft YaHei, sans-serif'):
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{sz}" font-weight="{wt}" text-anchor="{anchor}" letter-spacing="{k}" fill="{col}">{v}</text>'
def group(n,v):return '<g id="'+n+'">'+v+'</g>'
def photo(f,x,y,w,h):
    b=base64.b64encode(f.read_bytes()).decode(); return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{b}"/>'
def render(n,w,h,v):
    svg=svgs/(n+'.svg'); dst=png/(n+'.png'); xml=f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">{v}</svg>'; ET.fromstring(xml); svg.write_text(xml,encoding='utf8')
    edge=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
    import time
    with tempfile.TemporaryDirectory(dir=P.parents[4]/'tmp',ignore_cleanup_errors=True) as u:
        dest=Path(u)/'out.png'
        run=subprocess.run([edge,'--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--user-data-dir={u}',f'--window-size={w},{h}','--virtual-time-budget=2000',f'--screenshot={dest}',svg.as_uri()],timeout=120,capture_output=True)
        for _ in range(150):
            if dest.exists() and dest.stat().st_size>1000:
                try:
                    Image.open(dest).verify();dst.write_bytes(dest.read_bytes());break
                except Exception:pass
            time.sleep(.15)
        else:print(run.stderr.decode('utf8','replace')[-800:]);raise Exception('render failed')
    im=Image.open(dst).convert('RGB'); assert im.size==(w,h); print(n,im.size,ImageStat.Stat(im).stddev); im.thumbnail((1160,1000),Image.Resampling.LANCZOS); im.save(tmp/(n+'_preview.jpg'),quality=94)

from PIL import ImageChops
import json,hashlib
prev=P.parent/'V02'; assert hashlib.sha256((prev/'P06_Color_V02.blend').read_bytes()).hexdigest()=='cbc0f662a59de504f64659931e29b0cf277da96e7b2a0933a1032a3e692ce7ea'
files={}
for v in range(4):
 for c in range(2):
  n=5+c+7*v; new=next(raw.glob(f'{n:02d}_*.png'));old=next((prev/raw.name).glob(f'{n:02d}_*.png'));orange=next((prev/raw.name).glob(f'{1+c*2+7*v:02d}_*.png'))
  files[c,v]=(orange,old,new)
  with Image.open(new) as i,Image.open(old) as j:
   assert i.size==j.size==(1200,1080); assert max(x[1] for x in ImageChops.difference(i.convert('RGB'),j.convert('RGB')).getextrema())>8
W,H=3980,2570;v=group('paper',rect(0,0,W,H,'#f7f7f4'));v+=group('header',text(64,128,'P06',90,ink,700,-2)+dot(296,99,13,'#E86A2A')+text(353,119,'石墨黑与冷钛银  /  配色调整',70,ink,700)+text(W-66,115,'CMF STUDY    /    V03',46,dim,500,3,'end')+rect(64,182,W-128,3,'#c8cdcf'))
for i,label in enumerate(['握持面','磁吸面','插头装饰环','支架开启槽']):
 x=64+i*968;v+=group('view_'+str(i),text(x,278,'0'+str(i+1),42,dim,500)+text(x+87,279,label,47,ink,600))
for c,name in enumerate(['A    石墨黑','C    冷钛银']):
 y=340+c*1040;cc='#4997D6' if c else '#63D9E6';v+=group('row_'+str(c),text(64,y+61,name,63,ink,700)+dot(536,y+40,29,cc)+text(599,y+58,['青色   #63D9E6','赛博蓝   #4997D6'][c],49,ink,500)+dot(1390,y+40,29,['#1E2227','#29313C'][c])+text(1450,y+58,['深炭黑编织线   /   沿用 V02','青灰编织线与接头   #29313C'][c],46,dim)+text(W-66,y+58,['GRAPHITE','TITANIUM'][c],38,dim,500,4,'end'))
 for i in range(4):v+=group(f'photo_{c}_{i}',photo(files[c,i][2],64+i*968,y+115,948,853.2))
v+=group('caption',rect(64,2435,W-128,3,'#c8cdcf')+text(64,2518,'色号为材质输入参考。磁吸印环、支架、数显、机位与灯光沿用 V02。',42,dim)+text(W-66,2515,'A  +  C     /     COLOR REVIEW',35,dim,500,3,'end'))
render('P06_V03_AC',W,H,v)
images=ET.parse(P/'P06_V03_AC.svg').findall('.//{http://www.w3.org/2000/svg}image');assert len(images)==8
for image,k in zip(images,sorted(files)):assert base64.b64decode(image.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==files[k][2].read_bytes()
assets=[[[os.path.relpath(f,P).replace(chr(92),'/') for f in files[c,i]]for i in range(4)] for c in range(2)]
css=(prev/'02_制作记录'/'review.template.html').read_text(encoding='utf-8-sig').split('</style>')[0].replace('P06 V02','P06 V03')
html=css+'''</style></head><body><main><header><h1>P06<span>•</span>石墨黑与冷钛银</h1><small>CMF STUDY　/　V03</small></header>
<nav><div class="row" id="variants" aria-label="选择机身"></div><div class="row" id="views" aria-label="选择机位"></div></nav>
<div class="flex"><select id="mode" aria-label="对比方式"><option value="1">V02 独立色 vs. V03</option><option value="0">V02 信号橙 vs. V03</option><option value="2">V03 石墨黑 vs. 冷钛银</option></select><div id="meta"></div></div>
<div id="pair"><figure><figcaption></figcaption><a target="_blank" rel="noopener"><img></a></figure><figure><figcaption></figcaption><a target="_blank" rel="noopener"><img></a></figure></div>
<footer><span>点击图片查看原片　/　键盘 ← → 切换机位</span><div class="row"><a href="P06_V03_AC.png">V03 总览</a><a href="../V02/P06_V02_Compare.html">V02 四色对照</a></div></footer></main>
<script>
const data=__ASSETS__, $=s=>document.querySelector(s),mode=$('#mode'), colors=['A 石墨黑','C 冷钛银'],views=['握持面','磁吸面','插头装饰环','支架开启槽'], tones=[['信号橙','浅钛金','青色 #63D9E6'],['信号橙','冰蓝','赛博蓝 #4997D6']], hues=[['#E86A2A','#C5B598','#63D9E6'],['#E86A2A','#91B9D2','#4997D6']];let c=0,v=2;
function nav(id,items,fn){items.forEach((name,i)=>{let b=document.createElement('button');b.textContent=name;b.onclick=()=>{fn(i);show()};$(id).append(b)})}
nav('#variants',colors,i=>{c=i;if(mode.value==='2')mode.value='1'});nav('#views',views,i=>v=i);mode.onchange=show;
function show(){let m=+mode.value;document.querySelectorAll('#variants button').forEach((b,i)=>b.setAttribute('aria-pressed',m===2||i===c));document.querySelectorAll('#views button').forEach((b,i)=>b.setAttribute('aria-pressed',i===v));$('#meta').textContent=m===2?'V03　/　两款新配色':c===0?'深炭黑编织线不变，仅调整点缀色':'编织线与接头：钛灰 → 青灰 #29313C';
document.querySelectorAll('figure').forEach((fig,j)=>{const a=m===2?j:c,k=j===1?2:m,src=data[a][v][k],label=(k===2?'V03　':'V02　')+colors[a]+'　/　'+tones[a][k];fig.querySelector('figcaption').innerHTML=`<span><i style="background:${hues[a][k]}"></i>${label}</span><small>↗</small>`;fig.querySelector('a').href=src;fig.querySelector('img').src=src;fig.querySelector('img').alt=label+' '+views[v]})}
document.addEventListener('keydown',e=>{if(e.target===mode||!['ArrowLeft','ArrowRight'].includes(e.key))return;v=(v+(e.key==='ArrowLeft'?3:1))%4;show()});show();
</script></body></html>'''.replace('__ASSETS__',json.dumps(assets,ensure_ascii=False))
(P/'P06_V03_Compare.html').write_text(html,encoding='utf8');print('PASS: 8 originals and embedded images / previous project unchanged')
