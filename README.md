# sola · BGA Studio

用 Python、ModernGL 和 GLSL 重制《東方音弾遊戯6》中的 **sola**。这是一个非官方的逐镜动画工程，包含 23 段镜头、可编辑轨迹、着色器和独立音轨。可以调整转盘、粒子和调色，逐帧预览或直接渲染 3840 × 2160、60 fps 视频。

**全片共 8,762 帧，画面时长 146.033 秒。含强闪光和频繁闪切。**

## 快速开始

已在 Windows、Python 3.12、Tk、OpenGL 4.3 和 FFmpeg 环境下测试。将 ffmpeg 加入 PATH。编辑器默认用 NVIDIA NVENC 编码，其他显卡可在命令行使用 libx264。

~~~powershell
git clone https://github.com/SAGUMEDREAM/sola-bga.git
cd sola-bga
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe editor.py
~~~

建议安装 Noto Serif SC 可变字体、Times New Roman 粗体和 Georgia 粗体。程序会在 Windows 字体目录寻找 NotoSerifSC-VF.ttf、timesbd.ttf 和 georgiab.ttf。缺失时尝试宋体、微软雅黑等本地字体，字形可能有差别。可在 [typefaces.py](typefaces.py) 调整文件名。

### 从命令行渲染

在仓库根目录执行。起点帧包含在内，终点帧不包含在内。渲染器会覆盖同名输出文件。

~~~powershell
# 先导出 1 秒检查画面和声音
.\.venv\Scripts\python.exe render.py --height 720 --codec libx264 --start 5400 --end 5460 --out test.mp4

# 4K 60 fps 全片，HEVC Main10，使用 NVENC
.\.venv\Scripts\python.exe render.py --height 2160 --cq 15 --out master.mp4

# 1080p 60 fps 全片，软件编码 H.264，绘制仍需 OpenGL
.\.venv\Scripts\python.exe render.py --height 1080 --codec libx264 --cq 15 --out fullhd.mp4

# 直接渲染三张连续的 4K PNG
.\.venv\Scripts\python.exe render.py --frames 5280 5281 5282 --out stills
~~~

根目录的 **sola.m4a** 为基底音频，包含一条 44.1 kHz 立体声 AAC 音轨。视频导出默认直接封装这条音轨。传入 `--silent` 或移走音频文件可导出静音视频。仓库不包含参考视频、成片、对照视频或字体。

## 打开与导出

安装依赖后双击 **Open Studio.cmd**。初始定位到第 5400 帧。空格播放或暂停，左右键单帧步进，点时间轴或用“跳转”输入帧号。右侧下拉框可以选择镜头。预览静音，实时播放若算力不足会跳帧，逐帧查看和离线导出会计算指定帧。

- 盘亮度、盘角度与盘半径控制投影盘面。角度以度为单位，沿每个盘面的局部轴旋转。
- 粒亮度、粒大小和粒分布作用于实例化的粒子层。分布倍率以画面中心为基准。着色器内的远景星屑独立控制。
- 辉光和 RGB 作用于当前段。参数在分段边界切换，若需要跨段平滑过渡，请让相邻段取值相同或修改运动曲线。
- “保存参数”写入 look.json。“重置本段”恢复该段默认值，保存后生效。导出操作会先保存参数。单帧输出为 4K PNG。整段和全片输出为 HEVC MP4，含原片 AAC。
- 现场预览与最终输出共用绘制代码。预览窗口较小，发光、线条抗锯齿和颗粒应以单帧导出或 4K 成片为准。

## 画面来源和时间基准

画面由 Python、ModernGL 和 GLSL 独立渲染。render.py 创建指定尺寸的浮点帧缓冲，依次绘制程序背景、盘面、粒子、辉光和调色。字形来自 Windows 本地字体轮廓，盘面格线和纹样按数学规则生成。4K 版直接在 3840 × 2160 画布上绘制，1080p 版独立在 1920 × 1080 画布上绘制。FFmpeg 接收同尺寸 RGBA 数据，做 BT.709 色彩转换、编码和封装。HEVC Main10 表示编码格式，合成后送编码器的 RGB 为每通道 8 位并加了抖动。

