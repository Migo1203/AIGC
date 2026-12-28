from PIL import Image
from pathlib import Path
import sys
D=Path(__file__).parent
p=D.parent/'01_状态渲染' if len(sys.argv)>1 else D
out=Image.new('RGB',(1440,768),'grey')
for i,im in enumerate(sorted(p.glob('0*.png'))):
 img=Image.open(im);img.thumbnail((480,384));out.paste(img,(480*(i%3),384*(i//3)))
out.save(D/'review.jpg',quality=95)
