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
old=P.parent/'V01'/'01_材质渲染'
shots=['01_Grip','02_Shoulder','03_Contact','04_Stand','05_Display','06_Braid']
new=[raw/(k+'.png') for k in shots]
def makeboard(n,heading,caption,files,heads,details,footer):
 w=2496;h=2640;v=group('paper',rect(0,0,w,h,'#f8f8f6'))
 v+=group('header',text(48,103,'P05',68,ink,700,-2)+dot(208,83,9,hot)+text(252,99,heading,54,ink,700)+text(w-49,99,caption,34,dim,400,3,'end')+rect(44,155,w-88,2,'#c2c7cb'))
 for i,(f,title,sub) in enumerate(zip(files,heads,details)):
  x=40+(i%2)*1216;y=180+(i//2)*1202
  with Image.open(f) as im:
   assert proof or im.size==(1200,1080);im.verify()
  k,txt=title.split('|');g=text(x+12,y+63,k,45,hot,700)+text(x+132,y+63,txt,45,ink,700)+text(x+1180,y+60,sub,35,dim,400,0,'end')+photo(f,x,y+100,1200,1080)
  v+=group('view_'+str(i+1),g)
 v+=group('caption',text(50,2613,footer,33,dim,400)+text(w-50,2613,'GRAPHITE     /     V02',32,dim,400,2,'end'))
 render(n,w,h,v)
 imgs=ET.parse(svgs/(n+'.svg')).findall('.//{http://www.w3.org/2000/svg}image');assert len(imgs)==4
 for el,f in zip(imgs,files):assert base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
 print(n,'4 linked PNGs verified')
makeboard('P05_V02_Compare','握持曲面  /  材质前后对比','CMF   /   SURFACE STUDY', [old/'B_Body.png',new[0],old/'B_Detail.png',new[1]],['V01|细砂缎面 B','V02|柔雾缎面','V01|握持面近景','V02|握持面近景'],['原版','精修版','原版','精修版'],'同一机位、灯光和曝光，重点对比弧面高光、颗粒和侧边过渡。')
makeboard('P05_V02_Details','石墨黑  /  部件材质','CMF   /   COMPONENTS',new[2:],['03|磁吸接触面','04|折叠支架','05|侧屏与按键','06|挂绳与接头'],['柔雾面与银灰印环','同色系细喷砂金属','深黑玻璃与金属按键','尼龙编织与半哑光橙环'],'机身保持石墨黑，橙色仅用于接头圆环和支架内衬。')
