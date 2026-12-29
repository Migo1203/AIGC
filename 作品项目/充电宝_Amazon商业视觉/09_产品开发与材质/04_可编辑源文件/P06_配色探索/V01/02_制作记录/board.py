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


files=sorted(raw.glob('*.png'));assert len(files)==8
labels=['石墨黑','暖瓷白','冷钛银','岩海蓝'];names=['GRAPHITE','PORCELAIN','TITANIUM','SLATE BLUE'];sw=['#32373d','#dfd7c8','#aab2bd','#446580']
w=4080;h=2276;v=group('paper',rect(0,0,w,h,'#f7f7f4'))
v+=group('header',text(51,125,'P06',97,ink,700,-3)+dot(274,94,13,'#e86a2a')+text(332,119,'机身配色   /   双面对照',73,ink,700)+text(w-52,114,'COLOR STUDY     /     01',49,dim,500,3,'end')+rect(52,179,w-104,3,'#c5c9c9'))
for i,label in enumerate(labels):
 x=52+i*1000
 v+=group('label_'+'ABCD'[i],dot(x+36,271,33,sw[i])+text(x+103,295,'ABCD'[i]+'   '+label,66,ink,700)+text(x+967,291,names[i],43,dim,500,2,'end'))
for j,f in enumerate(files):
 x=52+(j%4)*1000;y=353+(j//4)*905
 v+=group('frame_'+str(j+1),photo(f,x,y,976,878.4))
v+=group('caption',text(52,2220,'上排为握持面，下排为磁吸面。统一原棚光、深灰细环与黑色编织线。',46,dim)+text(w-52,2220,'P05 V04    /    STUDIO',42,dim,500,2,'end'))
n='P06_V01_Colors'; render(n,w,h,v)
imgs=ET.parse(P/(n+'.svg')).findall('.//{http://www.w3.org/2000/svg}image'); assert len(imgs)==8
for el,f in zip(imgs,files):assert base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
print('PASS embedded originals')
