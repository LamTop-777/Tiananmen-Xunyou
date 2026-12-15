<div align="center">

**English**　·　[简体中文](README.zh-CN.md)

# Xunyou · Tiananmen Square

**巡游　｜　Beijing, China**  
An architectural study in Blender Cycles · R5

[**Download the Blender scene**](https://github.com/LamTop-777/Tiananmen-Xunyou/releases/tag/r5)　/　[Gallery](gallery/)　/　[Making of](ITERATIONS.md)　/　[Scripts](scripts/)　/　[Credits](SOURCES.md)

</div>

![Afternoon traffic passing Tiananmen Gate on Chang’an Avenue](gallery/avenue.jpg)

*Chang’an Avenue · R5 · 45 mm. The nearest cars blur past. Across the avenue, the red lanterns are still distinct in the shade of the eaves.*

From across the square, Tiananmen reads as two long strokes of gold above a red wall. Walk closer and the lower stroke breaks into hundreds of round tile ends. Look underneath and the roof seems to rest on a row of small, painted hands.

**Xunyou** (巡游, “a journey through”) follows Beijing’s Central Axis from the street to the Jinshui Bridges, through the vaulted gateway and up to the terrace. Ten cameras share one 3D scene. The close-ups below come from several stages of the model; the [gallery index](gallery/README.md) identifies each one.

## 01 · Looking along the axis

![Daniel Case’s frontal photograph of Tiananmen Gate from the north end of the square](gallery/ref-axis.jpg)

*Photograph · April 2014 · [Daniel Case / CC BY-SA 3.0](SOURCES.md)*

![Front elevation of the model with five archways and two tiers of eaves](gallery/axis.jpg)

*Blender · Shicheng · cropped elevation*

Start at the central arch. Follow it up through the upper storey to the roof ridge, then look out towards the two carved columns, the *huabiao* (华表). The columns frame the gate against the sky. Five openings divide the long wall into a rhythm you can read even across several lanes of traffic.

| Reference photograph | Blender study |
| :---: | :---: |
| ![A stone huabiao and the two projecting roofs seen at an angle](gallery/ref-angle.jpg) | ![An oblique view of the model from Chang’an Avenue](gallery/angle.jpg) |
| [Windmemories · 2019 · CC BY-SA 4.0](SOURCES.md) | Shicheng · projection of the two roofs |
| ![A close view of the central gateway and the red wall](gallery/ref-gate.jpg) | ![The gateway seen over the carved bridge railings](gallery/gate.jpg) |
| [Siyuwj · 2014 · CC BY-SA 4.0](SOURCES.md) | Yulu · looking up from the bridge |

The photographs vary in date, position and light. Compare the sweep of the eaves and the depth of the arches; the lanterns, flags and traffic vary between views. The third photograph also informed early texture work. [Image sources and adaptations](SOURCES.md)

## 02 · The weight of a roof, the lightness of a line

![Looking up at the rising corner of the double roof, with glazed tiles, painted brackets and a lantern](gallery/wing.jpg)

*Wangzhu · At the corner, the rows of glazed tiles turn upwards. Follow the lower edge back down to the timberwork.*

| ![A rider and ceramic guardians in single file above the circular tile ends](gallery/ridge.jpg) | ![Interlocking blue-green brackets with fine gold ornament](gallery/brackets.jpg) |
| :--- | :--- |
| **Ridge figures · 仙人走兽**　On each of eight ridges in the model, a rider leads nine individually shaped guardians. Against the sky, the gaps between them matter as much as their silhouettes. | **Bracket sets · 斗拱**　In a *dougong* assembly, timber blocks and projecting arms interlock in tiers to support the eaves. Here the blue-green faces catch the skylight while the recesses stay dark. |

![Painted beams and lanterns beneath the eaves of the gate tower](gallery/lintel.jpg)

*Dengxia · Painted beams seen from below. The next two strips show the colour design and the corresponding gilding mask.*

![Paired dragons, a pearl, flames and clouds on a blue-green beam design](gallery/painting.jpg)
![The white lines pick out the areas of gilding on that same beam](gallery/gilding.jpg)

**Gold in the shade · 和玺彩画**  
In Qing imperial *hexi* painting, artisans built up selected outlines with a paste and laid gold leaf over them. Even a fine line could catch light at an angle. In the first strip, look for the pearl between two dragons. In the second, the colour falls away and you can follow the path of the gold through the clouds and flames.

The model uses a redrawn design and a separate mask so the gilding catches light differently from the blue and green ground. [Pattern drawing](scripts/hecai_design.py) · [Beam material](scripts/hecai.py)

## 03 · Carving the Jinshui Bridges

![Light beneath the Jinshui Bridges and the reflection of the red wall](gallery/bridge.jpg)

*Yulu · Near the water, the dark arch, the openings in the stone railing and the reflected wall share one view.*

| ![Guardian lion and carved pedestal beside a bridge](gallery/lion.jpg) | ![Carved dragon head on a balustrade post](gallery/dragon.jpg) |
| :--- | :--- |
| **Stone lion · Wangzhu**　The mane, paws and pedestal are built in layers. A continuous stone grain runs from the high points into the cuts. | **Dragon head · Yulu**　The eyes, nostrils and mouth are cut into the stone. Narrow shadows under the brow and along the jaw give the head its expression. |

| Earlier panel · Wangzhu | Revised panel · Yulu |
| :---: | :---: |
| ![Earlier panel with separate flower heads and curls](gallery/frieze-before.jpg) | ![Revised panel with flowers and trailing leaves carved as continuous relief](gallery/frieze.jpg) |

Follow one stem from blossom to blossom. In the earlier panel, the flowers sit apart. In the revision, the leaves emerge from the slab and taper back into it. A shallow cut is enough to cast a thread of shadow across the stone. [Balustrade posts](scripts/wangzhu.py) · [Relief and dragon head](scripts/yulu.py)

## 04 · Red silk, lacquer and brocade

![A row of lanterns and lattice doors in the south gallery](gallery/gallery.jpg)

*Dengxia · Sunlight comes between the columns of the south gallery, crossing lacquered timber, lattice doors and joints in the paving.*

| ![Fabric panels, ribs and the turned metal base of a lantern](gallery/lantern.jpg) | ![Individual red fibres separating at the end of a tassel](gallery/fringe.jpg) |
| :--- | :--- |
| **Lantern body · 灯衣**　The model stretches twelve fabric panels over 48 ribs. Daylight brings out the red cloth and picks out the rolled metal rim below. | **Tassels · 流苏**　Six fine strands twist around each core. They stay together at the knot, then loosen into individual fibres near the tips. |

![Reception room with hanging lamps, a landscape screen, paired chairs and a patterned carpet](gallery/reception.jpg)

*Jinxiu · The reception room takes its proportions from public photographs. The landscape, carpet and arrangement of the furniture were developed for this scene.*

| ![Woven floral roundels, upholstery piping and wood grain in a curved armrest](gallery/brocade.jpg) | ![Lidded tea bowls, side tables and paired seats against a landscape screen](gallery/table.jpg) |
| :--- | :--- |
| **Brocade · Suiluo**　The floral medallions repeat across the cushion. At its edge, the piping and two lines of stitching dip together. Grain follows the curve of the wooden arm. | **A place for tea · Jinxiu**　The narrow highlight around a porcelain lid sits between two dark wooden arms. The paired chairs leave a small opening through to the landscape behind them. |

The paired seats echo the larger symmetry outside. Indoors, the distance between them is measured by a tea table. [Wood and stitching](scripts/jinxiu.py) · [Twisted cords](scripts/suiluo.py) · [Lantern construction](scripts/dengxia.py)

## 05 · Looking south across the square

![Southward view from the terrace across traffic, the flagpole and Tiananmen Square](gallery/terrace.jpg)

*Shicheng · From the terrace, traffic crosses the composition from side to side. Beyond it, the eye travels south between the long façades.*

| ![Great Hall of the People behind a flower bed](gallery/hall.jpg) | ![Steps and colonnade of the National Museum of China](gallery/museum.jpg) |
| :--- | :--- |
| Great Hall of the People · west side of the square | National Museum of China · west entrance |
| ![Chairman Mao Memorial Hall and visitors on the plaza](gallery/memorial.jpg) | ![Bands of flowers and grass near the monument](gallery/garden.jpg) |
| Chairman Mao Memorial Hall · steps and double roof | Monument grounds · planting and lawn |

The three exterior studies are from Shicheng, the garden from Wangzhu. Later revisions deepened the museum entrance, extended the Great Hall’s colonnades and rebuilt the galleries on all four sides of the Memorial Hall. The R5 views below show the square from the revised cameras.

<details>
<summary><b>Four details at street level: paving, petals, carved stone and cloth</b></summary>

| ![Granite joints and lane markings on Chang’an Avenue](gallery/paving.jpg) | ![Orange flowers and leaves viewed from above](gallery/petals.jpg) |
| :--- | :--- |
| Wangzhu · granite paving | ChangAn-Light · flower heads and foliage |
| ![Stone garlands and folded ribbons on the monument](gallery/chrysanthemum.jpg) | ![Red flags and their hems in front of the eaves](gallery/silk.jpg) |
| Beijing-Afternoon · carved garlands and ribbons | Wangzhu · fabric and stitched hems moving together |

</details>

## 06 · Explore the scene in Blender

![Six R5 views of the bridge, the gateway, the Memorial Hall and the central axis](gallery/r5.jpg)

*R5 · Six camera views, read from left to right.*

1. Download **[Xunyou.blend](https://github.com/LamTop-777/Tiananmen-Xunyou/releases/download/r5/Xunyou.blend)** (861 MiB) under **Assets** on the [R5 release page](https://github.com/LamTop-777/Tiananmen-Xunyou/releases/tag/r5). The source archives contain the repository files only.
2. Open it in **Blender 5.2.2 LTS**. Start in Solid view and press `Numpad 0` or choose **View → Cameras → Active Camera**. Jump to any starting frame below to visit that viewpoint.
3. The scene contains 53,400 objects, 91 packed images and 137 cameras. Ten cameras are bound to timeline markers. The score, *Axis*, is packed on channel 1. Open `Material sources` and `Music | Axis` in Blender’s Text Editor for credits.

| Frames | View | Lens | Frames | View | Lens |
| ---: | --- | ---: | ---: | --- | ---: |
| 1–144 | Chang’an Avenue | 45 mm | 721–840 | Flower beds | 48 mm |
| 145–240 | Cotton-bud lamps | 62 mm | 841–984 | Museum colonnade | 34 mm |
| 241–408 | Jinshui Bridge | 23 mm | 985–1128 | Memorial Hall | 27 mm |
| 409–576 | Inside the gateway | 22 mm | 1129–1296 | Above the terrace | 29 mm |
| 577–720 | Great Hall of the People | 34 mm | 1297–1440 | Central axis | 42 mm |

<details>
<summary><b>File integrity and read-only checks</b></summary>

Compare the download with [SHA256SUMS](SHA256SUMS). In PowerShell, run `Get-FileHash .\Xunyou.blend -Algorithm SHA256`. Place [verify_scene.py](verify_scene.py) next to the scene. With Blender on your path:

```sh
blender --background --factory-startup --disable-autoexec Xunyou.blend --python-exit-code 1 --python verify_scene.py
```

This reads the scene settings, image packing, audio hash and camera ranges without saving changes. The [production scripts](scripts/) depend on earlier scene files and external assets. They document the individual modelling steps.

</details>

## How the scene grew

| Revision | Focus |
| --- | --- |
| Axis → V12 | Blocked out the gate and bridges, then developed the stonework, timber frame, square and surrounding streets. |
| Springtime → Jinshui | Refined the daylight, planting, reception room, flag cloth, paving and water. |
| Guancheng → Dengxia | Reworked the eaves, bridge posts, painted ornament, carved stone, lacquer and lanterns for close views. |
| Shicheng → R3 | Added street life and ten viewpoints, corrected the fit of the gate leaves and rebuilt façades, lamps and planting. |
| R4 → R5 | Refined foot contact, wheel rotation and four camera paths. Packed the orchestral score *Axis*. |

[**Making of: revisions, comparisons and measurements (中文) →**](ITERATIONS.md)

The gate interior is an interpretation based on photographs. The three large buildings on the square are exterior studies. The distant neighbourhoods, people and vehicles establish scale. [Photography, assets and permissions](SOURCES.md)

**Further reading** · The Palace Museum on [dougong bracket sets](https://www.dpm.org.cn/architectural_art/246282.html) and [hexi painting](https://www.dpm.org.cn/lemmas/241414.html) · UNESCO on [Chinese timber-frame craftsmanship](https://ich.unesco.org/en/RL/chinese-traditional-architectural-craftsmanship-for-timber-framed-structures-00223)
