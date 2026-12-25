from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageOps
from base64 import b64encode
from io import BytesIO
from html import escape
import xml.etree.ElementTree as ET
import math, textwrap

ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT.parents[1]/'01_源产品'; PRE=ROOT/'01_预览'; SVG=ROOT/'02_可编辑SVG'
S=2
INK='#171A1C'; PAPER='#F3F1EC'; GRAPHITE='#22272B'; ORANGE='#E86A2A'; CYAN='#63D9E6'; COOL='#AEB8BB'; MID='#555E62'; DARK='#111416'; PALE='#DDE3E2'; BLUE='#21363E'
W=1600; H=1000
fonts={
 'sans':('arial.ttf','Arial',400),'bold':('arialbd.ttf','Arial',700),'heavy':('swissb.ttf','Swis721 BT',700),
 'narrow':('ARIALNB.TTF','Arial Narrow',700),'mono':('consola.ttf','Consolas',400),'monob':('consolab.ttf','Consolas',700),
 'cn':('msyh.ttc','Microsoft YaHei',400),'cnb':('msyhbd.ttc','Microsoft YaHei',700)
}
im=None; d=None; svg=None

def start(w,h,bg):
 global W,H,im,d,svg
 W,H=w,h; im=Image.new('RGB',(w*S,h*S),bg); d=ImageDraw.Draw(im)
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="{bg}"/>']
def close_group(): svg.append('</g>')
def group(name): svg.append(f'<g id="{name}">')
def rect(x,y,w,h,c,rx=0,opacity=None):
 d.rounded_rectangle((int(x*S),int(y*S),int((x+w)*S),int((y+h)*S)),radius=int(rx*S),fill=c)
 op=f' opacity="{opacity}"' if opacity is not None else ''
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}"{op}/>')
def line(points,c,width=1,dash=None):
 d.line([(int(x*S),int(y*S)) for x,y in points],fill=c,width=max(1,int(width*S)),joint='curve')
 ds=f' stroke-dasharray="{dash}"' if dash else ''
 svg.append(f'<polyline points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+f'" fill="none" stroke="{c}" stroke-width="{width}"{ds}/>')
def circle(cx,cy,r,c,stroke=None,sw=0):
 d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),fill=c,outline=stroke,width=max(1,int(sw*S)))
 st=f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
 svg.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"{st}/>')
def text(x,y,t,size,c=INK,style='sans',ls=0,anchor='ls'):
 file,fam,weight=fonts[style]; f=ImageFont.truetype('C:/Windows/Fonts/'+file,size*S)
 width=sum(f.getlength(ch) for ch in t)/S + ls*max(0,len(t)-1)
 if anchor=='ms': x=x-width/2
 elif anchor=='rs': x=x-width
 assert x>=0 and x+width<=W+0.1, (t,x+width)
 xx=x*S
 for ch in t:
  d.text((round(xx),round(y*S)),ch,font=f,fill=c,anchor='ls');xx+=f.getlength(ch)+ls*S
 svg.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{c}" font-family="{fam}" font-size="{size}" font-weight="{weight}" letter-spacing="{ls}" textLength="{width:.2f}" lengthAdjust="spacingAndGlyphs">{escape(t)}</text>')
 return width
def image(pic,x,y,w,ident='image'):
 if pic.mode!='RGBA': pic=pic.convert('RGBA')
 h=w*pic.height/pic.width
 buf=BytesIO();pic.save(buf,format='PNG')
 im.paste(pic.resize((round(w*S),round(h*S)),Image.Resampling.LANCZOS),(round(x*S),round(y*S)),pic.resize((round(w*S),round(h*S)),Image.Resampling.LANCZOS))
 svg.append(f'<image id="{ident}" x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{b64encode(buf.getvalue()).decode()}"/>')
 return h
def save(name):
 path=SVG/(name+'.svg');path.write_text('\n'.join(svg+['</svg>']),encoding='utf-8');ET.parse(path)
 im.resize((W,H),Image.Resampling.LANCZOS).save(PRE/(name+'.png'))

def source(key):return Image.open(next(SRC.glob(key+'*png'))).convert('RGB')
raw=source('04_V07'); wire=source('02_V08'); plug=source('01_V12')
def isolate(pic,points,threshold):
 m=pic.convert('L').point(lambda v:255 if v>=threshold else 0)
 for pt in points:
  assert m.getpixel(pt)==255
  ImageDraw.floodfill(m,pt,128)
 m=m.point(lambda v:0 if v==128 else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.55))
 q=pic.copy();q.putalpha(m);return q
