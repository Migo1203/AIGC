from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from base64 import b64encode
from io import BytesIO
from html import escape
import xml.etree.ElementTree as ET
p=Path(__file__).resolve().parents[1]; src=p.parents[1]/'01_源产品'
S=2; W=1080;H=1350
fonts={'plain':('arial.ttf','Arial',400,'normal'),'bold':('arialbd.ttf','Arial',700,'normal'),'headline':('swissb.ttf','Swis721 BT',700,'normal'),'tech':('ARIALNB.TTF','Arial Narrow',700,'normal'),'code':('consola.ttf','Consolas',400,'normal'),'it':('georgiai.ttf','Georgia',400,'italic'),'book':('georgia.ttf','Georgia',400,'normal'),'cn':('msyhbd.ttc','Microsoft YaHei',700,'normal')}
def start(bg):
 global im,d,svg
 im=Image.new('RGB',(W*S,H*S),bg);d=ImageDraw.Draw(im);svg=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="{bg}"/>']
def rect(x,y,w,h,c):
 d.rectangle((x*S,y*S,(x+w)*S-1,(y+h)*S-1),fill=c);svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def txt(x,y,t,sz,c,style='plain',ls=0,center=False):
 file,family,weight,slant=fonts[style]; f=ImageFont.truetype('C:/Windows/Fonts/'+file,sz*S);w=(sum(f.getlength(k) for k in t)/S)+ls*(len(t)-1);x=x-w/2 if center else x
 if x+w>W or x<0: print('overflow',t,x+w)
 a=x*S
 for k in t:
  d.text((round(a),y*S),k,font=f,fill=c,anchor='ls');a+=f.getlength(k)+ls*S
 svg.append(f'<text x="{x:.2f}" y="{y}" fill="{c}" font-family="{family}" font-weight="{weight}" font-style="{slant}" font-size="{sz}" textLength="{w:.2f}" lengthAdjust="spacingAndGlyphs">{escape(t)}</text>');return w
def photo(pic,x,y,w):
 buf=BytesIO();pic.save(buf,format='PNG');h=w*pic.height/pic.width;ph=pic.resize((round(w*S),round(h*S)),Image.Resampling.LANCZOS);im.paste(ph,(x*S,y*S),ph if ph.mode=='RGBA' else None);svg.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{b64encode(buf.getvalue()).decode()}"/>')
def save(n):
 path=p/(n+'.svg');path.write_text('\n'.join(svg+['</svg>']),encoding='utf-8');ET.parse(path);im.resize((W,H),Image.Resampling.LANCZOS).save(p/(n+'.png'))
# Reuse the V02 extraction approach on V12 only. Original files remain untouched.
subject=Image.open(next(src.glob('01_V12*png'))).convert('RGB');m=subject.convert('L').point(lambda i:255 if i>=233 else 0)
for pt in [(1,1),(165,550)]:ImageDraw.floodfill(m,pt,125)
m=m.point(lambda i:0 if i==125 else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.58));subject.putalpha(m)
loop=Image.open(next(src.glob('04_V07*png'))).convert('RGB')
green='#133E33';mint='#E2EDE0';start(mint)
rect(64,61,64,13,green);txt(150,79,'THE DAILY LIST',26,green,'bold',2);txt(822,79,'01  /  03',28,green,'code',1)
txt(53,246,'One less',163,green,'headline',-7);txt(54,391,'thing to pack.',150,green,'headline',-7)
rect(64,452,952,2,green)
for i,t in enumerate(['Phone','Power bank','Extra cable']):
 y=554+i*82;txt(65,y-5,'0'+str(i+1),26,green,'code');w=txt(133,y,t,53,green,'plain',-1)
 if i==2:rect(124,y-20,int(w+19),5,green)
photo(subject,347,543,851)
txt(66,1154,'The carry loop',38,green,'bold',-1);txt(66,1202,'doubles as a USB-C',38,green,'bold',-1);txt(66,1250,'charging cable.',38,green,'bold',-1)
save('A')
# Two states shown separately, not an insertion diagram.
black='#121416'; signal='#FF6529';white='#F4F2EB';start(black)
txt(49,78,'01 / CARRY',35,signal,'code',1);txt(720,78,'02 / CHARGE',35,white,'code',1)
txt(43,235,'One less thing',153,white,'tech',-4);txt(43,377,'to pack.',153,white,'tech',-4)
rect(773,320,225,15,signal)
for j in range(58):rect(1001-j,327-j,15,2*j+1,signal)
photo(loop.crop((371,590,1019,890)),0,435,1080)
rect(0,935,1080,415,signal);photo(subject.crop((350,0,824,320)),453,935,625)
rect(0,864,450,71,black);txt(43,912,'01   THE LOOP',34,white,'code',1)
txt(43,1014,'02   THE CABLE',34,black,'code',1);txt(43,1167,'The loop is',66,black,'tech',-1);txt(43,1240,'the USB-C',66,black,'tech',-1);txt(43,1313,'cable.',66,black,'tech',-1)
save('B')
ox='#491D29'; cream='#F5E9D7';clay='#CFAB8F';start(ox)
txt(540,76,'O B J E C T S   I N   H A N D',24,cream,'book',1,True);rect(70,112,940,1,clay)
txt(540,261,'One less thing',125,cream,'book',-5,True);txt(540,395,'to pack.',136,cream,'it',-4,True)
rect(70,460,940,647,cream);photo(subject.crop((42,32,982,679)),70,460,940)
txt(70,1168,'No. 01',33,clay,'it');txt(280,1168,'The braided loop',34,cream,'book');rect(70,1201,940,1,clay)
txt(70,1271,'The carry loop doubles as a USB-C charging cable.',36,cream,'plain',-.5)
save('C')
board=Image.new('RGB',(1710,835),'#FFFFFF');d=ImageDraw.Draw(board);f=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',28)
for i,(key,title) in enumerate(zip('ABC',['A    出门清单','B    一物两用','C    掌中物件'])):
 x=25+560*i;d.text((x,20),title,font=f,fill='#202020');board.paste(Image.open(p/(key+'.png')).resize((540,675),Image.Resampling.LANCZOS),(x,79))
f=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22);d.text((25,775),'PROJECT 03     /     品牌探索 V03      ·      匿名视觉对照      /      内部审阅，非商品成图',font=f,fill='#555555');board.save(p/'compare.png')

