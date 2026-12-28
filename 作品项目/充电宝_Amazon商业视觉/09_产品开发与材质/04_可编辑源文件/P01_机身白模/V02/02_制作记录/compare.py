import sys,subprocess,base64,os,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageStat
P=Path(__file__).resolve().parents[1]; raw=P/'01_六视角'; svgs=png=P/'03_曲面对照'; tmp=P/'02_制作记录'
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
w,h=1920,1840
ims=sorted(raw.glob('0?_*.png')); assert len(ims)==6
for f in ims:
 im=Image.open(f);assert im.size==(1080,1350) and im.mode=='RGBA'; x,y,r,b=im.getbbox();print(f.name,(x,y,r,b)); assert x>6 and y>6 and r<1074 and b<1344
bg='#22272b';white='#f6f5f0';orange='#ff833d';mut='#bbc2c6';dark='#20272a';gray='#59636a'
def tx(x,y,v,s,c=white,wt=400,k=0,an='start'):return text(x,y,v,s,c,wt,k,an)
def path(d,c,width,fill='none'):return f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
v='''<defs><radialGradient id="slate" cx="31%" cy="40%" r="72%"><stop stop-color="#48515a"/><stop offset=".7" stop-color="#242a30"/><stop offset="1" stop-color="#1d2227"/></radialGradient><linearGradient id="mist" x1="0.1" y1="0" x2=".84" y2=".92"><stop stop-color="#eef0f1"/><stop offset="1" stop-color="#ced3d7"/></linearGradient><radialGradient id="float"><stop stop-color="#05090e" stop-opacity=".48"/><stop offset="1" stop-color="#05090e" stop-opacity="0"/></radialGradient></defs>'''

v+=group('background',rect(0,0,w,h,'url(#slate)')+rect(0,1182,w,h-1182,'url(#mist)'))
v+=group('title',tx(82,100,'P01',58,white,700,-2)+dot(211,88,7,orange)+tx(252,96,'握持曲面对照',41,white,700)+tx(1836,95,'FORM STUDY     /     GRIP',28,mut,400,3,'end')+rect(84,147,1752,1,'#727b82')+rect(960,216,1,874,'#555e66'))
old=P.parent/'V01';
for i,(x,f,caption) in enumerate([(504,old,'原始曲面'),(1416,P,'加强两侧收弧')]):
 b=f'<ellipse cx="{x}" cy="1018" rx="272" ry="36" fill="url(#float)"/>'+photo(f/'01_六视角'/'06_Grip45.png',x-378,142,756,945)
 b+=tx(x-56,1111,'V0'+str(i+1),39,orange if i else white,700,0,'end')+tx(x-20,1110,caption,34,white);v+=group('form'+str(i+1),b)
accent='#d45019';prior='#53616c'
def dash(d):return path(d,prior,4).replace('<path ','<path stroke-dasharray="12 10" ')
v+=group('legend',tx(85,1285,'机身中段横截面',43,dark,700)+tx(448,1282,'/   Z = 0 mm',27,gray,400,2)+dash('M1375 1272 h88')+tx(1487,1282,'V01',31,prior,700)+path('M1625 1272 h88',accent,6)+tx(1737,1282,'V02',31,accent,700))
a,b=[json.loads((p/'02_制作记录'/'profile.json').read_text(encoding='utf-8-sig'))['back'] for p in (old,P)]
sc=24;mid=960;bottom=1712
X=lambda x:mid+sc*x
Y=lambda y:bottom-sc*y
def line(points):return 'M'+' L'.join('%.2f %.2f'%(X(x),Y(y)) for x,y in points)
for sign in (-1,1):
 before,after=[[(sign*x,y) for x,y in ary] for ary in (a,b)]
 v+=group('shoulder'+str(sign),path(line(before+after[::-1])+'Z','none',0,'#ffcba5')+dash(line(before))+path(line(after),accent,6)+path(line([(sign*34,1.75),(sign*34,-.25)]),prior,5))
v+=group('land',path(line([(-13,9.6),(13,9.6)]),prior,5)+rect(X(-13),1378,1.8,85,gray)+rect(X(13),1378,1.8,85,gray)+rect(X(-13),1400,138,2,gray)+rect(X(13)-138,1400,138,2,gray)+tx(mid,1411,'中央平面  26 mm',32,dark,400,0,'middle')+dot(X(-13),Y(9.6),6,prior)+dot(X(13),Y(9.6),6,prior))
v+=group('note',tx(mid,1612,'距中线 28 mm 处，背面向内收约 0.81 mm',36,dark,700,0,'middle')+tx(mid,1672,'两侧对称，中央厚度不变。',31,gray,400,0,'middle')+rect(84,1750,1752,1,'#b3bdc3')+tx(87,1806,'仅显示背面至侧边的轮廓，横纵等比例。',26,gray)+tx(1833,1806,'68 × 108 × 19.2 mm',29,gray,400,1,'end'))
render('Grip_Compare',w,h,v)
