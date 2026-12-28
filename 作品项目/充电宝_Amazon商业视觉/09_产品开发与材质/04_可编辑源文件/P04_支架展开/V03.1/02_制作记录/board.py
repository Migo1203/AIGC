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
prev=P.parent/'V03'/'01_结构审稿';name='P04_V03-V03_1';w,h=1960,1330
parts=[rect(0,0,w,h,paper),text(64,90,'支架内衬',53,ink,700),text(w-64,86,'P04    /    52 × 23 mm',32,dim,500,0,'end')]
images=[]
for i,folder in enumerate([prev,raw]):
    x=64+932*i;label=['V03','V03.1'][i];accent=[dim,'#c35218'][i];parts.append(group(label,rect(x,142,8,37,accent)+text(x+24,174,label,37,accent,700)+text(x+165,174,['圆角矩形','弧形内衬'][i],35,ink,500)))
    for k,(f,y,height,top) in enumerate([(raw/('Macro_V03_1.png' if i else 'Macro_V03.png'),210,500,116),(folder/'D04_Lift.png',738,449,144)]):
        im=Image.open(f).convert('RGB');assert im.size==(1600,1280) and min(ImageStat.Stat(im).stddev)>10
        ident='panel'+str(i)+str(k);crop='clip_'+ident
        parts.append(f'<defs><clipPath id="{crop}">'+rect(x,y,900,height,ink)+'</clipPath></defs>'+f'<g id="{ident}" clip-path="url(#{crop})">'+photo(f,x,y-top,900,720)+'</g>');images.append(f)
parts.append(text(64,1269,'上排：展开 72°，看内衬轮廓',32,dim)+text(996,1269,'下排：支架闭合，核对橙色露出范围',32,dim))
render(name,w,h,''.join(parts));tree=ET.parse(P/(name+'.svg'));embedded=tree.findall('.//{http://www.w3.org/2000/svg}image');assert len(embedded)==len(images)==4
for f,el in zip(images,embedded):assert base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
print('Four source images verified')