front=isolate(raw,[(1,1),(810,750)],190).crop((169,64,974,891))
back=isolate(plug,[(1,1),(165,550)],233)
def glow(w,h,center,edge,cx=.68,cy=.48):
 g=Image.radial_gradient('L').resize((w*2,h*2),Image.Resampling.BICUBIC);x=round(w*(1-cx));y=round(h*(1-cy));g=g.crop((x,y,x+w,y+h)).point(lambda p:round(255*(1-math.exp(-((p/112)**2)))))
 ramp=Image.new('L',(w,1));ramp.putdata([round(255*(1-min(1,max(0,(x/w-.19)/.51))**2)) for x in range(w)]);g=ImageChops.screen(g,ramp.resize((w,h)).point(lambda p: int(p*.58)))
 image(ImageOps.colorize(g,center,edge),0,0,w,'lighting')
def face(x,y,w):
 group('device');sh=Image.new('L',(850,120)); ImageDraw.Draw(sh).ellipse((66,49,645,75),fill=112);sh=sh.filter(ImageFilter.GaussianBlur(16));shadow=Image.new('RGBA',sh.size,(12,13,16));shadow.putalpha(sh);image(shadow,x-w*.13,y+w*.969,w*1.16,'shadow');image(front,x,y,w,'power-bank');close_group()
def slash(x,y,w,c=ORANGE):
 group('strike-through');line([(x,y),(x+w,y)],c,3);close_group()
def head(num,title,tag,dark=False):
 group('running-head');c=PALE if dark else MID;text(72,74,num,22,ORANGE if dark else '#B84A15','monob');text(130,74,title,22,c,'mono',.6);text(W-72,74,tag,21,c,'mono',.6,'rs');line([(72,106),(W-72,106)],'#505659' if dark else '#B9BEBB');close_group()
def listrow(x,y,w,sz,c):
 group('packing-list');text(x,y,'Phone',sz,c,'bold');text(x+w*.237,y,'/',sz,MID);text(x+w*.32,y,'Power bank',sz,c,'bold');text(x+w*.686,y,'/',sz,MID);xx=x+w*.77;tw=text(xx,y,'Extra cable',sz,c,'sans');slash(xx-6,y-sz*.32,tw+13);close_group()
# 01
start(1600,1000,PAPER);head('01','VISUAL SYSTEM','PROJECT 03   /   V06');group('principles');text(70,262,'Refined',112,INK,'heavy',-5);text(70,367,'Utility',112,INK,'heavy',-5);text(74,441,'精致功能主义',36,INK,'cnb');rect(74,501,60,5,ORANGE)
for i,(label,detail) in enumerate([('产品是主角','先看清机身，再看懂挂绳。'),('生活感来自动作','出门收拾东西，少带一根线。'),('手写线只划掉一项','保留清单的创意，不模拟纸张。')]):
 y=585+124*i;text(74,y,'0'+str(i+1),21,MID,'mono');text(130,y,label,27,INK,'cnb');text(130,y+45,detail,23,MID,'cn')
close_group();group('details');image(raw.crop((155,65,535,476)),586,170,425,'screen');image(wire.crop((175,365,1089,958)),586,652,425,'braid');close_group();group('palette');text(1087,192,'COLOR  /  USE',23,INK,'monob',1)
for i,(lab,val) in enumerate([('Graphite',GRAPHITE),('Warm white',PAPER),('Signal orange',ORANGE),('Display cyan',CYAN)]):
 y=273+i*95;rect(1088,y-26,60,60,'#BEC3C1');rect(1089,y-25,58,58,val);text(1180,y,lab,26,INK,'bold');text(1180,y+31,val,20,MID,'mono',.5)
line([(1088,634),(1528,634)],'#BCC0BE');text(1088,695,'TYPE',22,MID,'mono');text(1088,773,'Swis721 BT',51,INK,'heavy',-2);text(1088,833,'Arial / Body',27,INK);text(1088,890,'Consolas / 01–06',24,INK,'mono');close_group();save('01_visual_system')
# 02
start(1800,1110,DARK);glow(W,H,'#898F93','#101214',.729,.46);face(946,119,800);group('heading');rect(94,92,8,26,ORANGE);text(126,115,'MAGNETIC POWER BANK',25,PALE,'mono',1.6);text(83,346,'One less',181,PAPER,'heavy',-9);text(86,501,'thing to pack.',137,PAPER,'heavy',-7);text(95,637,'The carry loop doubles as a',45,PALE,'sans',-1);text(95,694,'USB-C charging cable.',45,PAPER,'bold',-1);close_group();group('check');line([(96,824),(780,824)],'#666A6A');text(96,881,'BEFORE YOU GO',21,COOL,'mono',1);listrow(96,956,641,31,PAPER);close_group();save('02_hero')
# 03
start(1600,1000,PAPER);head('03','PRODUCT DETAILS','CARRY   /   CHARGE   /   CHECK');text(68,243,'From loop to cable.',106,INK,'heavy',-5)
for i,(pic,title,body) in enumerate([(wire.crop((56,91,938,973)),'Carry it.','The braided cable forms a loop.'),(plug.crop((244,0,884,640)),'Plug it in.','Pull out the USB-C connector.'),(raw.crop((99,55,425,381)),'Check the charge.','Read the battery level on the side.')]):
 x=72+492*i;group('detail-'+str(i));image(pic,x,306,472,'photo-'+str(i));text(x,861,title,44,INK,'heavy',-1.8);text(x,919,body,26,MID,'sans',-.25);close_group()
