from mask import P,A,preview
from pathlib import Path
from PIL import Image
import base64,io,xml.etree.ElementTree as ET
ink='#1e252b';dim='#505963';paper='#f5f4f0';line='#cdcec9'
def rect(x,y,w,h,c):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def text(x,y,v,sz,wt=400,col=ink,anchor='start'):return f'<text x="{x}" y="{y}" font-size="{sz}" font-family="Arial, Microsoft YaHei, sans-serif" fill="{col}" font-weight="{wt}" text-anchor="{anchor}">{v}</text>'
def image(f,x,y,w,h):
 im=Image.open(f).convert('RGBA');bg=Image.new('RGB',im.size,'white');bg.paste(im,mask=im.getchannel('A'));buf=io.BytesIO();bg.resize((w,h),Image.Resampling.LANCZOS).save(buf,'PNG');return f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>'
def finish(f,w,h,v,limit=(1450,1100)):
 svg=f.with_suffix('.svg');svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{v}</svg>',encoding='utf8');ET.parse(svg);im=preview(svg,w,h);im.save(f.with_suffix('.png'));im.thumbnail(limit,Image.Resampling.LANCZOS);im.save(f.with_suffix('.jpg'),quality=96,subsampling=0)
def top(w,h,t):
 logo=(A/'MELDAN_V12_Graphite.svg').read_text(encoding='utf8').split('</title>')[1].split('</svg>')[0]
 return rect(0,0,w,h,paper)+'<g transform="translate(48 40) scale(.54)">'+logo+'</g>'+text(387,89,'Loop 10K',49,500)+text(w-50,84,t,26,500,dim,'end')+rect(50,142,w-100,2,line)
if __name__=='__main__':
 W=2140;H=1120;v=top(W,H,'L10     /     Magnetic Power Bank                                   M01    —    V08');R=P/'01_验证渲染'
 for j,(k,cn,en) in enumerate([('A','石墨黑','Graphite'),('B','暖瓷白','Porcelain'),('C','冷钛银','Titanium'),('G','浅玫瑰金','Rose Gold')]):
  x=50+j*515;v+=f'<g id="sku-{k}">'+text(x,215,k+'   '+cn,32,600)+text(x+495,215,en,26,400,dim,'end')+image(R/(k+'_contact.png'),x,251,495,495)+image(R/(k+'_detail.png'),x,758,495,186)+'</g>'
 v+=rect(50,994,2040,2,line)+text(50,1068,'MELDAN L10 Magnetic Power Bank',34,500)+text(2090,1067,'10,000 mAh    ·    USB-C 30 W    ·    Wireless 15 W',30,400,dim,'end');finish(P/'L10_Plate',W,H,v)
