from PIL import Image, ImageStat, ImageChops
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent
for fname,bounds in [('D01_Closed.png',(975,919,1210,1060)),('D04_Lift.png',(420,503,1155,775)),('D03_Inside.png',(490,930,730,1160))]:
    a,b=[Image.open(q/'01_结构审稿'/fname).convert('RGB').crop(bounds) for q in [P.parent/'V03',P]]
    d=ImageChops.difference(a,b);mean=tuple(round(k,3) for k in ImageStat.Stat(d).mean)
    def orange(im):return {i for i,(r,g,b) in enumerate(im.getdata()) if r>g*1.45 and r>b*1.7 and r>49}
    u,v=orange(a),orange(b);print(fname,'region',bounds,'MAE',mean,'orange pixels',len(u),len(v),'mask IoU',round(len(u&v)/len(u|v),5))
    if fname.startswith(('D01','D04')):assert len(u&v)/len(u|v)>.94
