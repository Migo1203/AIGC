from PIL import Image
from pathlib import Path
import sys
p=Path(__file__).resolve().parent; d=p if len(sys.argv)<2 else p.parent/'01_材质渲染';sheet=Image.new('RGB',(1404,842),'#fafafa')
for f in d.glob('0*.png'):
 i=int(f.stem[:2])-1;im=Image.open(f);im.thumbnail((468,421),Image.Resampling.LANCZOS);sheet.paste(im,(468*(i%3),421*(i//3)))
sheet.save(p/'inspection.jpg',quality=95)
