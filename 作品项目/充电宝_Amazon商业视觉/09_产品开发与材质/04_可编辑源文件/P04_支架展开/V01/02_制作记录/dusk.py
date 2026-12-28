import zlib,struct
import numpy as np
from pathlib import Path
h,w=920,1920
v,u=np.mgrid[0:h,0:w];x=u/w;y=1-v/h
rng=np.random.default_rng(138)
def mix(a,b,t):
 t=np.clip(t,0,1)[:,:,None];return (1-t)*a+t*b
a=mix(np.array([255,162,88]),np.array([35,74,106]),(y-.38)*1.62)
a=mix(a,np.array([255,207,147]),np.exp(-(((x-.64)*2.08)**2+(y-.53)**2)*8)*.94)
r=np.hypot((x-.64)*2.08,y-.58);a=mix(a,np.array([255,105,37]),(.122-r)*500)
for j,(base,off,tone) in enumerate([(.48,.2,[155,108,89]),(.416,.58,[111,83,79]),(.345,.31,[61,66,78]),(.23,.0,[31,46,62]),(.13,.48,[13,27,42])]):
 xx=x+off;z=base+.106*np.sin(6.28*xx+.51*j)+.025*np.cos(17*xx)+.022*np.sin(25*xx-.8*j)
 for k in range(7):z+=.006*(.68**k)*np.sin(x*(61*2.06**k)+j+k*.453)
 color=np.array(tone)+np.clip((z-y)*145,0,27)[:,:,None];a=mix(a,color,(z-y)*750)
a=np.clip(a+rng.normal(size=(h,w,1))*1.25,0,255).astype('uint8');
def chunk(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d))
Path(__file__).with_name('Dusk.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in a)))+chunk(b'IEND',b''))
