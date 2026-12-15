# 制作脚本 · Blender Python

[作品图集](../README.md) · [逐轮制作记录](../ITERATIONS.md) · [R5 工程](https://github.com/LamTop-777/Tiananmen-Xunyou/releases/tag/r5)

这里保留了 82 份实际制作脚本。浏览场景只需打开发布附件 Xunyou.blend。如需验证，请用仓库根目录的 verify_scene.py。

| 想研究的部分 | 可从这些文件读起 |
| --- | --- |
| 初始空间和广场 | [axis](axis.py) · [plaza](plaza_v7.py) · [district](district_v8.py) |
| 翼角与椽瓦 | [yijiao](yijiao.py) · [yanduan](yanduan.py) · [guardians](guardians.py) |
| 和玺彩画与金线 | [hecai_design](hecai_design.py) · [hecai](hecai.py) |
| 石材与栏板 | [wangzhu](wangzhu.py) · [yulu](yulu.py) |
| 木作与织物 | [jinxiu](jinxiu.py) · [suiluo](suiluo.py) · [dengxia](dengxia.py) |
| 门洞、绿地、华灯 | [gate](xunyou_gate.py) · [green](xunyou_green.py) · [lamps](xunyou_lamps.py) |
| 车流与步态 | [motion](xunyou_motion.py) · [life](xunyou_life.py) · [rolling](xunyou_rolling.py) |
| 摄影及配乐 | [camera](xunyou_camera.py) · [vista](xunyou_vista.py) · [music](xunyou_music.py) |

**历史版本依赖**：xunyou.py 读取 Shicheng 底稿，xunyou_master.py 以 R3 和独立音轨装配 R5。中间工程、原始下载包和制作机环境未入库。这些脚本面向特定的对象名、集合和资源路径，部分会修改场景、保存或渲染，不能在 R5 上按文件名顺序重放。独立图像处理脚本还可能使用 Pillow、OpenCV 和 NumPy。
