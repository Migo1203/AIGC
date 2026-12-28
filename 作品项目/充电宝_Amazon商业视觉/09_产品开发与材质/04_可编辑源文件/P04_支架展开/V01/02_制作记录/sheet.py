from PIL import Image,ImageDraw
from pathlib import Path
import sys
D=Path(__file__).resolve().parent;F=D if len(sys.argv)==1 else D.parent/'01_状态渲染';sheet=Image.new('RGB',(1560,832),'#dfe4e8')
for p in sorted(F.glob('0?_*.png')):
 try:im=Image.open(p).convert('RGB');im.thumbnail((520,416));i=int(p.name[:2])-1;sheet.paste(im,(i%3*520,i//3*416))
 except:pass
sheet.save(D/'sheet.jpg',quality=95)
