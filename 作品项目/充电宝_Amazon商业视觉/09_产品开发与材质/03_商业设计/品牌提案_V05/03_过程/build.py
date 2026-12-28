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
 path=p/'02_可编辑SVG'/(n+'.svg');path.write_text('\n'.join(svg+['</svg>']),encoding='utf-8');ET.parse(path);im.resize((W,H),Image.Resampling.LANCZOS).save(p/'01_预览'/(n+'.png'))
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

# V05 | Working direction, derived from the V04 editorial layout kit.
preview=p/'01_预览'; burg='#421F23';red='#B3402E';ink='#222120';muted='#605B55';bone='#F6F2EA';ash='#BCB5AC';dark='#261A1D'
def group(n):svg.append(f'<g id="{n}">')
def close():svg.append('</g>')
def stroke(x,y,w,col=red):
 group('cross-out');q=[(0,3),(.08,1),(.24,1),(.55,-6),(.84,-8),(1,-11),(.965,-5),(.64,-2),(.44,-1),(.13,6),(.02,7)]
 pts=[(x+a*w,y+b*w/260) for a,b in q];d.polygon([(round(a*S),round(b*S)) for a,b in pts],fill=col);svg.append('<polygon fill="'+col+'" points="'+' '.join(f'{a:.1f},{b:.1f}' for a,b in pts)+'"/>');line([(x+w*.06,y+w*.041),(x+w*.42,y+w*.003),(x+w*.87,y-w*.019)],col,2);close()
def hair(x,y,w,c=ash):rect(x,y,w,1,c)
def tag(x,y,t,color=burg):rect(x,y-19,6,20,red);txt(x+22,y,t,24,color,'code',1.2)
def listblock(x,y,w,sz,dy):
 group('packing-list');hair(x,y,w)
 for j,t in enumerate(['Phone','Power bank','Extra cable']):
  b=y+dy*j+int(dy*.705);txt(x,b-2,'0'+str(j+1),int(sz*.63),muted,'code',1);tx=x+int(w*.21);tw=txt(tx,b,t,sz,ink,'plain',-.5);hair(x,y+dy*(j+1),w)
 stroke(tx-13,b-int(sz*.3),tw+31);close()
# preserve all contours; isolate light neutral background and enclosed area of the loop
front=loop.copy();a=front.convert('L').point(lambda v: 255 if v>190 else 0)
for z in [(1,1),(810,750)]:ImageDraw.floodfill(a,z,128)
a=a.point(lambda v: 0 if v==128 else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.56));front.putalpha(a);front=front.crop((169,64,974,891));print('product bounds',front.getbbox())
def cast(x,y,w):
 s=Image.new('L',(900,170));sd=ImageDraw.Draw(s);sd.ellipse((68,64,807,112),fill=96);s=s.filter(ImageFilter.GaussianBlur(22));s2=Image.new('L',s.size);ImageDraw.Draw(s2).ellipse((182,78,649,101),fill=56);s=ImageChops.add(s,s2.filter(ImageFilter.GaussianBlur(13)));q=Image.new('RGBA',s.size,(34,24,18));q.putalpha(s);photo(q,x,y,w)
def face(x,y,w):
 group('graphite-device');cast(x-int(w*.09),y+int(w*.989),int(w*.877));photo(front,x,y,w);close()
# 01 | desktop campaign
W,H=1800,1110;start(bone);group('backdrop');grain(0,0,W,H,'#E4DED2','#FFFEF9');close()
group('editorial-heading');tag(94,112,'MAGNETIC POWER BANK');txt(82,326,'One less',177,ink,'headline',-9);txt(86,490,'thing to pack.',150,burg,'ital',-7);close()
group('reason');txt(94,595,'The carry loop doubles as a',45,ink,'plain',-1.2);txt(94,652,'USB-C charging cable.',45,ink,'plain',-1.2);close()
listblock(95,758,514,36,84);face(921,117,809);save('01_campaign')
# 02 | detail and usage, no checklist. Two independently framed images.
W,H=1800,1110;start(burg);group('editorial-heading');txt(86,166,'The loop',135,bone,'headline',-6);txt(89,302,'is the cable.',134,bone,'ital',-5);close()
left=(0,393,885,511);panel(*left);grain(*left,'#D8CCBA','#FAF8F0');detail=weave.crop((0,155,1115,799));alpha=detail.convert('L').point(lambda i: 255 if i>211 else 0)
for pt in [(0,0),(0,312),(275,642)]:
 if alpha.getpixel(pt)==255:ImageDraw.floodfill(alpha,pt,128)