save('03_feature_system')
# 04
start(1600,1000,PAPER);head('04','PACKAGING CONCEPT','FRONT   /   INSIDE LID');rect(287,207,1052,702,'#D5D4D0');group('carton-front');rect(272,192,520,700,'#FFFFFF');rect(272,192,520,10,ORANGE);text(312,263,'10,000 mAh',24,INK,'monob');text(308,345,'Magnetic',70,INK,'heavy',-3.5);text(308,411,'Power Bank',70,INK,'heavy',-3.5);face(371,440,320);line([(312,798),(752,798)],'#B9BEBA');text(312,851,'30 W wired',24,INK,'bold');text(752,851,'15 W wireless',24,INK,'bold',0,'rs');close_group();group('inside-lid');rect(804,192,520,700,GRAPHITE);text(848,262,'BEFORE YOU GO',21,COOL,'mono',1.3);text(844,364,'One less',66,PAPER,'heavy',-3);text(844,434,'thing to pack.',66,PAPER,'heavy',-3)
for i,t in enumerate(['Phone','Power bank','Extra cable']):
 y=561+84*i;line([(848,y-53),(1282,y-53)],'#555A5D');text(848,y,'0'+str(i+1),20,COOL,'mono');tw=text(923,y,t,32,PAPER,'sans');
slash(913,718,tw+30);text(848,848,'Your USB-C cable is built in.',26,PAPER,'sans');close_group();save('04_packaging')
# 05
start(1080,1350,PAPER);rect(68,70,8,27,ORANGE);text(102,95,'MAGNETIC POWER BANK',30,INK,'mono',1.4);text(60,260,'One less',154,INK,'heavy',-8);text(60,396,'thing to pack.',145,INK,'heavy',-7);face(228,438,624);text(540,1204,'The carry loop doubles as a',45,INK,'sans',-1,'ms');text(540,1263,'USB-C charging cable.',45,INK,'bold',-1,'ms');save('05_mobile')
# 06
start(1800,1110,DARK);glow(W,H,'#9EA4A7','#111416',.79,.45);image(back.crop((0,0,1000,1024)),800,86,1000,'usb-c');im.resize((W,H),Image.Resampling.LANCZOS).save(PRE/'06_base.png');group('case-nav');text(84,84,'PROJECT 03   /   AMAZON US',23,PALE,'mono',.8);text(1716,84,'CONCEPT   /   V06',21,PAPER,'mono',.8,'rs');close_group();group('case-copy');text(82,335,'One less',174,PAPER,'heavy',-8);text(82,478,'thing to pack.',136,PAPER,'heavy',-7);text(88,611,'挂绳，也是充电线。',49,PAPER,'cnb');text(88,683,'磁吸充电宝  /  Amazon 商业视觉设计',30,PALE,'cn');rect(88,816,68,5,ORANGE);text(88,893,'BUILT-IN USB-C',25,PAPER,'mono',1);close_group();save('06_case_first_screen')
# review sheets
names=['01_visual_system','02_hero','03_feature_system','04_packaging','05_mobile','06_case_first_screen']
labels=['视觉系统','整机主视觉','挂绳、接头与数显','盒面与内盖','手机竖版','案例页首屏']
sheet=Image.new('RGB',(1800,1920),'#DEDFDD');sd=ImageDraw.Draw(sheet);sf=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',30)
for i,n in enumerate(names):
 a=Image.open(PRE/(n+'.png'));a.thumbnail((840,530),Image.Resampling.LANCZOS);x=40+(i%2)*878;y=86+(i//2)*634;sheet.paste(a,(x+(840-a.width)//2,y));sd.text((x,y-58),f'{i+1:02d}   {labels[i]}',font=sf,fill=INK);a.save(ROOT/'03_过程'/(n+'.jpg'),quality=95)
sheet.save(ROOT/'V06_compare.jpg',quality=95)
compare=Image.new('RGB',(1600,590),'#DADAD7');d=ImageDraw.Draw(compare)
for i,(p,n) in enumerate([(ROOT.parent/'品牌提案_V05/01_预览/01_campaign.png','V05    随身手记'),(PRE/'02_hero.png','V06    精致功能主义')]):
 a=Image.open(p);a.thumbnail((764,480),Image.Resampling.LANCZOS);compare.paste(a,(22+792*i,89));d.text((22+792*i,21),n,font=sf,fill=INK)
compare.save(ROOT/'V05-V06.jpg',quality=96)


