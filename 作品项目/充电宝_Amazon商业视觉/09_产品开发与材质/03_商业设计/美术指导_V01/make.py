from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi
import base64,xml.etree.ElementTree as ET
p=Path(__file__).parent
img=next((p.parents[1]/'01_源产品').glob('01_V12*png'))
def start(w,h):return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
a=Image.new('RGB',(3200,2000),'white');photo=Image.open(img).resize((1772,1772),Image.Resampling.LANCZOS);a.paste(photo,(1508,-6));d=ImageDraw.Draw(a)
s=[start(1600,1000),'<rect width="1600" height="1000" fill="white"/>','<defs><clipPath id="crop"><rect width="1600" height="752"/></clipPath></defs>',f'<g id="photo-V12" clip-path="url(#crop)"><image x="754" y="-3" width="886" height="886" xlink:href="data:image/png;base64,{base64.b64encode(img.read_bytes()).decode()}"/></g>']
ink='#191C20';logo=[]
def arc(x,y,r,lo,hi):return [(x+r*cos((lo+(hi-lo)*i/64)*pi/180),y+r*sin((lo+(hi-lo)*i/64)*pi/180)) for i in range(65)]
def line(pts,col=ink):
 points=' '.join(f'{x:.3f},{y:.3f}' for x,y in pts);logo.append(f'<polyline points="{points}" stroke="{col}" stroke-width="12" fill="none" stroke-linejoin="round"/>');d.line([(round(156+x*1.54),round(130+y*1.54)) for x,y in pts],fill=col,width=18,joint='curve')
line([(8,65),(8,9)]+arc(34,24.5,15.5,-90,90)+[(8,40)]);line([(31,38),(51,62)]);line(arc(95,34,26,0,360));line([(130,6),(153,59),(158,59),(181,6)]);line([(198,3),(198,59),(236,59)]);line(arc(271,34,26,0,270));line(arc(271,34,26,283,347),'#E96B2B');lm='<g id="ROVLO">'+''.join(logo)+'</g>'
(p/'ROVLO.svg').write_text(start(306,69)+'<title>ROVLO</title>'+lm+'</svg>',encoding='utf8');s.append(f'<g transform="translate(78 65) scale(.77)">{lm}</g>')
def text(x,y,t,z,c=ink,w=400,ls=0,f='Arial'):
 fn={'Arial':'arialbd.ttf' if w==700 else 'arial.ttf','Microsoft YaHei':'msyhbd.ttc' if w==700 else 'msyh.ttc','Consolas':'consola.ttf'}[f];font=ImageFont.truetype('C:/Windows/Fonts/'+fn,2*z)
 s.append(f'<text x="{x}" y="{y}" font-family="{f},sans-serif" font-size="{z}" font-weight="{w}" letter-spacing="{ls}" fill="{c}">{t}</text>');offset=2*x
 for ch in t:
  d.text((round(offset),y*2),ch,font=font,fill=c,anchor='ls');offset+=font.getlength(ch)+ls*2
s.append('<g id="messaging">');text(79,227,'L10',25,'#B54C1C',700,1.6);text(158,227,'MAGNETIC POWER BANK',21,'#40444A',700,2)
text(71,369,'One less',120,w=700,ls=-6.2);text(71,490,'thing to pack.',120,w=700,ls=-6.2)
text(79,577,'The carry loop doubles as a',37,'#474C50',ls=-.8);text(79,624,'USB-C charging cable.',37,'#474C50',ls=-.8)
s.append('</g><g id="guide"><rect x="0" y="752" width="1600" height="248" fill="#191C20"/>');d.rectangle((0,1504,3200,2000),fill=ink)
text(78,813,'ROVLO    /    ART DIRECTION     01',19,'#ADB3B7',400,1.7,'Consolas')
text(78,885,'科技生活方式',38,'#FFFFFF',700,0,'Microsoft YaHei');text(78,938,'让挂绳的弧线把视线引向插头。',24,'#C3C7CB',400,0,'Microsoft YaHei')
for i,(col,lab,desc) in enumerate([('#303338','Graphite','机身与暗部'),('#F3F1EC','Chalk','生活场景底色'),('#E96B2B','Copper','接头与动作提示'),('#53D6E4','Cyan','仅用于屏显')]):
 x=628+i*229;s.append(f'<rect x="{x}" y="804" width="207" height="20" fill="{col}"/>');d.rectangle((x*2,1608,x*2+414,1648),fill=col);text(x,882,lab,29,'#FFFFFF',700,-.6);text(x,931,desc,21,'#D4D7DA',400,0,'Microsoft YaHei')
s.append('</g></svg>');(p/'direction.svg').write_text('\n'.join(s),encoding='utf8');ET.parse(p/'direction.svg');ET.parse(p/'ROVLO.svg');a.resize((1600,1000),Image.Resampling.LANCZOS).save(p/'direction.png')