本工程不需要读取原 MP4。原片是 1280 × 720、30 fps，提供了镜头时间、盘面姿态、位置和颜色的测量依据。工程通过数值曲线控制场景，单独读取从参考视频分离的基底音频。没有嵌入原视频画面、超分模型或逐帧轮廓贴图。完整导出时音轨以 stream copy 封装，不重新作曲或编码。分段导出受 AAC 压缩包边界影响可能有毫秒级差异。

界面、命令行、look.json 使用从 0 开始的 60 fps 输出帧号。程序内部的 F 是按原片 30 Hz 定义的时间刻度。输出帧 n 对应 F = n / 2。每个整数时刻可与原片直接对照。半整数时刻由同一套几何、轨迹和着色器计算。个别切点有意保持到下一整数时刻。原片没有这些中间时刻的实拍依据。

重建仍有近似。蓝盘的透视、白带急弯、镜头穿过五边形门、随机微粒、火星的遮挡与消散、字形和曝光闪切都可能与原片不同。红色三盘按约束为正交的立体模型拟合，强光遮盖处由邻近姿态连接。光球包含实测中心和半径，火星按局部发射器的分布重新生成，个别火星的位置会与原片不同。

## 修改动画

白带和五边形门的 CSV 保留原始测量值。加载时，motion.py 对白带的八个参数一起做局部二次拟合，降低异常帧的权重，并平滑门的位置、焦距和转角。编辑时请保持角度连续，跨过一圈后继续累加弧度。预览和导出共用处理后的轨迹，跳转到任意帧都会得到相同的结果。

修改代码或轨迹后关闭并重新打开编辑器。时间刻度与数组索引见下表。坐标以右为正 X、下为正 Y，除特别标记外，原点在画面中心，距离以一屏高度为 1。

| 文件 | 内容 |
| --- | --- |
| settings.py、look.json | 镜头边界、名称和每段参数 |
| motion.py | 60 fps 时基、转盘速度、穿越时刻、透视投影、字向、硬切列表 |
| intro.glsl | 青海波、竹林、月亮、标题、白带与五边形门 |
| acts.glsl、scene.glsl | 其余镜头的构图、时间调度、极光、光束、火星背景和片尾 |
| post.glsl、common.glsl | 辉光、彩虹扫环、拖影、调色、公用绘制函数 |
| typefaces.py | 文字图集与 4096 方形双通道盘面材质 |
| particles.py | 光球轨迹、发射器、星尘、片尾粒子、固定随机种子 |
| tracks/armillary.csv | 从 F = 2624 起。半径、中心、投影参数和三组空间基向量，插值后重新正交化 |
| tracks/rail.csv、gates.csv | 从 F = 699 起。白带滚转、曲率、宽度和门中心、焦距、转角 |
| tracks/beams.csv | 从 F = 1957 起。色带高度、光柱、分割线、星芒位置 |
| tracks/cues.csv | 每个整刻的平均 RGB 曝光参考与焦点或双光斑参数。RGB 单位为 0 至 255 |
| tracks/lights.npz、comets.npz | 数值轨迹。分别含 17973 个光球观测点、28502 个火星发射器观测点 |

在工程目录运行下列命令可把粒子轨迹导出成 CSV，编辑后校验并写回。导出文件需使用新文件名，写回前自动备份原轨迹。把 lights 换成 comets 可编辑火星发射器。

~~~powershell
.\.venv\Scripts\python.exe track_io.py export lights balls.csv
.\.venv\Scripts\python.exe track_io.py check lights balls.csv
.\.venv\Scripts\python.exe track_io.py import lights balls.csv
~~~

tick 是整数时间刻度，id 是对象编号，vx 和 vy 是每刻的位移。lights 的 x、y、radius 采用 640 × 360 的测量坐标，中心为 (319.5, 179.5)，weight 为检测置信和亮度控制值。comets 的坐标与长短轴以屏幕高度为单位，angle 为弧度。后段光球复用前段的轨迹并偏移 1550 刻，F = 4044 起改用独立尾段。

## 署名与许可

参考作品为《【東方音弾遊戯6】sola【竹取飛翔～Lunatic Princess】》。原片署名为 Remix **nmk**，Movie **Optie**。

本仓库的程序代码和着色器按 [MIT License](LICENSE) 发布。该许可不涵盖原作、音乐、录音和第三方字体。基底音频 `sola.m4a` 单独随工程提供，相关权利归各自权利人所有。
