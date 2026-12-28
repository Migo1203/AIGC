from pathlib import Path
from PIL import Image
import sys
D=Path(__file__).resolve().parent;R=D.parent/'01_材质渲染' if 'final' in sys.argv else D
for sheet,ids in enumerate(((1,2,3,4,5,6),(7,8,9,10,11,12),(13,14,17,15,16,18))):
 im=Image.new('RGB',(1260,756),'#dedede')
 for j,i in enumerate(ids):
  imgs=list(R.glob(f'{i:02d}_*.png'))
  if imgs:
   a=Image.open(imgs[0]);a.thumbnail((420,378),Image.Resampling.LANCZOS);im.paste(a,(420*(j%3),378*(j//3)))
 im.save(D/f'proof{sheet}.jpg',quality=96)
