from PIL import Image
from pathlib import Path
import sys
p=Path(__file__).resolve().parent; d=p if len(sys.argv)<2 else p.parent/'01_材质渲染';sheet=Image.new('RGB',(1368,820),'#fafafa')
for i in range(6):
 f=d/('ABC'[i%3]+('_Body' if i<3 else '_Detail')+'.png')
 if f.exists():
  im=Image.open(f);im.thumbnail((456,410),Image.Resampling.LANCZOS);sheet.paste(im,(456*(i%3),410*(i//3)))
sheet.save(p/'inspection.jpg',quality=95)
