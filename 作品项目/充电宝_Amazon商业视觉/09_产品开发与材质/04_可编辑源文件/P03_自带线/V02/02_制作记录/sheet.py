from PIL import Image
from pathlib import Path
import sys
D=Path(__file__).resolve().parent;folder=D.parent/'01_状态渲染' if 'done' in sys.argv else D
out=Image.new('RGB',(1500,1000),'#dbe0e3')
for i,p in enumerate(sorted(folder.glob('[ABC]_*.png'))):
 im=Image.open(p);print(p.name,im.size,im.getbbox());im.thumbnail((500,500));out.paste(im,(i%3*500,i//3*500),im)
out.save(D/'sheet.jpg',quality=96)
