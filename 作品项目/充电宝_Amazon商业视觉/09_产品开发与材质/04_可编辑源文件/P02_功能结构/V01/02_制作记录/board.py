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

import json,math
w,h=2360,2110
ims=sorted(raw.glob('0?_*.png')); assert len(ims)==6
for f in ims:
 im=Image.open(f);assert im.size==(1480,1280) and im.mode=='RGBA'; x,y,r,b=im.getbbox();print(f.name,(x,y,r,b)); assert x>6 and y>6 and r<1474 and b<1274
bg='#22272b';white='#f6f5f0';orange='#ff833d';mut='#bbc2c6';dark='#20272a';gray='#59636a'
def tx(x,y,v,s,c=white,wt=400,k=0,an='start'):return text(x,y,v,s,c,wt,k,an)
def path(d,c,width,fill='none'):return f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
v='''<defs><radialGradient id="slate" cx="48%" cy="35%" r="72%"><stop stop-color="#48515a"/><stop offset=".7" stop-color="#242a30"/><stop offset="1" stop-color="#1d2227"/></radialGradient><linearGradient id="mist" x1="0.1" y1="0" x2=".84" y2=".92"><stop stop-color="#eef0f1"/><stop offset="1" stop-color="#ced3d7"/></linearGradient><radialGradient id="float"><stop stop-color="#05090e" stop-opacity=".48"/><stop offset="1" stop-color="#05090e" stop-opacity="0"/></radialGradient></defs>'''

v+=group('background',rect(0,0,w,h,'#f6f7f8')+rect(0,0,w,1292,'url(#mist)'))
v+=group('title',tx(91,111,'P02',62,dark,700,-2)+dot(228,98,8,'#ed6826')+tx(267,105,'功能结构',43,dark,700)+tx(501,104,'/   MAGNETIC POWER BANK',28,gray,400,2)+tx(2267,105,'GRAPHITE     /     V01',30,dark,400,2,'end')+rect(92,160,2176,2,'#b2bcc2'))
for i,(cx,title) in enumerate([(628,'磁吸面  /  左侧数显'),(1732,'握持面  /  闭合支架')]):
 f=ims[i+4];x,y,r,b=Image.open(f).getbbox();sc=924/(b-y);sx=cx+(-184 if i==0 else 170)
 v+=group('perspective'+str(i+1),f'<ellipse cx="{sx}" cy="1139" rx="374" ry="32" opacity=".44" fill="url(#float)"/>'+photo(f,cx-sc*(x+r)/2,205-sc*y,1480*sc,1280*sc)+tx(cx,1222,'0'+str(i+5)+'     '+title,34,dark,400,0,'middle'))
v+=group('subtitle',tx(91,1398,'正交视图',39,dark,700)+tx(315,1396,'/   ORTHOGRAPHIC',24,gray,400,2)+tx(2267,1396,'机身    68 × 108 × 19.2 mm      /      支架    21.76 mm',31,gray,400,0,'end'))
for i,(cx,n) in enumerate([(431,'正面'),(1256,'背面'),(1853,'左侧'),(2142,'右侧')]):
 f=ims[i];x,y,r,b=Image.open(f).getbbox();sc=511/(b-y)
 v+=group('ortho'+str(i+1),photo(f,cx-sc*(x+r)/2,1451-sc*y,1480*sc,1280*sc)+tx(cx,2041,'0'+str(i+1)+'   /   '+n,31,dark,400,0,'middle'))
render('P02_Review',w,h,v)
