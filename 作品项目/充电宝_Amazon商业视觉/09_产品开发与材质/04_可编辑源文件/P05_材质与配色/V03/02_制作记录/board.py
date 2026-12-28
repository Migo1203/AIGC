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





def shot(i):
    if i==0: return P.parent/'V02'/'01_材质渲染'/'06_Braid.png'
    return next(raw.glob(f'{i:02d}_*.png'))
finishes=['A   精密金属细砂','B   工业微磨砂','C   精密微砂缎面']
def board(k,title,labels,ids,foot):
    n='P05_V03_'+k; cols=len(labels); rows=len(ids)//cols; w=cols*1224+72; h=196+rows*1228+113
    v=group('paper',rect(0,0,w,h,'#f7f7f4'))
    v+=group('masthead',text(48,119,'P05',76,ink,700,-3)+dot(227,93,11,hot)+text(281,115,title,66,ink,700)+text(w-50,111,'GRAPHITE   /   CMF     +     V03',39,dim,400,3,'end')+rect(48,178,w-96,2,'#bec4c9'))
    for j,i in enumerate(ids):
        f=shot(i); r,jj=divmod(j,cols); x=48+jj*1224; y=196+r*1228
        with Image.open(f) as im: assert im.size==(1200,1080);im.verify()
        rig='原棚光' if r==0 and i!=18 else '商业轮廓光'
        key=f'{i:02d}' if i else 'V02'
        g=rect(x,y+44,10,46,hot)+text(x+35,y+89,labels[jj],54,ink,700)+text(x+1192,y+86,rig+'   /   '+key,41,dim,400,0,'end')+photo(f,x,y+128,1200,1080)
        v+=group('shot_'+key,g)
    v+=group('note',text(48,h-50,foot,40,dim)+text(w-48,h-50,'P05     /     '+k.upper(),36,dim,400,3,'end'))
    render(n,w,h,v)
    imgs=ET.parse(svgs/(n+'.svg')).findall('.//{http://www.w3.org/2000/svg}image');assert len(imgs)==len(ids)
    for el,i in zip(imgs,ids):assert base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==shot(i).read_bytes()
    print(n, len(ids), 'embedded originals checked')
for cfg in [('Body','石墨黑  /  握持面整机',finishes,range(1,7),'横向看外壳与支架的明暗差，纵向看同一材质在两套灯光下的表现。'),('Detail','石墨黑  /  曲面近景',finishes,range(7,13),'观察侧屏上方的转角高光、表面颗粒和握持面的明暗过渡。'),('Ring','磁吸面  /  细环明暗',['银灰细环','同色系深灰细环'],[13,14,15,16],'固定 C 外壳与环宽，只改印环明暗。'),('Braid','编织线  /  收纳接头',['V02   原版','V03   增强纹理','V03   增强纹理'],[0,17,18],'左、中对比纹理变化；中、右对比灯光变化。保留信号橙装饰环。')]:
    if len(sys.argv)==1 or cfg[0] in sys.argv[1:]:board(*cfg)
