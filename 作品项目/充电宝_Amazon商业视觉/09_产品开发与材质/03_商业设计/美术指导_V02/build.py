from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
from math import cos,sin,radians
from base64 import b64encode
from io import BytesIO
import xml.etree.ElementTree as ET
from html import escape
p=Path(__file__).parent
ink='#191B1D'; paper='#F4F2ED'; accent='#EF6326'; smoke='#55585A'; S=2

def start(w,h,c):
 global im,d,svg,W,H
 W=w;H=h;im=Image.new('RGB',(w*S,h*S),c);d=ImageDraw.Draw(im);svg=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="{c}"/>']
def finish(name):
 doc=p/(name+'.svg');doc.write_text('\n'.join(svg+['</svg>']),encoding='utf8');ET.parse(doc);im.resize((W,H),Image.Resampling.LANCZOS).save(p/(name+'.png'))
def arc(x,y,r,a,b,ry=None):return [(x+r*cos(radians(a+(b-a)*i/80)),y+(ry or r)*sin(radians(a+(b-a)*i/80))) for i in range(81)]
def ring(x,y,r,s,a,b):return arc(x,y,r,a,b)+arc(x,y,s,b,a)
def poly(pts,c):
 d.polygon([(round(x*S),round(y*S)) for x,y in pts],fill=c);svg.append('<polygon points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)+f'" fill="{c}"/>')
def txt(x,y,t,size,col=ink,kind='n',ls=0):
 file,family,weight={'n':('arial.ttf','Arial',400),'b':('arialbd.ttf','Arial',700),'s':('swissb.ttf','Swis721 BT,Arial',700),'m':('consola.ttf','Consolas',400),'z':('msyh.ttc','Microsoft YaHei',400),'Z':('msyhbd.ttc','Microsoft YaHei',700)}[kind];font=ImageFont.truetype('C:/Windows/Fonts/'+file,size*S);a=x*S
 for ch in t:d.text((round(a),round(y*S)),ch,font=font,fill=col,anchor='ls');a+=font.getlength(ch)+ls*S
 svg.append(f'<text x="{x}" y="{y}" fill="{col}" font-family="{family},sans-serif" font-size="{size}" textLength="{a/S-x-ls:.2f}" lengthAdjust="spacingAndGlyphs" font-weight="{weight}">{escape(t)}</text>');return a/S-ls
# Geometric, forward-cut R, tapered V, two circular counters and an interrupted terminal loop.
def glyph(letter,split=False):
 if letter=='O':return (104,[(ring(52,50,52,28,0,360),False)] if not split else [(ring(52,50,52,28,-4,299),False),(ring(52,50,52,28,305,350),True)])
 if letter=='R':return 92,[([(0,100),(0,0),(54,0)]+arc(54,34,34,-90,60)+[(94,100),(66,100),(44,68),(24,68),(24,100),(0,100),(0,47),(52,47)]+arc(52,34,13,90,-90)+[(24,21),(24,47),(0,47)],False)]
 if letter=='V':return 106,[([(0,0),(27,0),(53,70),(79,0),(106,0),(66,100),(40,100)],False)]
 if letter=='L':return 77,[([(0,0),(24,0),(24,77),(77,77),(77,100),(0,100)],False)]
 if letter=='T':return 90,[([(0,0),(90,0),(90,23),(57,23),(57,100),(33,100),(33,23),(0,23)],False)]
 if letter=='U':return 94,[([(0,0),(24,0)]+arc(47,56,23,180,0)+[(70,0),(94,0)]+arc(47,55,47,0,180),False)]
 if letter=='C':return 100,[(ring(52,50,52,28,25,335),False)]
 if letter=='K':return 96,[([(0,0),(24,0),(24,42),(64,0),(95,0),(53,44),(98,100),(68,100),(36,61),(24,74),(24,100),(0,100)],False)]
 if letter=='D':return 98,[([(0,0)]+arc(46,50,50,-90,90)+[(0,100),(0,77)]+arc(45,50,27,90,-90)+[(24,23),(24,77),(0,77)],False)]
 if letter=='A':return 107,[([(0,100),(40,0),(67,0),(107,100),(81,100),(74,82),(33,82),(26,100),(0,100),(16,61),(66,61),(53.5,27),(41,61),(16,61)],False)]
 if letter=='Y':return 104,[([(0,0),(28,0),(52,40),(76,0),(104,0),(64,63),(64,100),(40,100),(40,63)],False)]
def word(st,x,y,h,c=ink,save=False):
 shapes=[];u=0
 for i,k in enumerate(st):
  u+={'RO':4,'OV':-5,'VL':5,'LO':-2,'KO':0,'DA':-3,'AY':-15,'YA':-14,'AR':4,'RC':4}.get(st[i-1:i+1],7 if i else 0)
  w,segs=glyph(k,i==len(st)-1)
  for pts,b in segs:
   coords=[(a+u+0.095*(100-r),r+3) for a,r in pts];shapes.append((coords,accent if b else c))
  u+=w
 svg.append(f'<g id="{st}">');stand=[]
 for pts,col in shapes:
  poly([(x+a*h/106,y+b*h/106) for a,b in pts],col);stand.append('<polygon points="'+' '.join(f'{a:.3f},{b:.3f}' for a,b in pts)+f'" fill="{col}"/>')
 svg.append('</g>')
 if save:
  path=p/(st+'.svg');path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {u+12} 106" width="{u+12}" height="106"><title>{st}</title>'+''.join(stand)+'</svg>',encoding='utf8');ET.parse(path)
 return (u+12)*h/106

def product(x,y,size):
 img=Image.open(next((p.parents[1]/'01_源产品').glob('01_V12*png'))).convert('RGB');g=img.convert('L');m=g.point(lambda i:255 if i>=233 else 0);ImageDraw.floodfill(m,(1,1),125);ImageDraw.floodfill(m,(165,550),125);m=m.point(lambda i:0 if i==125 else 255);m=m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.58));img.putalpha(m);buf=BytesIO();img.save(buf,format='PNG');ph=img.resize((S*size,S*size),Image.Resampling.LANCZOS);im.paste(ph,(x*S,y*S),ph);svg.append(f'<image id="V12-subject" x="{x}" y="{y}" width="{size}" height="{size}" xlink:href="data:image/png;base64,{b64encode(buf.getvalue()).decode()}"/>')
