from PIL import Image
from pathlib import Path
p=Path(__file__).resolve().parent;im=Image.new('RGB',(1480,1520),'#eeeeee');
for i,f in enumerate(sorted(p.glob('0?*.png'))):
 a=Image.open(f);print(f.name,a.size,a.getbbox());a=a.crop(a.getbbox());a.thumbnail((706,480));im.paste(a,(i%2*740+(740-a.width)//2,i//2*505+13),a)
im.thumbnail((1250,1250));im.save(p/'contact.jpg',quality=94)
