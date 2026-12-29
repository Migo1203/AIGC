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

from PIL import ImageStat
import json,hashlib
prev=P.parent/'V02'; assert hashlib.sha256((prev/'P06_Color_V02.blend').read_bytes()).hexdigest()=='cbc0f662a59de504f64659931e29b0cf277da96e7b2a0933a1032a3e692ce7ea'
files=[[next(raw.glob(f'{29+2*i+c}_*.png')) for i in range(4)] for c in range(2)]
files += [[next((prev/raw.name).glob(f'{n+7*i:02d}_*.png'))for i in range(4)]for n in (2,6,3)]
for row in files:
 for f in row:
  with Image.open(f) as im:assert im.size==(1200,1080) and max(ImageStat.Stat(im.convert('RGB')).stddev)>10
W,H=3980,2580;v=group('paper',rect(0,0,W,H,'#f7f7f4'));v+=group('header',text(64,128,'P06',90,ink,700,-2)+dot(296,99,13,'#E86A2A')+text(353,119,'暖色系列   /   铜橙与勃艮第酒红',70,ink,700)+text(W-66,115,'CMF STUDY    /    V06',46,dim,500,3,'end')+rect(64,182,W-128,3,'#c8cdcf'))
for i,label in enumerate(['握持面','磁吸面','插头装饰环','支架开启槽']):
 x=64+i*968;v+=group('view_'+str(i),text(x,278,'0'+str(i+1),42,dim,500)+text(x+87,279,label,47,ink,600))
for c,name in enumerate(['E    铜橙','F    勃艮第酒红']):
 y=340+c*1040;swatches=[['#ED6720','#B84D18','#FFE6BD'],['#69161C','#491318','#E0B79A']][c];titles=['主色',['赤陶橙编织线','深酒红编织线'][c],['暖象牙色点缀','浅香槟色点缀'][c]]
 v+=group('row_'+str(c),text(64,y+61,name,63,ink,700)+''.join(dot(x,y+40,30,k)+text(x+62,y+58,t+'   '+k,46,dim,500)for x,k,t in zip((660,1330,2180),swatches,titles))+text(W-66,y+58,['ORANGE','BURGUNDY'][c],38,dim,500,4,'end'))
 for i in range(4):v+=group(f'photo_{c}_{i}',photo(files[c][i],64+i*968,y+115,948,853.2))