start(1600,1000,paper);svg.append('<g id="loop">');poly(ring(1338,570,477,379,8,274),accent);poly(ring(1338,570,477,379,279,362),accent);svg.append('</g>');product(624,14,1114);word('ROVLO',75,68,50,save=True);txt(77,232,'L10    /    MAGNETIC POWER BANK',21,smoke,'m',1.3)
for i,t in enumerate(['One less','thing to','pack.']):txt(66,390+154*i,t,147,ink,'s',-6)
txt(78,843,'The carry loop doubles as',38,ink,'n',-.8);txt(78,893,'a USB-C charging cable.',38,ink,'n',-.8);finish('direction')
start(1600,720,paper);txt(66,73,'PROJECT 03    /    NAMING',23,ink,'m',1.5);txt(1332,73,'L10    /    V02',22,smoke,'m');
for i,(name,h,theme,idea,feature,cons) in enumerate([('ROVLO',81,'移动与挂绳','ROVE  +  LOOP','双 O 让线环成为字标的一部分。','需用型号和品类补足产品信息。'),('TUCKO',77,'随手收好','TUCK  +  GO','读感轻快，适合随身配件。','可能让人以为整条线都能收进机身。'),('DAYARC',66,'一天的轨迹','DAY  +  ARC','适合串联出门、通勤和桌面场景。','更像生活品牌，充电线记忆点较弱。')]):
 y=120+i*189;poly([(66,y),(1534,y),(1534,y+1),(66,y+1)],'#B9BAB5');txt(66,y+105,'0'+str(i+1),23,smoke,'m');word(name,156,y+94-h/2,h);txt(685,y+86,theme,29,ink,'Z');txt(686,y+126,idea,19,smoke,'m',1);txt(1000,y+83,feature,25,ink,'z');txt(1000,y+125,cons,22,smoke,'z')
finish('names')
