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


w,h=2400,1880
v='''<defs><linearGradient id="paper" x1="0" y1="0" x2="0.6" y2="1"><stop stop-color="#f7f8f8"/><stop offset="1" stop-color="#d6dce0"/></linearGradient><linearGradient id="lower" x1="0" y1="0" x2=".9" y2="1"><stop stop-color="#b9c3cb"/><stop offset="1" stop-color="#e4e8e9"/></linearGradient><clipPath id="port"><rect x="1200" y="1100" width="1200" height="780"/></clipPath></defs>'''
v+=group('paper',rect(0,0,w,h,'url(#paper)')+rect(0,1100,1200,780,'url(#lower)')+rect(1200,1100,1200,780,'#c2cbd1'))
v+=group('Heading',text(82,117,'P03',64,ink,700,-2)+dot(225,104,8,hot)+text(268,112,'自带线三态',44,ink,700)+text(585,108,'/   BUILT-IN USB-C',29,dim,400,3)+text(2315,110,'CABLE STUDY     /     V02',30,dim,400,3,'end')+rect(84,170,2232,2,'#c4cbd0'))
for i,(file,cx,title,sz) in enumerate([('A_Stowed',430,'挂绳收纳',632),('B_Free',1230,'拔出插头',656),('C_Phone',2010,'连接手机',716)]):
 f=raw/(file+'.png');a=Image.open(f);x,y,r,b=a.getbbox();assert min(x,y,1440-r,1440-b)>12;sc=sz/(b-y);label='ABC'[i];v+=group(label,photo(f,cx-sc*(x+r)/2,560-sc*(y+b)/2,1440*sc,1440*sc)+text(cx,1008,label+'    /    '+title,37,ink,600,0,'middle'))
v+=group('Connector',photo(raw/'B_Connector.png',0,1455-740*1.004,1440*1.004,1440*1.004)+text(78,1815,'04    /    L 形 USB-C 弯头',34,ink,600))
v+=group('Socket','<g clip-path="url(#port)">'+photo(raw/'C_Port.png',1200,1013,1200,1200)+'</g>'+text(1270,1815,'05    /    手机底部连接',34,ink,600))
render('P03_Review',w,h,v)
