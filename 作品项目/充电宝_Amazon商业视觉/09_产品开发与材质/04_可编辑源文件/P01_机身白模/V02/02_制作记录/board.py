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
w,h=2200,2240
ims=sorted(raw.glob('0?_*.png')); assert len(ims)==6
for f in ims:
 im=Image.open(f);assert im.size==(1080,1350) and im.mode=='RGBA'; x,y,r,b=im.getbbox();print(f.name,(x,y,r,b)); assert x>6 and y>6 and r<1074 and b<1344
bg='#22272b';white='#f6f5f0';orange='#ff833d';mut='#bbc2c6';dark='#20272a';gray='#59636a'
def tx(x,y,v,s,c=white,wt=400,k=0,an='start'):return text(x,y,v,s,c,wt,k,an)
def path(d,c,width,fill='none'):return f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
v='''<defs><radialGradient id="slate" cx="31%" cy="40%" r="72%"><stop stop-color="#48515a"/><stop offset=".7" stop-color="#242a30"/><stop offset="1" stop-color="#1d2227"/></radialGradient><linearGradient id="mist" x1="0.1" y1="0" x2=".84" y2=".92"><stop stop-color="#eef0f1"/><stop offset="1" stop-color="#ced3d7"/></linearGradient><radialGradient id="float"><stop stop-color="#05090e" stop-opacity=".48"/><stop offset="1" stop-color="#05090e" stop-opacity="0"/></radialGradient></defs>'''
v+=group('backdrops',rect(0,0,w,h,'url(#mist)')+rect(0,0,w,1210,'url(#slate)'))
v+=group('title',tx(90,111,'P01',64,white,700,-2)+dot(229,101,8,orange)+tx(278,105,'机身白模',43,white,700)+tx(501,103,'/   MAGNETIC POWER BANK',29,mut,400,2)+tx(2105,103,'FORM STUDY     /     V02',31,white,400,2,'end')+rect(92,164,2016,1,'#727b82'))
for i,(x,cn) in enumerate([(395,'平整磁吸面'),(1040,'弧形握持背面')]):
 b=f'<ellipse cx="{x}" cy="1042" rx="266" ry="37" fill="url(#float)"/>'+photo(ims[i+4],x-378,162,756,945);b+=tx(x,1135,'0'+str(i+5)+'    /    '+cn+'   45°',33,white,400,0,'middle');v+=group('perspective'+str(i+5),b)
# Actual mid-height profile in mm: +Y up. Inset plate and lower lip.
prof=json.loads((tmp/'profile.json').read_text());back=prof['back'];xmid,ymid,sc=1777,497,8.88
coords=[(-x,y) for x,y in back]+list(reversed(back))+[(34,-7.35)];coords+=[(32.87+1.13*math.cos(math.pi/2*i/16),-7.35-1.13*math.sin(math.pi/2*i/16)) for i in range(1,17)];coords+= [(-32.87,-8.48)]+[(-32.87-1.13*math.sin(math.pi/2*i/16),-7.35-1.13*math.cos(math.pi/2*i/16)) for i in range(1,17)]
def draw(q):return 'M'+' L'.join('%.2f %.2f'%(xmid+sc*x,ymid-sc*y) for x,y in q)
line=path(draw(coords)+' Z','#b9c6cb',2.7,'#38424b')+path(draw(coords[:len(back)*2]),white,5.4)+path(draw([(-32.47,-9.6),(32.47,-9.6)]),white,5)+path(draw([(-10.88,9.7),(10.88,9.7)]),orange,6)
line+=tx(xmid,362,'支架预留   32%',28,orange,400,0,'middle')+tx(xmid,645,'平整接触面',28,mut,400,0,'middle')
line+=tx(1474,260,'握持横截面',40,white,700)+tx(2080,257,'SECTION',24,mut,400,3,'end')
line+=rect(1474,715,610,1,'#5f6870')+tx(1474,793,'试模尺寸   /   mm',30,mut)+tx(1470,890,'68 × 108 × 19.2',71,white,700,-2)+tx(1474,949,'宽 × 高 × 厚，未计入占位片',28,mut)+tx(1474,1075,'两侧加深收弧，中央仍留平。',32,white)+tx(1474,1131,'灰色区域仅表示支架与侧屏位置。',30,mut)
v+=group('cross-section',rect(1387,221,1,923,'#616b70')+line)
v+=group('ortho-title',tx(90,1311,'正交视图',42,dark,700)+tx(329,1308,'/   SAME SCALE',27,gray,400,2)+dot(1580,1298,8,'#d6601f')+tx(1610,1308,'右下挂绳预留位置，非实际开孔',30,gray))
for i,(cx,cn) in enumerate([(393,'正面'),(1008,'背面'),(1505,'左侧'),(1907,'右侧')]):
 hh=825;ww=hh*.8; top=1321; pix=hh/127
 b=photo(ims[i],cx-ww/2,top,ww,hh)+tx(cx,2180,'0'+str(i+1)+'    /    '+cn,33,dark,400,0,'middle')
 if i==3:
  xx=cx-2.7*pix
  for z in (29,48.15):
   yy=top+hh/2+z*pix;b+=f'<circle cx="{xx}" cy="{yy}" r="13.5" stroke="#d6601f" stroke-width="3" fill="none"/>'+dot(xx,yy,3.8,'#d6601f')
 v+=group('ortho'+str(i+1),b)
render('P01_Review',w,h,v)

