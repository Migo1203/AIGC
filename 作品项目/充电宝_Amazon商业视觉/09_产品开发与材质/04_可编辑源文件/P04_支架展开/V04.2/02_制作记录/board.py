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
        run=subprocess.run([edge,'--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',f'--user-data-dir={u}',f'--window-size={w},{h}','--virtual-time-budget=2000',f'--screenshot={dest}',svg.as_uri()],timeout=120,capture_output=True)
        for _ in range(150):
            if dest.exists() and dest.stat().st_size>1000:
                try:
                    Image.open(dest).verify();dst.write_bytes(dest.read_bytes());break
                except Exception:pass
            time.sleep(.15)
        else:print(run.stderr.decode('utf8','replace')[-800:]);raise Exception('render failed')
    im=Image.open(dst).convert('RGB'); assert im.size==(w,h); print(n,im.size,ImageStat.Stat(im).stddev); im.thumbnail((1160,1000),Image.Resampling.LANCZOS); im.save(tmp/(n+'_preview.jpg'),quality=94)


n='P04_V04_2_Upright';w,h=2890,1570
v=group('paper',rect(0,0,w,h,'#f6f7f7'))
v+=group('header',text(71,118,'P04',68,ink,700,-2)+dot(228,101,9,hot)+text(271,112,'机身竖放  /  横屏居中',51,ink,700)+text(w-64,110,'KICKSTAND     /     V04.2',37,dim,400,3,'end'))
files=[raw/'01_Standby.png',raw/'02_Back.png']
for i,(title,caption) in enumerate([('正面视角','手机左右各伸出 41.5 mm'),('背面视角','机身底部与支架共同支撑')]):
 x=1450*i
 with Image.open(files[i]) as im:assert im.size==(1440,1152);im.verify()
 v+=group('view_'+str(i+1),photo(files[i],x,184,1440,1152)+text(x+60,1418,'0'+str(i+1),44,hot,700)+text(x+146,1418,title,44,ink,700)+text(x+1364,1415,caption,35,dim,400,0,'end'))
v+=group('note',rect(62,h-89,w-124,2,'#d4d9dc')+text(66,h-30,'支架展开 45°     /     屏幕与桌面夹角 54.5°',32,dim)+text(w-65,h-30,'同一摆位  ·  自带线保持收纳',32,dim,400,0,'end'))
render(n,w,h,v)
embedded=ET.parse(svgs/(n+'.svg')).findall('.//{http://www.w3.org/2000/svg}image');assert len(embedded)==2
for el,f in zip(embedded,files):assert base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
print('Two views verified')

