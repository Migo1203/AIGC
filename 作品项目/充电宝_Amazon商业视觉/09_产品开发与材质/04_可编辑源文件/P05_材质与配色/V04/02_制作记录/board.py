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


labels={1:('握持面','精密微砂缎面'),2:('握持曲面','转角与侧边过渡'),3:('磁吸接触面','同色系深灰细环'),4:('折叠支架','细喷砂与开启槽'),5:('侧边数显','深色玻璃与按键'),6:('挂绳与接头','V02 编织与包胶')}
def card(name,heading,ids,footer):
 w=2552;h=300+1212*(len(ids)//2);v=group('paper',rect(0,0,w,h,'#f7f7f4'))
 v+=group('title',text(44,110,'P05',72,ink,700,-3)+dot(215,87,10,hot)+text(265,105,heading,59,ink,700)+text(w-46,105,'GRAPHITE   /   V04',39,dim,500,3,'end')+rect(44,160,w-88,2,'#c5c8ca'))
 files=[]
 for j,i in enumerate(ids):
  f=next(raw.glob(f'{i:02d}_*.png'));files.append(f);x=44+1264*(j%2);y=178+(j//2)*1212;title,desc=labels[i]
  with Image.open(f) as im:assert im.size==(1200,1080);im.verify()
  g=text(x+2,y+71,f'{i:02d}',44,hot,700)+text(x+90,y+71,title,48,ink,700)+text(x+1195,y+70,desc,37,dim,400,0,'end')+photo(f,x,y+108,1200,1080)
  v+=group('view_'+str(i),g)
 v+=group('footer',text(44,h-55,footer,36,dim)+text(w-44,h-55,'CBCA    /    STUDIO',32,dim,500,2,'end'))
 n='P05_V04_'+name;render(n,w,h,v)
 imgs=ET.parse(P/(n+'.svg')).findall('.//{http://www.w3.org/2000/svg}image');assert len(imgs)==len(ids)
 for el,f in zip(imgs,files):assert base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
 print('PASS embedded full PNGs',n,len(files))
if 'Detail' not in sys.argv:card('Body','石墨黑  /  整机双面',[1,3],'同一机身，原棚光。切换机位展示两面，未做镜像。')
if 'Body' not in sys.argv:card('Detail','石墨黑  /  局部细节',[2,6,4,5],'保留信号橙装饰环、闭合支架和原侧屏比例。')

