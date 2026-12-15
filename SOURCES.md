# 巡游 · 图像与素材出处

[作品首页](README.md) · [制作手记](ITERATIONS.md)

## 参考实拍与图像衍生物

实拍与渲染各自保留独立文件，便于查验。下列三份原始 JPEG 已逐一用 SHA-1 比对 Wikimedia Commons 文件记录。原图的摄影许可、署名和改动如下；许可仅指对应图片及其衍生图像。

| 用途 | 原作与摄影 | 处理及许可 |
| --- | --- | --- |
| 正立面 | [Front view of Tiananmen gate from north end of Tiananmen Square](https://commons.wikimedia.org/wiki/File:Front_view_of_Tiananmen_gate_from_north_end_of_Tiananmen_Square.jpg) · **Daniel Case**，2014-04-18 | `gallery/ref-axis.jpg`，原比例缩小、JPEG 转存。[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| 华表与侧向檐线 | [Tiananmen Gate and Huabiao](https://commons.wikimedia.org/wiki/File:Tiananmen_Gate_and_Huabiao.jpg) · **Windmemories**，2019-03-22 | `gallery/ref-angle.jpg`，上下裁切、缩小、JPEG 转存。[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 城门近景与纹理依据 | [Portrait of Chairman Mao on Tiananmen Gatetower](https://commons.wikimedia.org/wiki/File:Portrait_of_Chairman_Mao_on_Tiananmen_Gatetower.jpg) · **Siyuwj**，2014-03-31 | `gallery/ref-gate.jpg` 等比缩小。原建模底图 `reference.jpg` 的局部用于城门画像、梁枋透视校正及明度采样；对应改编图像沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。 |

源文件 SHA-1（同上表顺序）：

```text
b3014f71f8edb2e9886d752d73e655c88a98871a
d1ba5308dbf5dffad20c12a11d8cb3b9db8063c3
9b2af620c2efc7122ed86f33546b0bfb1c3d47ea
```

照片的拍摄时间、季节、建筑装饰和机位各不相同。画面对照用来观察屋面、券洞和层次，不能据此计算测绘误差。采用同许可共享的图像衍生物请保留相应作者、出处、改动说明和许可链接。

## 场景与声音

- **环境与表面**：Poly Haven 的 [Hilly Terrain 01 Pure Sky](https://polyhaven.com/a/hilly_terrain_01_puresky)、[Asphalt 02](https://polyhaven.com/a/asphalt_02)、[Fine Grained Wood](https://polyhaven.com/a/fine_grained_wood)、[Rock 01](https://polyhaven.com/a/rock_01)、[White Plaster 02](https://polyhaven.com/a/white_plaster_02)。工程结合程序天空、世界坐标映射与磨损遮罩使用。
- **街景**：[Mint](https://mint.gg/free-3d-models/) 的人物与车辆底模。工程内的 `Material sources` 列有 14 项人物和 7 项车辆来源，附录保留逐项链接。部分人物使用共享网格，适合街景与中远景。
- **配乐《Axis》**：使用 Versilian Studios 的 [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) 的 30 份采样。工程文本 `Music | Axis` 内含采样列表、版本和 CC0 全文。采样许可与本项目的编配录音分开说明。
- 上述环境贴图、底模与乐器采样的创作记录均标注为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。本仓库未给整套工程统一指定开源许可证。各项第三方资源沿用原许可，建筑形制研究和展示不表示获得任何机构背书。

## 造型考据索引

北京旅游网关于天安门的资料（文号 `47QkX2gIVKG`）用于脊饰次序，央广网 2022-01-27 的记述（`t20220127_525727796`）用于门扇与灯具的数量关系。金水桥栏杆参考故宫博物院资料 `T00066_00.pdf` 第 66 页、`u5f9254d1598ec.pdf` 第 31 页。灯笼参照人民网 2019-02-04 和中国新闻网 2014-09-30 的制作报道；植栽参考[北京日报的春季布置报道](https://xinwen.bjd.com.cn/content/s680f61bee4b0ec1c3d966983.html)。室内借鉴 [Wikimedia Commons 的城楼内部图集](https://commons.wikimedia.org/wiki/Category:Interior_of_Tiananmen)；画作、地毯与陈设按场景重绘、重组。尺寸、色彩与雕刻有艺术推演，非实测复原。

<details>
<summary>展开 R5 内嵌的英文制作与素材清单（保留历史阶段说明）</summary>

```text
Poly Haven / CC0. Texture identifiers, 2K JPEGs. Box projection in scene metres.
https://polyhaven.com/a/asphalt_02
https://polyhaven.com/a/fine_grained_wood
https://polyhaven.com/a/rock_01
https://polyhaven.com/a/white_plaster_02

World: Poly Haven, hilly_terrain_01_puresky, CC0.
Tie beam details: perspective-corrected samples of local reference.jpg.
Cloud relief and dragon geometry are interpretive, not survey data.

Planting: Beijing Municipal Forestry and Parks, April 2026 and July 2021. Pattern and positions interpreted, not surveyed.
Lighting standards: Beijing Tourism, lotus / cotton styles.
Lettering is a font approximation; no facsimile of calligraphy is claimed.

Narrative reliefs: sculptural studies with ten independently editable height fields, not replicas or scans. Street figures are optional mid-distance proxies. District is contextual, not a survey.

The northern courtyards are interpretive architecture, not a survey. Duanmen uses linked tower modules; outlying compounds represent massing and tree cover.

North screens, inlaid tea tables, studded doors and privet planting are reconstructed by eye. Window lights approximate diffuse sky return. Camera exposure recommendations are in exposure_ev.

Architectural study. Figures kept as disabled scale guides. Repousse insignia and other ornament are reconstructed approximations. World lighting combines the original spherical HDRI with a procedural upper sky.

Porticos: door lights, granite joints, capitals, coffers and bronze work modelled as interpretive construction. East and west interiors not surveyed.

Linghua screens and fittings: visual reconstruction. Leaf counts, lantern dimensions and joinery are design assumptions, not verified survey measurements.

Five primary bridge spans: historic bay counts reinterpreted on the existing deck; dragon heads, relief panels and ridge figures modelled by hand, not scans. Outer spans retain the previous reconstruction.

Five main bridges and screens are architectural interpretations, not measured drawings. The camera property exposure_ev records the Cycles exposure used per view. All exterior reconstructions and the reception room are editable.

Reference: Beijing Tourism, Ancient Capital Culture: Tiananmen, article 47QkX2gIVKG. Eight rows, each a rider and nine different ceramic guardians. Order here follows that account. Sculpture and glaze reconstructed by eye. CNR 2022-01-27 t20220127_525727796 confirms the 36 front leaves, 17 lamps, 2.8 and 2.2m diameters. Rear leaf count remains an interpretation.

Spring planting, interpreted cloud scrolls and tiered floral groups. Plant distribution and species forms are artistic reconstructions. The packed plan drives the physical flower surfaces with world-space coordinates.

Spring planting study. Visual references only, no press photographs embedded: Beijing Daily, April 28, 2025, https://xinwen.bjd.com.cn/content/s680f61bee4b0ec1c3d966983.html . Six groups of three globes. Local plant layout and scrolls interpreted.

Visitors: Mint, CC0 1.0. Static everyday figures for intermediate distances.
https://mint.gg/free-3d-models/chinese-man-in-casual-clothes
https://mint.gg/free-3d-models/chinese-woman-in-casual-clothes
https://mint.gg/free-3d-models/female-hiker
https://mint.gg/free-3d-models/hiker-with-backpack
https://mint.gg/free-3d-models/japanese-woman-in-casual-clothes
https://mint.gg/free-3d-models/korean-woman-in-casual-clothes
https://mint.gg/free-3d-models/middle-aged-man
https://mint.gg/free-3d-models/realistic-young-man-in-hoodie
https://mint.gg/free-3d-models/realistic-young-woman-in-hoodie
https://mint.gg/free-3d-models/tourist-with-camera
https://mint.gg/free-3d-models/walking-pedestrian-man
https://mint.gg/free-3d-models/walking-pedestrian-woman
https://mint.gg/free-3d-models/woman-with-shopping-bags
https://mint.gg/free-3d-models/young-man-in-white-t-shirt
Southern courtyards, shopfronts and skyline are contextual, not a cadastral reconstruction.

Reception rooms: architectural interpretation based on the Great and Small reception room photographs (Wikimedia Commons, Interior of Tiananmen). All paintings, mounts and wool carpet designs here are new artwork, not reproductions. Furniture dimensions and room positions are estimates.

Street life: CC0 1.0 Mint vehicle meshes and packed textures, retouched for distant exterior views. Placement is illustrative.
https://mint.gg/free-3d-models/black-sedan-car
https://mint.gg/free-3d-models/burgundy-sedan-car
https://mint.gg/free-3d-models/gray-crossover-suv
https://mint.gg/free-3d-models/minivan
https://mint.gg/free-3d-models/silver-electric-suv
https://mint.gg/free-3d-models/silver-sedan-car
https://mint.gg/free-3d-models/white-crossover-suv

Monument: eight floral garlands, pleats, stone mouldings and crown are interpretive carvings, not scans. People and vehicles are illustrative, intended for architectural distances.

Jinshui: nominal 1 x 0.5 m herringbone blocks, front and rear pairs of columns, and bridge guardians. Positions, relief, architectural ornament and material ageing are visual reconstructions, not surveyed data. Original exterior and interior meshes; the image of the portrait is static. Eight cloth flags and their hems have travelling wave shapes. Only the environment changes with time.

Jinshui balustrades: DPM, T00066_00.pdf, p.66; DPM u5f9254d1598ec.pdf p.31. Twenty-four channel count and relative rise follow text. Profiles, weathering and transfer of the paired east-bank fields to side spans are visual reconstructions, not measured scans.

Hexi: hand constructed dragon, pearl, flame and cloud fields; luminance modulation from the existing reference registration. Reconstructed pattern, not a facsimile. Gilding masks stored as linear data.

Exterior lanterns: People.cn 2019-02-04, China News 2014-09-30. Steel structure and red cloth; 48 ribs and 12 gores per lantern are a reconstruction based on descriptions of the historical model. The existing hanging points were retained.

Shicheng: interpretive weekday traffic, shared low-floor bus, linked walking parties. These are staged architectural figures, not pedestrian animation. Vehicle speeds use 24 fps.
```

</details>
