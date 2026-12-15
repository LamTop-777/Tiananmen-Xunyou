<div align="center">

[English](README.md)　·　**简体中文**

# 巡游 · 天安门广场

**XUNYOU　/　TIANANMEN SQUARE, BEIJING**  
Blender 建筑场景与材质研究　·　Cycles　·　R5

[**下载可编辑工程**](https://github.com/LamTop-777/Tiananmen-Xunyou/releases/tag/r5)　/　[制作手记](ITERATIONS.md)　/　[图版索引](gallery/)　/　[脚本导读](scripts/)　/　[素材出处](SOURCES.md)

</div>

![长安街近车道的汽车驶过棉桃灯与天安门城楼，R5 第 12 帧](gallery/avenue.jpg)

*长安街，下午。R5 · 第 12 帧 · 45 mm。前景的车轮已经模糊，隔着车道还能看清檐下的灯笼。*

隔着广场看天安门，红墙之上是两道长长的金线。走到近处，下面这道线分成了数百枚圆圆的瓦当。再往檐下一看，一攒攒彩绘斗拱像一双双手，把沉甸甸的屋顶托了起来。

**《巡游》**沿北京中轴线展开。从长安街的路缘出发，越过金水桥，穿过城门，再登上城楼向南望。十段机位共用一个三维场景。下方特写选自不同建模阶段，可在[图版索引](gallery/README.md)查阅各图的版本。

## 01　站在中轴线上

![广场北端正面实拍，Daniel Case，2014](gallery/ref-axis.jpg)

*实拍 · 2014 年 4 月 · [Daniel Case / CC BY-SA 3.0](SOURCES.md)*

![Shicheng 阶段的正面全景，五个券洞与双层檐口](gallery/axis.jpg)

*模型 · Shicheng · 正立面裁幅*

从正中的券洞向上看，视线穿过城楼，停在屋脊。再向两边看，华表在天空里给城楼勾出一道边界。五座券洞把绵长的红墙分出疏密，隔着几条车道，依然能读出这份节奏。

| 实拍参考 | Blender 渲染 |
| :---: | :---: |
| ![实拍：华表和城楼的斜向关系](gallery/ref-angle.jpg) | ![Shicheng：从长安街斜望城楼](gallery/angle.jpg) |
| [Windmemories · 2019 · CC BY-SA 4.0](SOURCES.md) | Shicheng · 斜看上下檐的出挑 |
| ![实拍：正中券洞、墙面与城楼](gallery/ref-gate.jpg) | ![Yulu：金水桥望向城台及券洞](gallery/gate.jpg) |
| [Siyuwj · 2014 · CC BY-SA 4.0](SOURCES.md) | Yulu · 桥头仰看城台与门洞 |

照片的机位、时节和光线各不相同。可以对照着看檐线的起伏和券洞的进深，留意灯笼、旗帜和车流的变化。第三张也是早期纹理的参考底图，具体裁切、改编及授权见[图像出处](SOURCES.md)。

## 02　从脊兽到檐下彩画

![仰看重檐翼角：瓦垄、层叠斗拱、梁枋与灯笼](gallery/wing.jpg)

*Wangzhu · 翼角仰视。顺着下檐的瓦当看向左上角，能看到转角处连续的瓦垄和下方承托它的木构。*

| ![屋脊上的仙人和走兽，前景为圆瓦当](gallery/ridge.jpg) | ![檐下斗拱的青绿底色与金线纹饰](gallery/brackets.jpg) |
| :--- | :--- |
| **仙人走兽 · Courts**　模型中，八列脊饰各由一位骑者引着九只形态各异的走兽。仰头看时，走兽之间露出的一小截天空，也成了屋脊轮廓的一部分。 | **斗拱 · Wangzhu**　方形的斗和伸出的拱臂交错叠起，一层层把屋檐托向外侧。青绿的迎光面映着天光，构件咬合的深处则留在阴影里。 |

![沿城楼梁枋望向檐下的红灯笼与彩画](gallery/lintel.jpg)

*Dengxia · 檐下。下面两条是工程用于梁枋的彩画和相应金饰遮罩，可以对着读。*

![青绿底和玺风格彩画，游龙、火焰与宝珠](gallery/painting.jpg)
![对应的线性金饰遮罩，白色部分表示选中的纹样](gallery/gilding.jpg)

**和玺彩画 · 暗处见金**  
清代宫殿的和玺彩画有一道工艺叫“沥粉贴金”。工匠先用粉浆把线条勾出起伏，再贴上金箔。光从一旁掠过，细细一道金线就能从青绿底色里亮起来。试着在上图找到两条龙之间的宝珠，再看下图，顺着金线，能一路追到云卷和火焰的末梢。

模型将重绘的彩画纹样和金饰遮罩分开，让金线与底色各自接住光。[纹样绘制](scripts/hecai_design.py) · [梁枋材质](scripts/hecai.py)

## 03　金水桥的石头

![从水面附近看金水桥券与红墙倒影](gallery/bridge.jpg)

*Yulu · 桥下。贴近水面时，桥洞的投影、栏杆的透空和水底的暗部落在同一幅画面里。*

| ![金水桥边的石狮、须弥座及栏杆](gallery/lion.jpg) | ![望柱上雕出的龙首近景](gallery/dragon.jpg) |
| :--- | :--- |
| **石狮 · Wangzhu**　狮鬃、前爪、台座分层塑形，石纹从亮面延伸进凹槽。 | **龙首 · Yulu**　把独立的眼、鼻与口线收进石体，观察眉骨下方和嘴角投下的窄影。 |

| 修改前 · Wangzhu | 修改后 · Yulu |
| :---: | :---: |
| ![早期石栏板：分开的花头与涡卷](gallery/frieze-before.jpg) | ![后期石栏板：连成一片的枝叶花卉浮雕](gallery/frieze.jpg) |

顺着一根茎，从一朵花看到下一朵。早期栏板上的花头各自独立，改过的枝叶从石面里生出来，到了末端又渐渐隐回去。只要浅浅一刀，花瓣下面就能留下一线阴影。[望柱建模](scripts/wangzhu.py) · [栏板与龙首](scripts/yulu.py)

## 04　灯笼、木作和织锦

![城楼南廊，格扇与灯笼在斜射日光中逐渐远去](gallery/gallery.jpg)

*Dengxia · 南廊。光从柱间进来，掠过红漆、格扇和地面的石缝。*

| ![灯笼下缘的布面分片、金色肋条与金属灯座](gallery/lantern.jpg) | ![灯笼下分束垂落的丝穗](gallery/fringe.jpg) |
| :--- | :--- |
| **灯衣**　以 48 道骨架、12 片布幅拟合灯体。红布靠环境光显色，底座单独做出卷边和收口。 | **流苏**　每束绳以一根芯线和六根绕线构成，根部仍跟随原来的绑扎点，细丝到末端才散开。 |

![会客厅全景：宫灯、屏风、成列座椅和地毯](gallery/reception.jpg)

*Jinxiu · 会客厅。室内依据公开照片推演，陈设、挂画与地毯经过重新设计，房间位置和尺寸为估计值。*

| ![圈椅的织锦、滚边与沿扶手弯曲的木纹](gallery/brocade.jpg) | ![成对的木椅、茶几、杯盖与屏风山水](gallery/table.jpg) |
| :--- | :--- |
| **Suiluo · 扶手与软包**　木材的导管和细亮纹按每一块料的纹理方向铺开。坐垫受压处的滚边与两股缝线一起下沉。 | **Jinxiu · 陈设**　用杯盖、盏足和小几的窄高光衬出深色木作；把视线从织锦团花带回后方山水。 |

成对的座椅，把广场上那份对称带进了室内。到了这里，衡量两边距离的，是一张刚好放得下茶盏的小几。

[木纹与缝线](scripts/jinxiu.py) · [簇绳与穗尾](scripts/suiluo.py) · [灯衣与灯座](scripts/dengxia.py)

## 05　从城楼回望广场

![城楼南望，车流、旗杆、广场与远处天际线](gallery/terrace.jpg)

*Shicheng · 城楼南望。近处的车道横贯画面，再往远处，两边的建筑围出南北轴线。*

| ![人民大会堂与花坛](gallery/hall.jpg) | ![中国国家博物馆柱廊与台阶](gallery/museum.jpg) |
| :--- | :--- |
| 人民大会堂 · 西侧长立面 | 中国国家博物馆 · 西入口柱廊 |
| ![毛主席纪念堂入口和广场行人](gallery/memorial.jpg) | ![纪念碑前低矮的花带与草坪](gallery/garden.jpg) |
| 毛主席纪念堂 · 入口踏步与重檐 | 纪念碑周边 · 花带与草坪 |

上面的三座建筑取自 Shicheng，草坪取自 Wangzhu。后续巡游版进一步加深国博入口、补齐大会堂两翼柱列、重做纪念堂四面回廊，并更新华灯和绿地。下方 R5 机位图展示了调整后的纪念堂和广场。

<details>
<summary><b>再靠近一些：铺地、花瓣、纪念碑石饰与旗面</b></summary>

| ![长安街路面上的拼缝与车道标线](gallery/paving.jpg) | ![花坛里的橙色花冠、花心和叶片](gallery/petals.jpg) |
| :--- | :--- |
| Wangzhu · 花岗岩铺地与接缝 | ChangAn-Light · 花冠与叶片 |
| ![纪念碑石刻花环和绶带](gallery/chrysanthemum.jpg) | ![檐角前起伏的红旗与缝边](gallery/silk.jpg) |
| Beijing-Afternoon · 石刻花环和绶带 | Wangzhu · 旗面与缝边同步起伏 |

</details>

## 06　打开工程，走一遍十个镜头

![R5 机位图：金水桥推进、纪念堂、广场升起与回到中轴](gallery/r5.jpg)

*R5 · 六个机位视角，按行阅读。点击图像可查看大图。*

1. 在 [R5 发布页](https://github.com/LamTop-777/Tiananmen-Xunyou/releases/tag/r5) 的 **Assets** 下载 **[Xunyou.blend](https://github.com/LamTop-777/Tiananmen-Xunyou/releases/download/r5/Xunyou.blend)**（861 MiB）。自动生成的 Source code 压缩包仅包含仓库文件。
2. 用 **Blender 5.2.2 LTS** 打开工程，按小键盘 `0` 进入相机视图。没有小键盘时选择 **视图 → 相机 → 活动相机**。先用实体模式浏览，跳到下表起始帧即可切换镜头。
3. 在文本编辑器查看 `Material sources` 与 `Music | Axis`，配乐《Axis》已打包在第 1 通道。工程包含约 5.34 万个对象、137 台相机和 91 张打包图像，其中 10 台相机用于本次运镜。

| 帧段 | 视角 | 焦距 | 帧段 | 视角 | 焦距 |
| ---: | --- | ---: | ---: | --- | ---: |
| 1–144 | 长安街横移 | 45 mm | 721–840 | 掠过花坛 | 48 mm |
| 145–240 | 仰望棉桃灯 | 62 mm | 841–984 | 国博柱廊 | 34 mm |
| 241–408 | 金水桥推进 | 23 mm | 985–1128 | 纪念堂斜向推进 | 27 mm |
| 409–576 | 穿过城门 | 22 mm | 1129–1296 | 城楼南望升高 | 29 mm |
| 577–720 | 人民大会堂 | 34 mm | 1297–1440 | 回到中轴 | 42 mm |

<details>
<summary><b>下载校验与只读检查</b></summary>

用 [SHA256SUMS](SHA256SUMS) 核对文件。在 Windows PowerShell 中可执行 `Get-FileHash .\Xunyou.blend -Algorithm SHA256`。将工程与 [verify_scene.py](verify_scene.py) 放在同一目录，并确保命令行能找到 Blender：

```sh
blender --background --factory-startup --disable-autoexec Xunyou.blend --python-exit-code 1 --python verify_scene.py
```

脚本检查输出设置、图像打包、配乐哈希及相机区间，仅作只读检查。`scripts/` 中的制作脚本使用特定历史底稿和外部素材，不是从零重建工程的安装程序。

</details>

## 制作沿革

| 版本 | 主要变化 |
| --- | --- |
| Axis → V12 | 建立建筑体量与桥体，把石作、木构、广场与周边街区逐步拆开细化。 |
| Springtime → Jinshui | 调整日光与天空，重做花坛、接待空间、路面、旗面和水岸。 |
| Guancheng → Dengxia | 追到翼角、望柱和灯笼近景，重绘彩画，逐次调整石雕、漆木与织物。 |
| Shicheng → R3 | 加入街景与十镜调度，修复门扇穿模，改造三座公共建筑立面、华灯和绿地。 |
| R4 → R5 | 调整行人步态、车辆滚动与四段运镜，打包管弦乐《Axis》。 |

**[继续阅读逐轮改造、对照图和复核数据 →](ITERATIONS.md)**

本项目是建筑可视化研究。城楼内景为视觉推演，广场三座公共建筑以外观为主，远景街区用于交代城市尺度。人物与车流按建筑观看距离设计。实拍摄影、纹理、模型和声音的署名与许可见 [SOURCES.md](SOURCES.md)。

**延伸阅读** · 故宫博物院[《斗栱千千万》](https://www.dpm.org.cn/architectural_art/246282.html)、[《和玺彩画》](https://www.dpm.org.cn/lemmas/241414.html) · 联合国教科文组织[《中国传统木结构建筑营造技艺》](https://ich.unesco.org/en/RL/chinese-traditional-architectural-craftsmanship-for-timber-framed-structures-00223)
