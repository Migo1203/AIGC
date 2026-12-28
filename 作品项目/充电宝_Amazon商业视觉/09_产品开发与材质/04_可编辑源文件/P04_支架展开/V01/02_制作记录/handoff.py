from pathlib import Path
import xml.etree.ElementTree as ET,hashlib,base64
from PIL import Image
D=Path(__file__).resolve().parent;P=D.parent;R=P.parents[2];raw=P/'01_状态渲染';hashfile=lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
source=R/'04_可编辑源文件/P03_自带线/V02_C/P03_Dock_C.blend';assert hashfile(source)=='433b98b77bcc71c621e8d6d663a793756c9d249e1a9c232645e4b5de869a60aa'
blend=P/'P04_Stand_V01.blend';h=hashfile(blend);print(h);files=sorted(raw.glob('*.png'));assert len(files)==6
for n,imgs in [('P04_Review',files[:4]),('P04_Detail',files[4:])]:
 x=ET.parse(P/(n+'.svg')).getroot();ids=[item.get('id') for item in x.iter() if item.get('id')];assert len(ids)==len(set(ids));pics=x.findall('.//{*}image');assert len(imgs)==len(pics)
 for f,pic in zip(imgs,pics):
  with Image.open(f) as im:assert im.size==(1440,1152);im.verify()
  assert base64.b64decode(pic.get('{http://www.w3.org/1999/xlink}href').split(',')[1])==f.read_bytes()
 with Image.open(P/(n+'.png')) as im:assert im.size==(int(x.get('width')),int(x.get('height')));im.verify()
 print(n,'OK')
entry=f'''# P04｜折叠支架 V01 · 待审

[打开 Blender 工程](P04_Stand_V01.blend) · [四态对照](P04_Review.png) · [转轴与正面](P04_Detail.png) · [6 张原图](01_状态渲染/)  
[四态 SVG](P04_Review.svg) · [细节 SVG](P04_Detail.svg) · [上一阶段 P03 V02-C](../../P03_自带线/V02_C/P03_Dock_C.blend)

用左右方向键逐帧切换，小键盘 0 返回相机。六个机位对应四种静态姿态，不是连续展开动画。支架角以贴合背板为 0°，屏幕仰角以屏幕平面与桌面之间的锐角表示。

| 帧 | 状态 | 支架打开 | 屏幕与桌面夹角 | 接触与走线 |
|---|---|---|---|---|
| 01 | 机身独立展开 | 54° | — | 机身底部与支架末端接触桌面，线头收纳 |
| 02 | 竖屏磁吸 | 55° | 54.5° | 手机底边和支架着地，线头收纳 |
| 03 | 横屏磁吸 | 72° | 69.8° | 机身侧边和支架着地，线头收纳 |
| 04 | 横屏有线 | 72° | 69.8° | 横屏磁吸，L 形插头接手机侧边 |
| 05 / 06 | 转轴近景 / 横屏正面 | 54° / 72° | — / 69.8° | 复用 01 / 04 的姿态 |

## 继续编辑

模型从 P03 C 版另存。S00 控制支架，P04 / Assembly 控制整机旋转及高度。横屏时沿用 132 mm 线芯中心线、80 股编织和 C 版弯头，另设 D / E 两套姿态形态键；手机为 74 × 151 × 8.2 mm 的比例占位，屏幕图为自制插图，已打包进工程。桌面和灯在编辑视图中隐藏，渲染时可见。图板的 PNG 为嵌入位图，SVG 标题和说明可编辑，字体为 Arial、Microsoft YaHei 及系统无衬线回退。未验证其他编辑器的导入效果。

## 模型检查与限制

- 打开保存的工程检查：0–72° 每 1° 检查支架板与机壳、内衬的几何干涉。所查姿态未发现穿插。另检查静态接触点、线长、插头和线端对位。[状态与接触记录](02_制作记录/render.log) · [支架与插头检查](02_制作记录/clearance.log)
- 竖屏按当前手机位置插线，插头外壳最低点低于桌面约 6.5 mm，因此只展示横屏有线。横屏由机身和支架承托，手机边框约高出桌面 1.61 mm，侧面数显玻璃约高出 0.36 mm。若改变手机尺寸、倾角或支架位置，须复核。
- 这是三维姿态检查，并非对摩擦、重心、转轴阻尼、材料疲劳、桌面稳定性或充电性能的验证。当前仅供本地审阅。

建模文件 SHA-256：`{h}`
'''
(P/'README.md').write_text(entry,encoding='utf8');print('P04 readme',P)
