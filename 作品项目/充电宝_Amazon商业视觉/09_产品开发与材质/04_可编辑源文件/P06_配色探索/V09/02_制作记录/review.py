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

sets=[(P,33),(P,29),(P.parent/'V08',29),(prev,6)]
files=[[next((p/raw.name).glob(f'{start+i*(7 if p==prev else 1):02}_*.png')) for i in range(4)] for p,start in sets]
for i,row in enumerate(files):
 for j,f in enumerate(row):
  with Image.open(f) as im:
   assert im.size==(1200,1080) and ('Body','Contact','Band','Notch')[j] in f.stem
   assert ImageStat.Stat(im.convert('RGB')).stddev[0]>9
   if i==0 and j<2:assert min(im.convert('RGB').getpixel((0,0)))>245
hero=Image.new('RGB',(2400,1080),'white')
for i in range(2):hero.paste(Image.open(files[0][i]).convert('RGB'),(i*1200,0))
hero.resize((1400,630),Image.Resampling.LANCZOS).save(P/'P06_V09_RoseGold.jpg',quality=96,subsampling=0)
names=['G  浅玫瑰金','G  浅玫瑰金','G  浅粉红','C  冷钛银'];notes=['白底柔光','原棚光','原棚光','原棚光'];vers=['V09','V09','V08','V02'];cols=['#E3BDBB','#E3BDBB','#D6A8A8','#ABB5C0'];views=['握持面','磁吸面','插头装饰环','支架开启槽']
W,H=3560,3270
v=group('paper',rect(0,0,W,H,'#f8f8f6'))+group('header',text(58,108,'P06',76,ink,700)+dot(263,82,12,'#E86A2A')+text(322,102,'浅玫瑰金   /   光线与配色对照',60,ink,700)+text(W-60,100,'CMF STUDY   /   V09',37,dim,500,3,'end')+rect(60,158,W-120,3,'#c8cdcf'))
for j,t in enumerate(views):v+=group('view_'+str(j),text(440+770*j,247,'0'+str(j+1)+'    '+t,43,ink,600))
for i,row in enumerate(files):
 y=300+i*724;v+=group(f'row_{i}',dot(80,y+225,25,cols[i])+text(135,y+241,vers[i],42,dim,600)+text(55,y+337,names[i],51,ink,700)+text(55,y+416,notes[i],42,dim))
 for j,f in enumerate(row):v+=group(f'photo_{i}_{j}',photo(f,440+770*j,y,750,675))
v+=group('footer',rect(60,H-107,W-120,3,'#c8cdcf')+text(60,H-39,'第一、二行使用相同材质。比较机身颜色时，请看第二至第四行。',37,dim)+text(W-60,H-39,'ROSE GOLD    /    G',32,dim,500,4,'end'))
render('P06_V09_Review',W,H,v)
images=ET.parse(P/'P06_V09_Review.svg').findall('.//{http://www.w3.org/2000/svg}image');assert len(images)==16
for image,f in zip(images,sum(files,[])):assert base64.b64decode(image.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
print('PASS 16 original images with matching SVG, source V02 unchanged')

assets=[[os.path.relpath(f,P).replace(chr(92),'/') for f in row]for row in files]
template=(prev/'02_制作记录'/'review.template.html').read_text(encoding='utf-8-sig');css=template.split('</style>')[0].replace('P06 V02 ｜ 整机配色对照','P06 V09 ｜ 浅玫瑰金');pair=template[template.index('<div id="pair"'):template.index('<div id="note"')]
html=css+'''</style></head><body><main><header><h1>P06<span>•</span>浅玫瑰金</h1><small>CMF STUDY　/　V09</small></header>
<nav><div class="row" id="views" aria-label="选择机位"></div><select id="mode" aria-label="选择对照"><option>浅玫瑰金：白底柔光与原棚光</option><option>原棚光：冷钛银与浅玫瑰金</option><option>原棚光：浅粉红与浅玫瑰金</option></select></nav>'''+pair+'''<footer><span>点击图片查看原片　/　键盘 ← → 切换机位</span><div class="row"><a href="P06_V09_Review.png">全部对照</a><a href="P06_V09_RoseGold.jpg">白底双面</a></div></footer></main>
<script>
const [files,labels,cols,views]=__DATA__,pairs=[[0,1],[3,1],[2,1]],mode=document.querySelector('#mode');let v=0;
views.forEach((label,i)=>{const b=document.createElement('button');b.textContent=label;b.onclick=()=>{v=i;show()};document.querySelector('#views').append(b)});
function show(){document.querySelectorAll('#views button').forEach((b,i)=>b.setAttribute('aria-pressed',i===v));document.querySelectorAll('figure').forEach((fig,j)=>{const k=pairs[mode.selectedIndex][j],f=files[k][v];fig.querySelector('figcaption').innerHTML=`<span><i style="background:${cols[k]}"></i>${labels[k]}</span><small>↗</small>`;fig.querySelector('a').href=f;const im=fig.querySelector('img');im.alt=labels[k]+' / '+views[v];im.src=f})}
mode.onchange=show;document.addEventListener('keydown',e=>{if(e.target===mode||!['ArrowLeft','ArrowRight'].includes(e.key))return;v=(v+(e.key==='ArrowLeft'?3:1))%4;show()});show();
</script></body></html>'''.replace('__DATA__',json.dumps([assets,[f'{vers[i]}　{names[i]}  /  {notes[i]}' for i in range(4)],cols,views],ensure_ascii=False))
(P/'P06_V09_Compare.html').write_text(html,encoding='utf8')
