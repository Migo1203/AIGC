import sys,subprocess,base64,os,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageStat
P=Path(__file__).resolve().parents[1]; raw=P/'01_结构审稿'; svgs=P; png=P; tmp=P/'02_制作记录'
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
names=['D01_Closed','D02_Concealed','D03_Inside','D04_Lift']
labels=['闭合比例','内藏转轴','展开内侧','开启槽']
notes=['52 × 23 mm','36°','72°','13.6 mm']
w,h=1960,1860
v=rect(0,0,w,h,paper)+rect(64,64,10,58,hot)+text(102,113,'折叠支架结构审稿',54,ink,700)+text(w-64,108,'P04    /    V02',36,ink,600,1,'end')
for i,n in enumerate(names):
    x=64+932*(i%2);y=184+824*(i//2);path=raw/(n+'.png')
    im=Image.open(path); assert im.size==(1600,1280) and min(ImageStat.Stat(im.convert('RGB')).stddev)>10
    part=photo(path,x,y,900,720)+text(x,y+776,n[:3],31,dim,600)+text(x+92,y+777,labels[i],34,ink,600)+text(x+900,y+776,notes[i],31,dim,500,0,'end')
    v+=group(n,part)
render('P04_V02_Review',w,h,v)
root=ET.parse(P/'P04_V02_Review.svg');imgs=root.findall('.//{http://www.w3.org/2000/svg}image');assert len(imgs)==4
for n,im in zip(names,imgs):assert base64.b64decode(im.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==(raw/(n+'.png')).read_bytes()
print('Four originals match embedded SVG')
