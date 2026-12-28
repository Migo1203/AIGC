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
from PIL import ImageOps,ImageChops,ImageEnhance
from math import sin,cos,pi
import random
random.seed(3)
W,H=1800,1190
fonts.update({'zh':('msyh.ttc','Microsoft YaHei',400,'normal'),'roman':('times.ttf','Times New Roman',400,'normal'),'ital':('timesi.ttf','Times New Roman',400,'italic'),'script':('segoepr.ttf','Segoe Print',400,'normal')})
loop=Image.open(next(src.glob('04_V07*png'))).convert('RGB'); weave=Image.open(next(src.glob('02_V08*png'))).convert('RGB')
def line(pts,c,w=2):
 d.line([(round(x*S),round(y*S)) for x,y in pts],fill=c,width=w*S,joint='curve');svg.append('<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
def el(x,y,r,c):
 d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c);svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
def texture(w,h,c1,c2,mode='paper'):
 n=Image.effect_noise((w,h),26).convert('L')
 if mode=='twill':
  tile=Image.new('L',(16,16),110);t=ImageDraw.Draw(tile)
  for y in range(16):
   for x in range(16):tile.putpixel((x,y),int(125+53*sin((x+2*y)*pi/8)+23*cos(y*pi/2)+18*cos(x*pi)))
  tx=Image.new('L',(w,h));
  for x in range(0,w,16):
   for y in range(0,h,16):tx.paste(tile,(x,y))
  n=Image.blend(n,tx,.78)
 g=Image.new('L',(w,1));g.putdata([int(150+60*cos(x*pi/w)+12*sin(12*x/w)) for x in range(w)]);n=Image.blend(n,g.resize((w,h)),.34);return ImageOps.colorize(n,c1,c2)
def sh(x,y,w,h,blur=16):
 a=blur*3;mask=Image.new('L',(w+2*a,h+2*a),0);ImageDraw.Draw(mask).rectangle((a,a,w+a,h+a),fill=82);z=Image.new('RGBA',mask.size,(24,17,13,255));z.putalpha(mask.filter(ImageFilter.GaussianBlur(blur)));photo(z,x-a+6,y-a+10,w+2*a)
def grain(x,y,w,h,a,b):photo(texture(w,h,a,b),x,y,w)
def panel(x,y,w,h):
 global im,d,master
 master=im;im=im.copy();d=ImageDraw.Draw(im);svg.append(f'<defs><clipPath id="c{x}_{y}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#c{x}_{y})">')
def end(x,y,w,h):
 global im,d
 master.paste(im.crop((x*S,y*S,(x+w)*S,(y+h)*S)),(x*S,y*S));im=master;d=ImageDraw.Draw(im);svg.append('</g>')
def scale(x,y,n,t,sz,c,f='plain',ls=0):
 font=ImageFont.truetype('C:/Windows/Fonts/'+fonts[f][0],sz*S);w=sum(font.getlength(k) for k in t)/S+ls*(len(t)-1);return txt(x,y,t,min(sz,int(sz*n/w)),c,f,ls)
def top(idx,ch,title,desc,cs,cap,foot):
 start('#FAF9F6');ink='#212322';txt(52,74,idx,32,ink,'code');txt(144,77,ch,39,ink,'cn');txt(470,75,title,32,ink,'book');txt(1504,71,'P03   /   V04',25,ink,'code',2)
 txt(56,1085,desc,28,ink,'cn');txt(56,1142,foot,24,'#515450','zh');txt(1110,1085,cap,22,ink,'code',.5)
 for j,c in enumerate(cs):
  xx=1110+j*162;rect(xx,1111,47,40,c);txt(xx+58,1139,c,20,ink,'code')
def ruled(x,y,w,c):line([(x,y),(x+w,y)],c,2)
def stitch(x,y,w,c,step=16):
 for z in range(x,x+w-8,step):line([(z,y),(z+step-5,y)],c,2)
def sewn(x,y,w,h,c):
 for yy in (y+11,y+h-11):stitch(x+12,yy,w-24,c)
 for xx in (x+11,x+w-11):
  for z in range(y+15,y+h-18,16):line([(xx,z),(xx,z+10)],c,2)
