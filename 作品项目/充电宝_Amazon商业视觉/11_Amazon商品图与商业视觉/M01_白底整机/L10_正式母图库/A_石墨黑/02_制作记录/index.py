from pathlib import Path
import sys,hashlib,base64,io,struct
from PIL import Image, ImageChops
from xml.etree import ElementTree as ET
P=Path(__file__).resolve().parents[1];R=P/'01_透明原片';v8=P.parents[1]/'V08';sys.path.insert(0,str(v8/'02_制作记录'));import board as b
names=['磁吸面整机','侧屏低机位','挂绳收纳','握持曲面','吸附与拔线','磁吸面与侧屏','吸附与收纳','自带线接入手机','展开支架','侧屏特写','USB-C 插头特写','单机拔线']
files=sorted(R.glob('*.png'));assert len(files)==12
v=b.top(2230,2110,'GRAPHITE     /     L10     ·     08 – 19');rows=[]
for i,f in enumerate(files):
 j=i+8;assert f.name.startswith(f'{j:02}_') and f.read_bytes()[24:26]==bytes([16,6])
 with Image.open(f) as im:
  im.load();w,h=im.size;assert w==h and im.mode=='RGBA';a=im.getchannel('A');x0,y0,x1,y1=a.getbbox();edge=min(x0,y0,w-x1,h-y1);print(j,'edge',edge,'px',a.getextrema());assert a.getextrema()[1]==255
  if j not in (17,18):assert edge>0 and a.getextrema()[0]==0
 x=50+i%4*537;y=187+i//4*616
 v+=f'<g id="shot_{j:02}">'+b.image(f,x,y,519,519)+b.text(x,y+567,f'{j:02}',29,600,'#b14a19')+b.text(x+65,y+567,names[i],29,500)+b.text(x+519,y+567,str(w)+' px',22,400,b.dim,'end')+'</g>'
 rows.append('| ['+f'{j:02} · '+names[i]+'](01_透明原片/'+f.name+') | '+str(w)+' | '+('局部特写，允许出框' if j in [17,18] else str(edge)+' px')+' |')
v+=b.rect(50,2037,2130,2,b.line)+b.text(50,2083,'石墨黑    /    Blender Cycles    ·    16-bit RGBA',24,500,b.dim)+b.text(2180,2083,'机位编号对应 Blender 时间轴帧号',24,400,b.dim,'end');b.finish(P/'L10_Graphite',2230,2110,v,(1420,1360))
body='''# MELDAN Loop 10K · L10｜石墨黑产品视觉母图库

[12 机位预览](L10_Graphite.png) · [可编辑索引](L10_Graphite.svg) · [V08 已打包工程](../../V08/MELDAN_Loop_10K_L10_A_Graphite.blend) · [四款产品定稿](../../V08/README.md)

![机位索引](L10_Graphite.jpg)

## M01 双视图 · 作品集采用版

[2600 × 2600 PNG](03_双视图/M01_Loop_10K_A.png) · [三层 PSD](03_双视图/M01_Loop_10K_A.psd) · [双视图 SVG](03_双视图/M01_Loop_10K_A.svg) · [预览](M01_Loop_10K_A.jpg)

沿用 V04 A 构图。左侧 19 拔线，右侧 14 吸附收纳，同一产品两个状态，非双件装；手机为道具。2026-12-30 确认按当前构图及效果采用，不改图。未核验上架资格。两个机位以新渲染原片为来源，曲线及局部锐化应用于衍生图，14 的支架开启槽沿用此前橙色校正方向。PSD 为白底与两个独立机位；单个机位的手机和产品是合并渲染，文字在材质里。SVG 只保留独立视图及背景，不是全矢量。索引说明文字为 Arial / 微软雅黑，字体未打包。

## 透明原片（未做后期）

所有机位均取自 V08 石墨黑。按帧号在 Blender 切换，非连续动画。PNG 为 16 位每通道 RGBA，索引预览叠白底。最小余量按非零 Alpha 外接框到画布边缘计。17、18 为局部视图，不要求完整轮廓。其他三个配色当前只有 V08 工程及铭牌验证图。[M02 自带线构图提案](../../../M02_自带线/V01/使用说明.md)另行审阅。

| 原片 | 方图边长 px | 最小余量 |
|---|---:|---:|
'''
(P/'README.md').write_text(body+'\n'.join(rows)+'\n',encoding='utf8');(P/'SHA256SUMS.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(P).as_posix()+'\n' for f in sorted(P.rglob('*')) if f.is_file() and f.suffix in ['.png','.jpg','.psd','.svg','.py','.md']),encoding='utf8')
