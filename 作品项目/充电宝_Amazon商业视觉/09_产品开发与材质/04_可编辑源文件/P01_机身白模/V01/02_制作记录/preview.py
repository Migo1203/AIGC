from pathlib import Path
from PIL import Image
p=Path(__file__).parent; im=Image.new('RGB',(345*4,432*2),'#757b84');
for i,f in enumerate(sorted(p.glob('0?_*.png'))):
 a=Image.open(f);im.paste(a,(i%4*345,i//4*432),a)
im.save(p/'check.jpg',quality=94)
