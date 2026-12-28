import sys,subprocess,base64,os,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageStat
P=Path(__file__).resolve().parents[1]; raw=P/'01_六视角'; svgs=P; png=P; tmp=P/'02_制作记录'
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
        run=subprocess.run([edge,'--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--user-data-dir={u}',f'--window-size={w},{h}','--virtual-time-budget=2000',f'--screenshot={dest}',svg.as_uri()],timeout=50,capture_output=True)
        for _ in range(150):
            if dest.exists() and dest.stat().st_size>1000:
                try:
                    Image.open(dest).verify();dst.write_bytes(dest.read_bytes());break
                except Exception:pass
            time.sleep(.15)
        else:print(run.stderr.decode('utf8','replace')[-800:]);raise Exception('render failed')
    im=Image.open(dst).convert('RGB'); assert im.size==(w,h); print(n,im.size,ImageStat.Stat(im).stddev); im.thumbnail((1160,1000),Image.Resampling.LANCZOS); im.save(tmp/(n[0]+'_preview.jpg'),quality=94)


w,h=1740,1350;v=rect(0,0,w,h,'#e9ecee');v+=group('Title',text(66,85,'P02',47,ink,700)+dot(185,73,6,hot)+text(212,83,'支架比例对照',36,ink,700)+text(1674,82,'BACK   /   1 : 1 COMPARISON',23,dim,400,2,'end')+rect(66,123,1608,1,'#bbc2c6'))
for i,(key,x,label,detail) in enumerate([('old',440,'V01.1    /    调整前','71.6 mm     ·     机身高度的 66.3%'),('a',1300,'V01.2    /    调整后','61.6 mm     ·     机身高度的 57.0%')]):
 b=photo(tmp/(key+'.png'),x-383.5,110,767,1040)+text(x,1180,label,36,ink,700,0,'middle')+text(x,1241,detail,30,dim,400,0,'middle');v+=group(key,b)
sc=1040/123;top=630-sc*31.5;new=630-sc*20.3
v+=group('difference',f'<path d="M534 {top} H870 V{new} H1206" fill="none" stroke="#dd6b32" stroke-width="2.5" stroke-dasharray="9 7"/>'+dot(534,top,5,hot)+dot(1206,new,5,hot)+text(856,(top+new)/2+12,'11.2 mm',26,ink,700,0,'end'))
v+=text(870,1309,'支架宽度保持 21.76 mm，底端下移 1.2 mm。',25,dim,400,0,'middle');render('P02_Stand_Compare',w,h,v)
f=Image.open(P/'01_审阅图'/'06_Grip33.png');a=Image.new('RGB',f.size,'#e9ecee');a.paste(f,mask=f.getchannel('A'));a.thumbnail((680,610));a.save(tmp/'back.jpg',quality=96)
