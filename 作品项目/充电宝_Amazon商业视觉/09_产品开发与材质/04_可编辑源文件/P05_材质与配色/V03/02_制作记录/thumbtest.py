from pathlib import Path
from PIL import Image, ImageDraw
D=Path(__file__).resolve().parent
P=D.parent
im=Image.new('RGB',(800,2*212+42),'#f7f7f4'); draw=ImageDraw.Draw(im)
for j,n in enumerate([13,14,15,16,0,4,5,6]):
    f=next((P/'01_材质渲染').glob(f'{n:02d}_*.png')) if n else P.parent/'V02'/'01_材质渲染'/'01_Grip.png'
    x=10+(j%4)*200;y=16+(j//4)*222
    im.paste(Image.open(f).convert('RGB').resize((180,162),Image.Resampling.LANCZOS),(x,y))
    draw.text((x,y+174),['13 / SILVER','14 / DARK','15 / SILVER','16 / DARK','V02 / STUDIO','04 / A','05 / B','06 / C'][j],fill='#283541')
im.save(D/'thumbtest.png')
