import sys,subprocess,base64,os,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageStat
P=Path(__file__).resolve().parents[1]; raw=P/'01_状态渲染'; svgs=P; png=P; tmp=P/'02_制作记录'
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



w,h=2240,1700;old=P.parent/'V01'/'01_状态渲染'
v='''<defs><linearGradient id="mat" x1="0" y1="0" x2=".32" y2="1"><stop stop-color="#f6f7f7"/><stop offset="1" stop-color="#d8dfe3"/></linearGradient><linearGradient id="grey" x1="0" y1="0" x2="0.9" y2="1"><stop stop-color="#c6cfd6"/><stop offset="1" stop-color="#e4e9eb"/></linearGradient></defs>'''
v+=group('BG',rect(0,0,w,h,'url(#mat)')+rect(0,158,w,705,'url(#grey)'))
v+=group('Header',text(78,103,'P03',57,ink,700,-2)+dot(210,91,7,hot)+text(255,100,'自带线细节对照',41,ink,700)+text(w-77,96,'USB-C    /    132 mm',30,dim,400,2,'end'))
for i,(path,n,sub) in enumerate([(old,'V01','48 股编织'),(raw,'V02','80 股编织')]):
 x=i*1120
 # The crop, magnification and cameras match across each row.
 for name,top,bottom,left,vert,side in [('B_Connector',158,863,x,224-432*.921,1440*.921),('C_Phone',870,1555,x-173,870-755*1.08,1440*1.08)]:
  k=n+name;v+=f'<defs><clipPath id="clip{k}">{rect(x,top,1120,bottom-top,ink)}</clipPath></defs><g id="{k}" clip-path="url(#clip{k})">'+photo(path/(name+'.png'),left,vert,side,side)+'</g>'
 v+=group(n,text(x+66,250,n,46,ink,700)+text(x+177,247,'/    '+sub,29,dim)+text(x+560,1641,('V01    /    连接原版','V02    /    下垂弧线')[i],33,ink,600,0,'middle'))
v+=rect(1117,158,6,1397,'#f7f9fa')+rect(0,863,2240,7,'#f7f9fa')
render('Cable_Compare',w,h,v)


