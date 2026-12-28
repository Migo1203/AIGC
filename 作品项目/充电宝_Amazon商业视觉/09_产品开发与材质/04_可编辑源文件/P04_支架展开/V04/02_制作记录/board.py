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


proof='proof' in sys.argv
if proof:png=tmp;svgs=tmp;raw=tmp
names=['01_Open','02_Portrait','03_Landscape','04_Wired','05_Connector','06_Screen']
labels=['支架独立展开','竖屏磁吸支撑','横屏磁吸支撑','横屏支撑与有线连接','USB-C 接口特写','横屏有线连接 · 正面']
meta=['54°','55°','72°','72°','72°','72°']
sub=['机身底部与支架着地','屏幕与桌面 52.0°','屏幕与桌面 66.7°','USB-C 弯头从侧面接入','与第 4 帧为同一姿态','与第 4 帧为同一姿态']
for name,indices,heading in [('P04_V04_Review',[0,1,2,3],'折叠支架  /  四种状态'),('P04_V04_Detail',[4,5],'横屏有线连接  /  两个视角')]:
 w=2890;h=184+len(indices)//2*1292+94
 v=group('paper',rect(0,0,w,h,'#f6f7f7'))
 v+=group('header',text(71,118,'P04',68,ink,700,-2)+dot(228,101,9,hot)+text(271,112,heading,51,ink,700)+text(w-64,110,'KICKSTAND     /     V04',37,dim,400,3,'end'))
 for pos,i in enumerate(indices):
  x=1450*(pos%2);y=184+1292*(pos//2);img=raw/(names[i]+'.png');im=Image.open(img);assert im.size==((489,391) if proof else (1440,1152)),im.size;im.verify()
  v+=group('view_'+str(i+1),photo(img,x,y,1440,1152)+text(x+60,y+1234,'0'+str(i+1),44,hot,700)+text(x+146,y+1234,labels[i],44,ink,700)+text(x+1084,y+1231,sub[i],32,dim,400,0,'end')+rect(x+1133,y+1192,2,46,'#c8cfd3')+text(x+1364,y+1234,meta[i],50,ink,600,0,'end'))
 v+=group('note',rect(62,h-89,w-124,2,'#d4d9dc')+text(66,h-30,'52 × 23 mm     /     132 mm  USB-C',31,dim,400,1)+text(w-65,h-30,'角度以支架闭合时为 0°，不代表屏幕与桌面的夹角。',32,dim,400,0,'end'))
 render(name,w,h,v)

 root=ET.parse(svgs/(name+'.svg'));embedded=root.findall('.//{http://www.w3.org/2000/svg}image');assert len(embedded)==len(indices)
 for i,el in zip(indices,embedded):assert base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==(raw/(names[i]+'.png')).read_bytes()
 print(name,'verified:',len(indices))
