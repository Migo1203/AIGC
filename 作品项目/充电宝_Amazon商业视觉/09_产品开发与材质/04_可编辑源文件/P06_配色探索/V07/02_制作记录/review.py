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
import json,hashlib,io
D=tmp;frames=json.loads((D/'frames.json').read_text());files=[raw/(n+'.png') for n in frames];codes='A1 A2 A3 B1 B2 B3 D1'.split();names='冰川银 钛灰银 枪灰 雾霾蓝 冰川蓝 冷灰青 墨黑'.split();swatches='C2C8CE 929AA3 626B75 7895AD A4BBCB 72989A 16191D'.split();fin=['精密金属']*3+['原材质']*3+['高光亮面'];bg='#F7F7F4'
assert hashlib.sha256((P.parent/'V02'/'P06_Color_V02.blend').read_bytes()).hexdigest()=='cbc0f662a59de504f64659931e29b0cf277da96e7b2a0933a1032a3e692ce7ea'
def cut(j,x,y,w,h,box):
 with Image.open(files[j-1]) as im:
  im=im.convert('RGB').crop(box);assert abs(im.width/im.height-w/h)<.001
  buf=io.BytesIO();im.save(buf,format='PNG');b=base64.b64encode(buf.getvalue()).decode();return f'<image id="shot-{j}-{x}-{y}" x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{b}"/>'
def head(w,h,title,index):
 return group('paper',rect(0,0,w,h,bg))+group('header',text(52,109,'P06',75,ink,700,-2)+dot(238,84,10,'#E86A2A')+text(284,105,title,62,ink,700)+text(w-50,103,'GRAPHITE    /    V07      +      0'+str(index),36,dim,500,3,'end')+rect(52,154,w-104,2,'#c4cbce'))
def check(name,n):
 root=ET.parse(P/(name+'.svg'));images=root.findall('.//{http://www.w3.org/2000/svg}image');assert len(images)==n
 for el in images:
  im=Image.open(io.BytesIO(base64.b64decode(el.get('{http://www.w3.org/1999/xlink}href').split(',')[1])));im.verify()
 ids=[e.get('id') for e in root.iter() if e.get('id')];assert len(set(ids))==len(ids)
 print('PASS SVG',n,'images',flush=True)
def detail():
 w,h=3480,3060;v=head(w,h,'石墨黑    /    装饰环与开启槽',1);x0=364
 for k,t in enumerate(['原材质','精密金属','高光亮面','同色开启槽','深黑开启槽']):
  x=x0+618*k;v+=group('heading-'+str(k),text(x+300,239,t,45,ink,600,0,'middle'))
 for i,code in enumerate(codes):
  y=285+380*i;v+=group('label-'+code,dot(80,y+131,26,'#'+swatches[i])+text(125,y+149,code,53,ink,700)+text(54,y+214,names[i],44,ink,600)+text(54,y+268,'#'+swatches[i],33,dim,400,1))
  for k,j in enumerate([3*i+1,3*i+2,3*i+3,22+i,28]):
   v+=group(f'{code}-{k}',cut(j,x0+618*k,y,600,360,(342,350,942,710) if k<3 else (100,245,1100,845)))
 v+=group('note',rect(52,2958,w-104,2,'#c4cbce')+text(52,3021,'装饰环三列只换表面处理；右侧两列只换开启槽内衬色。D1 同色即深黑。',36,dim)+text(w-50,3021,'CMF    /    DETAIL',32,dim,500,3,'end'))
 name='P06_V07_Detail';render(name,w,h,v);check(name,35)
def body():
 w,h=3320,3490;v=head(w,h,'石墨黑    /    整机对照',2)
 for a in range(2):
  for pos,i in enumerate(([0,1,2,6],[3,4,5,6])[a]):
   x=257+760*pos;y=194+1590*a;u=f'set{a}-{i}';v+=group(u,dot(x+27,y+46,25,'#'+swatches[i])+text(x+80,y+64,codes[i]+'  '+names[i],49,ink,700)+text(x+729,y+59,fin[i],34,dim,500,0,'end'))
   for k,j in enumerate([29+i,36+i if i<6 else 35,42+i]):
    yy=y+106+k*477
    if pos==0:v+=group(f'row-{a}-{k}',text(46,yy+205,['握持面','握持面','磁吸面'][k],44,ink,600)+text(46,yy+266,['同色槽','黑槽','黑槽'][k],37,dim))
    v+=group(u+'-'+str(k),cut(j,x,yy,740,444,(0,260,1200,980)))
 v+=group('note',rect(50,3372,w-100,2,'#c4cbce')+text(50,3440,'局部裁切用于查看支架和插头位置，完整机身请打开交互页。D1 在两组中共用。',38,dim));name='P06_V07_Crop';render(name,w,h,v);check(name,24)
def full():
 w,h=2990,2910;v=head(w,h,'整机对照    /    三种代表方案',3)
 for pos,i in enumerate([1,4,6]):
  x=260+902*pos;v+=group('label'+str(i),dot(x+27,240,25,'#'+swatches[i])+text(x+83,259,codes[i]+'  '+names[i],53,ink,700)+text(x+870,254,fin[i],42,dim,500,0,'end'))
  for r,j in enumerate((29+i,36+i if i<6 else 35,42+i)):
   y=314+814*r
   if pos==0:v+=group('row-'+str(r),text(50,y+373,['握持面','握持面','磁吸面'][r],45,ink,600)+text(50,y+440,['同色槽','黑槽','黑槽'][r],39,dim))
   v+=group('view-'+str(r)+'-'+str(i),photo(files[j-1],x,y,880,792))
 v+=group('caption',rect(52,2777,w-104,2,'#c4cbce')+text(52,2850,'前两行在同一列内只换开启槽颜色。D1 两种开启槽均为黑色。',39,dim));name='P06_V07_Body';render(name,w,h,v);check(name,9)
if __name__=='__main__':
 for fn in sys.argv[1:]:{'detail':detail,'full':full,'body':body}[fn]()

