from PIL import Image
from pathlib import Path
im=Image.new('RGB',(1440,648),'#fafafa')
for f in sorted(Path('../01_配色渲染').glob('*.png')):
 a=Image.open(f).convert('RGB'); j=int(f.name[:2])-1; im.paste(a.resize((360,324),Image.Resampling.LANCZOS),(360*(j%4),324*(j//4)))
im.save('proof.jpg',quality=95)
