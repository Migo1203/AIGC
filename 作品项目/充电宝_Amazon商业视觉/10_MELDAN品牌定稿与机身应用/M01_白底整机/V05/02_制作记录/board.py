import sys,subprocess,base64,os,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageStat
P=Path(__file__).resolve().parents[1]; raw=P/'01_渲染'; svgs=P; png=P; tmp=P/'02_制作记录'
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
    im=Image.open(dst).convert('RGB'); assert im.size==(w,h); print(n,im.size,ImageStat.Stat(im).stddev); im.thumbnail((1450,1300),Image.Resampling.LANCZOS); im.save(tmp/(n+'_preview.jpg'),quality=94)




from PIL import ImageOps
R=P/'01_验证渲染';A=P/'03_品牌资产';ink='#22272B';paper='#F3F1EC';W=1960;H=1620
v=rect(0,0,W,H,paper)
logo=(A/'MELDAN_V12_Graphite.svg').read_text(encoding='utf-8').split('</title>')[1].split('</svg>')[0];v+=group('title','<g transform="translate(54 38) scale(.64)">'+logo+'</g>'+text(480,93,'石墨黑   /   浅灰印刷验证',37,ink,500)+text(1900,89,'M01    /    V05',26,dim,500,3,'end')+rect(58,142,1844,2,'#bbbcb8'))
def shot(i,x,y,w):
 f=R/(str(i)+'_Graphite.png');im=Image.open(f);assert im.mode=='RGBA';im.thumbnail((w,w),Image.Resampling.LANCZOS);out=tmp/f'proof_{i}.png';im.save(out);return group('view'+str(i),rect(x,y,w,w,'white')+photo(out,x,y,w,w))
def label(x,y,n,t):return text(x,y,n,26,'#b05121',600,2)+text(x+70,y,t,27,ink,500)
v+=shot(14,58,191,994)+label(60,1239,'14','磁吸收纳   /   2600 px 原片')
v+=shot(11,1074,191,828)+label(1076,1072,'11','独立背板')
v+=shot(13,1074,1111,405)+shot(16,1497,1111,405)+label(1076,1564,'13','接触面')+label(1499,1564,'16','支架展开')
im=Image.open(R/'14_Graphite.png');im.crop((959,889-34,1369,1045)).save(tmp/'macro.png');v+=group('compare',photo(tmp/'macro.png',58,1283,606,281)+text(698,1341,'V12   /   100%',32,ink,700)+text(698,1404,'浅灰字标 · 背板居中',26,dim)+text(698,1460,'18.75 × 3.32 mm',25,ink,500)+text(698,1517,'模型尺寸',22,dim));render('MELDAN_V05_Proof',W,H,v)