v+=group('caption',rect(64,2435,W-128,3,'#c8cdcf')+text(64,2518,'同一机位与棚光。色号为本次试色的材质参考，非品牌官方色号。',42,dim)+text(W-66,2515,'E  +  F     /     COLOR REVIEW',35,dim,500,3,'end'))
render('P06_V06_EF',W,H,v)
images=ET.parse(P/'P06_V06_EF.svg').findall('.//{http://www.w3.org/2000/svg}image');assert len(images)==8
for image,f in zip(images,files[0]+files[1]):assert base64.b64decode(image.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
files.extend([[P.parent/'V05'/raw.name/f.name for f in row] for row in files[:2]])
files.extend([[P.parent/'V04'/raw.name/f.name for f in row] for row in files[:2]])
assets=[[os.path.relpath(f,P).replace(chr(92),'/') for f in row]for row in files]
css=(prev/'02_制作记录'/'review.template.html').read_text(encoding='utf-8-sig').split('</style>')[0].replace('P06 V02','P06 V06')
html=css+'''select{font-weight:600;max-width:100%}figure{min-width:0}#quad{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:16px 0 26px}#quad a{display:block}#quad small{display:block;padding:6px 0}h2{font-size:17px;margin:32px 0 8px}@media(max-width:760px){#quad{grid-template-columns:repeat(2,1fr)}}
</style></head><body><main><header><h1>P06<span>•</span>暖色系列</h1><small>CMF STUDY　/　V06</small></header>
<nav><div class="row" id="views" aria-label="选择机位"></div><div class="row"><button id="orange">橙色前后</button><button id="wine">酒红前后</button><button id="reset">V06 两款</button></div></nav>
<div id="pair"><figure><figcaption><select aria-label="左侧配色"></select><small></small></figcaption><a target="_blank" rel="noopener"><img></a></figure><figure><figcaption><select aria-label="右侧配色"></select><small></small></figcaption><a target="_blank" rel="noopener"><img></a></figure></div>
<h2>同机位系列对照</h2><div id="quad"></div>
<footer><span>点击图片查看原片　/　← → 切换机位　/　A、D 待定</span><div class="row"><a href="P06_V06_EF.png">V06 总览</a><a href="../V02/P06_V02_Compare.html">V02 参照</a></div></footer></main>
<script>
const data=__ASSETS__, $=s=>document.querySelector(s),figs=document.querySelectorAll('figure'), colors=['E 铜橙 · V06','F 勃艮第酒红 · V06','B 暖瓷白 · V02','C 冷钛银 · V02 冰蓝','C 冷钛银 · V02 信号橙','E 低饱和橙 · V05','F 低饱和酒红 · V05','E 初版橙 · V04','F 初版酒红 · V04'],views=['握持面','磁吸面','插头装饰环','支架开启槽'], detail=['赤陶橙 / 暖象牙','深酒红 / 浅香槟','燕麦灰 / 信号橙','钛灰 / 冰蓝','钛灰 / 信号橙','赤陶橙 / 暖象牙','深酒红 / 浅香槟','焦橙 / 暖象牙','深酒红 / 浅香槟'];let v=0;
views.forEach((name,i)=>{let b=document.createElement('button');b.textContent=name;b.onclick=()=>{v=i;show()};$('#views').append(b)});
figs.forEach((fig,i)=>{const s=fig.querySelector('select');colors.forEach(t=>s.add(new Option(t)));s.selectedIndex=i;s.onchange=show});
$('#reset').onclick=()=>{figs.forEach((f,i)=>f.querySelector('select').selectedIndex=i);show()};
function pair(a,b){figs[0].querySelector('select').selectedIndex=a;figs[1].querySelector('select').selectedIndex=b;show()}document.getElementById('orange').onclick=()=>pair(5,0);document.getElementById('wine').onclick=()=>pair(6,1);
function show(){document.querySelectorAll('#views button').forEach((b,i)=>b.setAttribute('aria-pressed',i===v));figs.forEach(fig=>{let c=fig.querySelector('select').selectedIndex;fig.querySelector('a').href=fig.querySelector('img').src=data[c][v];fig.querySelector('img').alt=colors[c]+views[v];fig.querySelector('small').textContent=detail[c]});$('#quad').innerHTML=[2,3,0,1].map(i=>`<a target="_blank" rel="noopener" href="${data[i][v]}"><img alt="${colors[i]} ${views[v]}" src="${data[i][v]}"><small>${colors[i]}</small></a>`).join('')}
document.addEventListener('keydown',e=>{if(e.target.matches('select')||!['ArrowLeft','ArrowRight'].includes(e.key))return;v=(v+(e.key==='ArrowLeft'?3:1))%4;show()});show();
</script></body></html>'''.replace('__ASSETS__',json.dumps(assets,ensure_ascii=False))
(P/'P06_V06_Compare.html').write_text(html,encoding='utf8');print('PASS 8 E/F stills, 12 reference images and SVG')

for row in files[-2:]:
 for f in row:assert f.is_file()
w,h=3240,1790;v=group('bg',rect(0,0,w,h,'#f7f7f4'))+group('heading',text(62,110,'P06    /    饱和度恢复前后',66,ink,700)+text(w-63,106,'V05    →    V06',47,dim,500,2,'end')+rect(62,160,w-124,2,'#c8cdcf'))
for i,(n,t,col) in enumerate([(5,'E   低饱和橙  /  V05','#ED8650'),(0,'E   铜橙  /  V06','#ED6720'),(6,'F   低饱和酒红  /  V05','#693337'),(1,'F   勃艮第酒红  /  V06','#69161C')]):
 x=62+777*i+24*(i//2);v+=group('title'+str(i),dot(x+22,247,22,col)+text(x+72,264,t,47,ink,600))
 for r in (0,1):v+=group('img'+str(i)+str(r),photo(files[n][r],x,320+700*r,758,682.2))
render('P06_V06_BeforeAfter',w,h,v)
for i in range(2):
 for j in range(2):
  sat=[round(ImageStat.Stat(Image.open(files[k][j]).convert('HSV').getchannel('S').crop((603,341,681,385))).mean[0]/2.55,1)for k in (i+5,i)];print('HSV saturation, same region',i,j,sat);assert sat[1]>sat[0]