alpha=alpha.point(lambda i:0 if i==128 else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1));detail.putalpha(alpha);photo(detail,0,393,885);end(*left)
right=(900,0,900,904);panel(*right);grain(*right,'#D8CCBA','#FAF8F0');photo(subject,876,-7,976);end(*right)
group('detail-caption');txt(89,991,'01',28,'#E3B4A0','code');txt(165,994,'Braided nylon loop',40,bone,'headline',-1);txt(165,1047,'Looped when not in use.',32,bone,'plain',-.1);txt(952,991,'02',28,'#E3B4A0','code');txt(1030,994,'Built-in USB-C cable',40,bone,'headline',-1);txt(1030,1047,'No separate cable to pack.',32,bone,'plain',-.1);close();save('02_materials')
# 03 | Front print artwork only; no provisional brand or SKU.
W,H=800,1100;start(bone);group('category');tag(58,83,'10,000 mAh');txt(53,184,'Magnetic',90,ink,'headline',-4.8);txt(52,275,'Power Bank',90,ink,'headline',-4.8);close();face(127,315,551)
group('specification');hair(58,971,684);txt(58,1037,'30 W wired',30,ink,'bold',-1);rect(380,1007,1,38,ash);txt(417,1037,'15 W wireless',30,ink,'bold',-1);close();save('03_carton')
# 04 | separate campaign insert
W,H=720,900;start('#FAF6EF');group('headline');rect(0,0,720,16,burg);tag(65,103,'BEFORE YOU GO');txt(61,242,'One less',111,ink,'headline',-5.5);txt(64,350,'thing to pack.',103,burg,'ital',-4);close();listblock(66,432,590,38,92);txt(66,793,'The carry loop doubles as a',35,ink,'plain',-.5);txt(66,838,'USB-C charging cable.',35,ink,'plain',-.5);save('04_insert')
# 05 | vertical reflow, the checklist is omitted in this view
W,H=1080,1350;start(bone);grain(0,0,W,H,'#E5DFD4','#FFFEF9');tag(71,94,'MAGNETIC POWER BANK');txt(63,248,'One less',157,ink,'headline',-8);txt(66,390,'thing to pack.',151,burg,'ital',-6);face(250,444,627);hair(71,1154,936);txt(70,1233,'The carry loop doubles as a',48,ink,'plain',-1.5);txt(70,1294,'USB-C charging cable.',48,ink,'plain',-1.5);save('05_mobile')
# 06 | presentation mockup. Flat print artwork remains in 03 and 04.
W,H=1800,1110;start('#D9D1C3');bak=texture(W,H,'#AD9F90','#F5EDDC');im=bak.resize((W*S,H*S),Image.Resampling.LANCZOS).convert('RGBA');
def obj(img,cx,cy,ang,h,thick):
 h=h*S; w=round(h*img.width/img.height);im0=img.resize((w,h),Image.Resampling.LANCZOS).convert('RGB');t=texture(w,h,'#DAD5CE','#FFFFFF');im0=Image.blend(im0,ImageChops.multiply(im0,t),.37);top=im0.convert('RGBA').rotate(ang,resample=Image.Resampling.BICUBIC,expand=True);m=top.getchannel('A');x=cx*S-top.width//2;y=cy*S-top.height//2
 for off,blur,alpha in [(thick*2+11,thick+18,87),(thick+6,thick//2+6,105)]:
  mask=Image.new('L',im.size);mask.paste(m,(x+int(off*S*.67),y+off*S));shade=Image.new('RGBA',im.size,(42,28,18));shade.putalpha(mask.filter(ImageFilter.GaussianBlur(blur*S)).point(lambda v:v*alpha//255));im.alpha_composite(shade)
 for j in range(thick*S,0,-1):
  edge=Image.new('RGBA',top.size,'#502628' if j>thick*S*.3 else '#C0B7A9');edge.putalpha(m);im.alpha_composite(edge,(x+j//3,y+j))
 im.alpha_composite(top,(x,y))
obj(Image.open(preview/'03_carton.png'),549,528,8,900,31);obj(Image.open(preview/'04_insert.png'),1312,570,-9,689,2);im.convert('RGB').resize((W,H),Image.Resampling.LANCZOS).save(preview/'06_mockup.png')
for n in preview.glob('*.png'):
 pic=Image.open(n);pic.thumbnail((864,540),Image.Resampling.LANCZOS);pic.save(p/'03_过程'/(n.stem+'.jpg'),quality=93)

# Design language, internal review only.
W,H=1800,1110;start('#F8F6F0');group('heading');tag(87,94,'PROJECT 03   /   VISUAL DIRECTION');txt(1518,94,'V05   /   25.12',23,ink,'code');hair(87,131,1626);close()
group('type');txt(87,205,'01     标题与信息',30,burg,'cn');txt(74,390,'One less',185,ink,'headline',-10);txt(80,550,'thing to pack.',165,burg,'ital',-7);txt(86,661,'Swis721 BT Bold    +    Times New Roman Italic',26,muted,'plain');txt(87,730,'USB-C    /    GRAPHITE     01    02    03',32,ink,'code');txt(87,779,'Consolas    /    Arial',25,muted);close()
group('stroke-study');txt(1060,205,'02     清单划线',30,burg,'cn');txt(1063,362,'03',33,muted,'code');txt(1173,365,'Extra cable',78,ink,'plain',-3);stroke(1153,342,411);txt(1060,459,'划去额外要带的东西，不划掉产品功能。',28,ink,'zh');close()
group('colour-study');txt(1060,594,'03     用色',30,burg,'cn');
for i,(col,lab) in enumerate([(bone,'纸白'),(ink,'石墨'),(burg,'酒红'),(red,'朱砂')]):
 x=1060+i*164;rect(x,641,151,86,col);txt(x,775,lab,24,ink,'zh');txt(x,813,col,22,muted,'code')
close();hair(87,866,1626);group('notes');txt(87,941,'04     使用原则',30,burg,'cn');txt(87,1019,'首屏看整机，第二眼看懂挂绳。清单用于出门场景，不代替配件表。接头色暂不跟随品牌色。',31,ink,'zh');close();save('07_visual_system')
thumb=Image.open(preview/'07_visual_system.png');thumb.thumbnail((864,540));thumb.save(p/'03_过程/07_visual_system.jpg',quality=95)
