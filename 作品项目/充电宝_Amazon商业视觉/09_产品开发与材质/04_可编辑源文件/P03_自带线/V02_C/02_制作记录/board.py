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


old=P.parent/'V02_AB'/'01_状态渲染'
def panel(letter,angle,x,y):
 f=(raw if letter=='C' else old)/(letter+'_'+angle+'.png')
 with Image.open(f) as im: assert im.size==(1320,870) and im.mode=='RGBA';im.verify()
 return group(letter+'_'+angle,rect(x,y,1320,870,'url(#mist)')+photo(f,x,y,1320,870))
def title(w,h,label,note):
 defs='''<defs><linearGradient id="mist" x1="0" y1="0" x2="0.8" y2="1"><stop stop-color="#bbc7d0"/><stop offset="1" stop-color="#e7ecee"/></linearGradient></defs>'''
 return defs+group('page',rect(0,0,w,h,'#f6f7f7')+rect(0,136,w,2,'#c8cfd3'))+group('title',text(68,93,'P03',60,ink,700,-1)+dot(206,78,8,hot)+text(246,91,label,51,ink,700)+text(w-64,88,note,37,dim,400,2,'end'))
w,h=2648,1120
v=title(w,h,'C   /   浅槽内移式','V02    /    USB-C    /    132 mm')
for i,(angle,label) in enumerate([('Side','06    /    侧下方'),('Underside','07    /    底面')]):
 x=i*1328;v+=panel('C',angle,x,138)+text(x+63,1080,label,37,ink,600)
render('Fusion_C',w,h,v)
w,h=3976,2040
v=title(w,h,'弯头收纳对比','V02    /    USB-C    /    132 mm')
for i,(letter,label,note) in enumerate([('A','精密嵌合式','浅槽，弯头贴近底面'),('B','半隐藏式','深槽，橙环靠近侧边'),('C','浅槽内移式','保留 A 的槽深，横向移至 B 的位置')]):
 x=i*1328;v+=group('label_'+letter,text(x+64,237,letter,63,hot,700)+text(x+145,234,label,50,ink,700)+text(x+1266,227,note,38,dim,400,0,'end'))
 for j,angle in enumerate(['Side','Underside']):v+=panel(letter,angle,x,292+878*j)
render('Dock_ABC',w,h,v)
