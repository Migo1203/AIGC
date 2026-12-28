import sys,subprocess,base64,os,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageStat
P=Path(__file__).resolve().parents[1]; raw=P/'01_材质渲染'; svgs=P; png=P; tmp=P/'02_制作记录'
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



proof='proof' in sys.argv
if proof: raw=tmp;svgs=tmp;png=tmp
n='P05_V01_Graphite';w,h=3712,2696
v=group('paper',rect(0,0,w,h,'#f9f9f7'))
v+=group('title',text(58,123,'P05',77,ink,700,-2)+dot(239,101,10,hot)+text(290,116,'石墨黑   /   外壳材质对比',60,ink,700)+text(w-56,116,'CMF     /     FINISH STUDY     01',41,dim,400,4,'end'))
files=[]
for i,(cn,en) in enumerate([('柔雾哑光','SOFT MATTE'),('细砂缎面','SATIN GRAIN'),('高光亮釉','HIGH GLOSS')]):
 x=42+1214*i;k='ABC'[i];g=rect(x,194,1200,3,'#c5cbd1')+text(x+12,296,k,74,hot,700)+text(x+109,295,cn,63,ink,700)+text(x+1092,290,en,37,dim,400,2,'end')
 for j,t in enumerate(['Body','Detail']):
  f=raw/(k+'_'+t+'.png');files.append(f)
  with Image.open(f) as im:
   assert im.size==((456,410) if proof else (1200,1080));im.verify()
  g+=group(k+'_'+t,photo(f,x,348+1094*j,1200,1080))
 v+=group('Finish_'+k,g)
v+=group('note',rect(50,2578,w-100,3,'#c5cbd1')+text(52,2652,'上排  /  整机姿态         下排  /  侧屏与握持曲面',42,dim,400)+text(w-55,2652,'同一底色、机位与灯光，金属支架和数显保持不变。',42,dim,400,0,'end'))
render(n,w,h,v)
embedded=ET.parse(svgs/(n+'.svg')).findall('.//{http://www.w3.org/2000/svg}image');assert len(embedded)==6
for el,f in zip(embedded,files):assert base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
print('Six views verified')

