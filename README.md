# 密度跃层 · PYCNOCLINE

**海底有一条河。它流向哪里？**

[![密度跃层](site/title.jpg)](https://raw.githubusercontent.com/puzx190439854-collab/pycnocline/main/media/pycnocline.mp4)　[![深渊行走](site/abyss.jpg)](https://raw.githubusercontent.com/puzx190439854-collab/pycnocline/main/media/pycnocline.mp4)

[打开 60 秒预告片](https://raw.githubusercontent.com/puzx190439854-collab/pycnocline/main/media/pycnocline.mp4) · [镜头时间线](edit/timeline.json) · [剪辑与重建](edit/README.md) · [制作署名](CREDITS.md)

你在 07 号观测站值班。岩芯还在扫描，舷窗外的两盏黄灯突然动了。

沿着海床上的电缆走到潜艇基地，穿过海藻林，跟随绿色的河水进入海沟。驾驶舱里只剩下声呐的回响。你还有一枚照明弹。

这是一部第一人称深海探索游戏的概念预告片。这里收录了成片、离线播放器和后期剪辑工程。游戏场景为预渲染画面，项目不含可操作的游戏或完整 3D 场景。

## 观看

下载并解压整个项目，打开 [index.html](index.html)。视频与章节导航可以离线使用。如果手机的文件预览器不支持本地网页，直接播放 [media/pycnocline.mp4](media/pycnocline.mp4)。

**60 秒 · 720 × 1280 · 24 fps · 立体声**　含突然撞击声和闪光。

| 00:06 下潜 | 00:15 撞窗 | 00:34 循河 | 00:47 照明弹 |
| :---: | :---: | :---: | :---: |
| ![升降梯](site/descent.jpg) | ![玻璃](site/station.jpg) | ![海底河](site/river.jpg) | ![红光](site/flare.jpg) |

## 还原原画质 MP4

网页默认播放约 12 MB 的轻量版，保留了完整时长、分辨率和原音轨。仓库中还保存了原版的四个无损分卷。下载整个项目后，在根目录运行以下命令即可合并并核对 SHA-256。只需 Python 3.10 或更新版本，无需转码。

```sh
python edit/restore.py
```

输出为 `build/pycnocline-master.mp4`，共 41,737,850 字节。分卷不能单独播放。

## 改剪

编辑 [timeline.json](edit/timeline.json) 调整镜头，修改 [cards.py](edit/cards.py) 更换字幕，修改 [sound.py](edit/sound.py) 调整声音。依赖与字体见[重建说明](edit/README.md)。

```sh
python edit/build.py
python edit/verify.py build/pycnocline.mp4
```

导出的文件写入 `build/`，保留原版。只想检查网页播放版时运行 `python edit/verify.py`。

---

**PYCNOCLINE** is a one-minute, first-person deep-sea exploration game concept trailer. Open `index.html` offline to watch or jump between six chapters. The project includes the rendered shots, edit timeline, title graphics generator and sound mix.
