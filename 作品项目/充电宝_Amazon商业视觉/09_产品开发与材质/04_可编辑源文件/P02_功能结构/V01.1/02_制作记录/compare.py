from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;im=Image.new('RGB',(1610,792),'#eeeff0');d=ImageDraw.Draw(im)
for i,(n,label) in enumerate([('before','V01    /    修复前'),('after','V01.1    /    修复后')]):
 a=Image.open(D/(n+'.png')).convert('RGB').crop((140,91,940,795));x=i*810;im.paste(a,(x,88));d.text((x+33,41),label,fill='#242c34',font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',31),anchor='lm')
im.save(D.parent/'P02_Corner_Compare.png');im.thumbnail((1050,600));im.save(D/'check.jpg',quality=94)
