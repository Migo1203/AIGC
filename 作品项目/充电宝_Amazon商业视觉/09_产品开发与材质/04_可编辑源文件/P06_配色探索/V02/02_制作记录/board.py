import sys,subprocess,base64,os,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image,ImageStat
P=Path(__file__).resolve().parents[1]; raw=P/'01_配色渲染'; svgs=P; png=P; tmp=P/'02_制作记录'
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



from io import BytesIO
import hashlib
labels=['石墨黑','暖瓷白','冷钛银','岩海蓝'];en=['GRAPHITE','PORCELAIN','TITANIUM','SLATE BLUE']; main=['#30343A','#F1EEE7','#B8BFC7','#476781'];sec=['#1E2227','#C9C3B8','#858E99','#30495F'];alt=['#C5B598','#E86A2A','#91B9D2','#D7DFE3'];tone=['浅钛金','信号橙','冰蓝','雾银白'];orange='#E86A2A';base='#f7f7f4'
def shot(n):return next(raw.glob(f'{n:02d}_*.png'))
def crop(f,x,y,w,h,detail):
 if not detail:return photo(f,x,y,w,h)
 with Image.open(f) as im:
  im=im.convert('RGB').crop((0,220,1200,860));buf=BytesIO();im.save(buf,'PNG');src=base64.b64encode(buf.getvalue()).decode()
 return f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{src}"/>'
def make(kind):
 W=4000;H=2590 if kind else 3910;hh=480 if kind else 810
 title='插头装饰环与支架开启槽' if kind else '握持面与磁吸面';v=group('paper',rect(0,0,W,H,base));v+=group('header',text(60,126,'P06',90,ink,700,-2)+dot(287,98,13,orange)+text(343,119,title,76,ink,700)+text(3936,118,'CMF STUDY   /   V02     +     0'+str(kind+1),42,dim,500,3,'end')+rect(60,176,3880,3,'#ccd0d1'))
 v+=group('key',text(62,275,'配色',48,ink,700)+text(62,342,'主 / 副 / 点缀',36,dim))
 for i in range(4):
  x=274+i*922
  v+=group('color_'+str(i),text(x,278,'ABCD'[i]+'  '+labels[i],61,ink,700)+text(x+898,275,en[i],36,dim,500,2,'end')+''.join(dot(x+22+k*51,341,21,cl)for k,cl in enumerate([main[i],sec[i],alt[i]]))+text(x+166,355, ['深炭黑','燕麦灰','钛灰','深墨蓝'][i]+'  /  '+tone[i]+('   ·   两组共用' if i==1 else ''),39,dim))
 for r in range(4):
  y=411+r*(hh+18)+(58 if r>=2 else 0);view=kind*2+r//2
  v+=group('caption_'+str(r),text(62,y+hh//2-46,['握持面','磁吸面','装饰环','开启槽'][view],46,ink,700)+rect(62,y+hh//2-6,145,3,'#c8cccc')+text(62,y+hh//2+66,['统一橙','独立色'][r%2],43,dim))
  for i in range(4):
   x=274+i*922;idx=7*view+([1,2,3,4] if r%2==0 else [5,2,6,7])[i];v+=group(f'view_{view}_row_{r}_frame_{idx}',crop(shot(idx),x,y,900,hh,kind))
 v+=group('footer',rect(60,H-115,3880,3,'#ccd0d1')+text(62,H-46,'同一列内只换装饰环和开启槽颜色。暖瓷白保留信号橙，两行使用同一张图。',39,dim)+text(3935,H-46,'P06    /    COLOR REVIEW',32,dim,500,3,'end'))
 name='P06_V02_'+['Body','Details'][kind];render(name,W,H,v)
 root=ET.parse(P/(name+'.svg'));images=root.findall('.//{http://www.w3.org/2000/svg}image');assert len(images)==16
 for el in images:
  im=Image.open(BytesIO(base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])));assert im.size==(1200,640 if kind else 1080);im.verify()
if __name__=='__main__':
 for part in sys.argv[1:] or ('0','1'):make(int(part))
