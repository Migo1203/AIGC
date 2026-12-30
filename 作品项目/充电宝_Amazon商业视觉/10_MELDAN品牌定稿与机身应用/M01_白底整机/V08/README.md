# MELDAN Loop 10K · L10｜M01 V08

**AAAAA 已确认**：暖瓷白采用 V07 铭牌浓度，系列 Loop，型号 L10，产品简称 MELDAN Loop 10K。全称 **MELDAN Loop 10K Magnetic Power Bank**。包装和案例使用对外名称；机身握持面只印 MELDAN，磁吸面印短型号与规格。四个配色共用同一型号，A/B/C/G 为工程配色代号。One less thing to pack. 是本款传播主题。

![整机与局部](L10_Plate.jpg)

[高清对照](L10_Plate.png) · [可编辑对照板](L10_Plate.svg) · [两行铭牌 SVG](03_品牌资产/MELDAN_L10.svg) · [铭牌遮罩](03_品牌资产/MELDAN_L10.png) · [主标 SVG](03_品牌资产/MELDAN_V12_Graphite.svg)

| Blender 5.0 工程 | 握持面印色 | 铭牌系数 | Cycles 验证 |
|---|---|---|---|
| [A 石墨黑](MELDAN_Loop_10K_L10_A_Graphite.blend) | V05 浅灰 | 0.70 | [整机](01_验证渲染/A_contact.png) · [局部](01_验证渲染/A_detail.png) |
| [B 暖瓷白](MELDAN_Loop_10K_L10_B_Porcelain.blend) | 暖灰 #938476 | 0.91 | [整机](01_验证渲染/B_contact.png) · [局部](01_验证渲染/B_detail.png) |
| [C 冷钛银](MELDAN_Loop_10K_L10_C_Titanium.blend) | 蓝灰 #647689 | 0.70 | [整机](01_验证渲染/C_contact.png) · [局部](01_验证渲染/C_detail.png) |
| [G 浅玫瑰金](MELDAN_Loop_10K_L10_G_RoseGold.blend) | 玫瑰灰 #956F6D | 0.70 | [整机](01_验证渲染/G_contact.png) · [局部](01_验证渲染/G_detail.png) |

## 工程与核验

- 四份工程独立打开即可，全部外部图像已内嵌。08–19 以整数帧切换静态镜头。13 磁吸面、11 背板、14 手机吸附、16 支架。用渲染视图或 F12 查看。01 Shell → MELDAN / ink 调整主标；03 Contact → Plate / artwork 读取新铭牌。印刷系数为 Blender 混合值，不代表实物油墨浓度。
- A/C/G 取 V06，B 取 V07。保留 42 × 6.3 mm 贴图范围、印字位置及 V12 主标，仅在铭牌第一行加入 L10。SVG 以 Arial 排版；对照板说明另用微软雅黑，位图为内嵌渲染，并未转成矢量。下方规格行与原版遮罩逐像素一致。已重开四份工程，核对各 12 个机位、对象数与网格顶点数、原 Logo 印色、磁吸环颜色、主标及 L10 遮罩内容；第 13 帧各出整机和局部。未声称全机位均已实渲。
- [V06 印色](../V06/V06_Series.jpg) · [V07 暖瓷白](../V07/B_Plate.jpg) · [V07 命名对照](../V07/Naming.jpg)。旧稿仅供过程回溯，以本版为生产来源。仓库仅保留前两轮对照板，历史 Blender 工程保留在本地。02_制作记录 中的 build.py / mask.py 为制作记录，重建需要本地历史源；日常使用直接打开上述已打包工程。项目命名为作品集创意决定，未作商标核查。