def note(x,y,w,c):
 pts=[(x+i*w/60,y-10*i/60+1.7*sin(i*.16)+random.random()*.85) for i in range(61)];line(pts,c,5);line([(x+w-4,y-11),(x+w*.15,y+5)],c,2)
# A
ink='#422124';red='#A04232';milk='#F7EFDE';cream='#D9C6AE'
top('01','随身手记','The pocket journal','让人记住划掉最后一项的那一笔。',[ink,red,cream,milk],'TIMES NEW ROMAN  /  SEGOE PRINT','纸页、手写笔迹、窗边柔光。包装侧面像一页手记，网页用一笔划去多余的线。')
main=(54,126,1032,900);r1=(1108,126,638,439);r2=(1108,587,638,439)
panel(*main);grain(*main,'#E3D3BD','#FFFFF8');rect(78,126,4,900,'#CBB89D');rect(91,126,1,900,'#CFBEA6');txt(137,201,'DAILY NOTES     /     01',22,ink,'code',2);txt(819,201,'08:15 AM',23,ink,'code',1);ruled(137,227,875,ink)
txt(128,385,'One less',165,ink,'roman',-6);txt(128,521,'thing to pack.',157,ink,'ital',-6)
photo(subject,483,501,720)
for j,s in enumerate(['Phone','Power bank','Extra cable']):
 y=665+89*j;ruled(137,y+14,340,'#C5B299');txt(140,y-2,'0'+str(j+1),21,red,'code');txt(198,y,s,38,ink,'script',-2)
note(187,828,230,red);txt(138,944,'The carry loop doubles as',27,ink);txt(138,980,'a USB-C charging cable.',27,ink);end(*main)
panel(*r1);grain(*r1,'#451C21','#814034');sh(1201,177,416,445);grain(1201,177,416,445,'#E5D5C2','#FFFFF4');rect(1222,177,2,442,cream);txt(1252,232,'PACKING LIST',18,ink,'code',3);ruled(1252,254,316,ink);txt(1248,338,'Today,',77,ink,'ital',-3);txt(1248,414,'a little less.',66,ink,'roman',-3);txt(1252,511,'USB-C',25,ink,'code');txt(1400,511,'01 / 03',22,ink,'code');rect(1512,126,31,166,red);end(*r1)
panel(*r2);photo(weave.crop((0,170,1012,867)),1108,587,638);rect(1108,950,638,76,ink);txt(1139,998,'01     /     Braided cord',27,milk,'book');end(*r2);save('01')
# B
blue='#193C99';ice='#DCE6F1';navy='#10223F';white='#F9FAF6'
top('02','随行票签','The transfer ticket','把减去的一项，变成一张被撕下的票根。',[navy,blue,ice,white],'SWIS721 BT  /  CONSOLAS','雾银、票据蓝、直射硬光。包装腰封沿虚线展开，网页保留清单和对应的接头。')
panel(*main);rect(*main,ice);txt(100,203,'DEPARTURE',26,blue,'bold',2);txt(813,203,'08:15   /   01',23,blue,'code');ruled(100,228,938,blue)
txt(91,369,'One less',155,navy,'headline',-7);txt(91,502,'thing to pack.',146,navy,'headline',-6)
photo(loop.crop((260,590,1020,909)),54,551,1032);rect(54,958,1032,68,blue);txt(99,1004,'THE CARRY LOOP IS YOUR USB-C CHARGING CABLE.',25,white,'code',1.5);end(*main)
panel(*r1);rect(*r1,blue);sh(1166,172,520,342,12);rect(1166,172,520,342,white);txt(1197,218,'PACKING LIST',22,navy,'bold',1);txt(1545,218,'02 / 03',20,blue,'code');ruled(1197,242,454,navy)
for j,s in enumerate(['Phone','Power bank','Extra cable']):
 y=302+j*84;txt(1197,y-2,'0'+str(j+1),24,blue,'code');txt(1276,y,s,44,navy,'headline',-2)
stitch(1185,408,491,blue,17);el(1166,408,16,blue);el(1686,408,16,blue);rect(1261,452,252,5,blue);end(*r1)
panel(*r2);rect(*r2,navy);photo(subject.crop((342,0,862,358)),1108,587,638);txt(1140,981,'USB-C',24,white,'code',1.5);end(*r2);save('02')
# C
pine='#26332D';putty='#D9D2BE';sage='#859080';flax='#DEAC64'
top('03','织物标记','The woven index','把划线变成一针穿过清单的缝线。',[pine,sage,putty,flax],'GEORGIA  /  ARIAL NARROW','帆布、编织线、侧逆光。用织标区分用途；暖金只出现在缝线和细小识别点上。')
panel(*main);photo(texture(1032,900,'#13251A','#60715F','twill'),54,126,1032);txt(112,209,'C A R R Y    G O O D S',25,putty,'tech');txt(863,209,'NO.  03',25,putty,'code');txt(103,364,'One less',144,'#F3EFE2','book',-6);txt(103,499,'thing to pack.',137,'#F3EFE2','book',-6);photo(subject,416,496,753)
sh(108,603,356,236,8);photo(texture(356,236,'#C5B79B','#FAF5DE','twill'),108,603,356);sewn(108,603,356,236,'#938A73')
for j,t in enumerate(['PHONE','POWER BANK','EXTRA CABLE']):txt(145,672+j*61,'0'+str(j+1),22,pine,'code');txt(195,673+j*61,t,32,pine,'tech',1)
rect(181,780,242,7,pine);stitch(182,783,240,'#B99454',12);txt(112,939,'The carry loop doubles as',26,'#F3EFE2');txt(112,976,'a USB-C charging cable.',26,'#F3EFE2');end(*main)
panel(*r1);photo(texture(638,439,'#536258','#A5AD96','twill'),1108,126,638);sh(1353,81,155,544,13);photo(texture(155,439,'#19251F','#3C4C3E','twill'),1353,126,155)
for xx in [1366,1493]:
 for yy in range(127,562,15):line([(xx,yy),(xx,yy+9)],'#9EAC8A',2)
sh(1221,245,420,199,7);photo(texture(420,199,'#B7AC90','#F8F1D8','twill'),1221,245,420);sewn(1221,245,420,199,'#968969');txt(1263,309,'EVERYDAY   /   01',21,pine,'code',1);txt(1259,383,'Carry less.',64,pine,'book',-3);end(*r1)
panel(*r2);photo(weave.crop((0,181,842,761)),1108,587,638);rect(1108,949,638,77,pine);stitch(1127,963,600,flax);txt(1138,1005,'WOVEN NYLON     /     GRAPHITE',21,putty,'code',1.2);end(*r2);save('03')
for n in ['01','02','03']:
 a=Image.open(p/(n+'.png'));a.resize((900,595),Image.Resampling.LANCZOS).save(p/'过程'/(n+'.jpg'),quality=93)

# Read-only colour study: the source ring is never saved over.
raw=Image.open(next(src.glob('01_V12*png'))).convert('RGB');pix=raw.load(); pts=[]
for y in range(120,343):
 for x in range(497,766):
  r,g,b=pix[x,y]
  if r>b*1.32 and r>g*1.15 and r-b>=22:pts.append((x,y))
print('ring bounds',len(pts),min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts),max(y for x,y in pts))
mx=sum(x for x,y in pts)//len(pts);my=sum(y for x,y in pts)//len(pts)
W=1600;H=580;start('#F7F6F1');txt(42,63,'04   /   接头识别色对照',30,'#202620','cn');txt(1177,61,'V12    /    COLOR STUDY',23,'#202620','code',1)
for i,(t,c) in enumerate([('原稿 · 铜橙',None),('01 · 朱砂红',(170,55,41)),('02 · 雾蓝银',(104,149,191)),('03 · 浅香槟',(204,170,110))]):
 pic=raw.copy();u=pic.load()
 if c:
  cr,cg,cb=c;level=(cr*.3+cg*.59+cb*.11)
  for x,y in pts:
   r,g,b=pix[x,y];v=(r*.3+g*.59+b*.11);u[x,y]=tuple(max(0,min(255,int(v+(k-level)*min(1,v/level))))for k in c)
 xx=40+385*i;photo(pic.crop((mx-89,my-89,mx+89,my+89)),xx,102,365);txt(xx,525,t,25,'#192321','zh')
save('ring')
