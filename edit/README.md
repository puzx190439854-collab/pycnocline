# 从镜头到预告片

工程附带剪辑所需的视频和声音片段。无需下载完整母片，也无需 3D 模型或 GPU。成片与重建输出分别保存在不同目录中。

## 在 Linux 上重建

测试环境使用 Python 3.12、FFmpeg 7.1.6 和 libx264。在项目根目录执行以下命令。依赖包含中文标题和仪表字体。

```sh
sudo apt-get install ffmpeg fonts-noto-cjk fonts-dejavu-core python3-venv
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r edit/requirements.txt
python edit/build.py
python edit/verify.py build/pycnocline.mp4
```

如使用其他操作系统，请确认 FFmpeg、ffprobe 在 PATH 中，并更新 `cards.py` 中的两处字体路径。生成的中间文件只在 `build/` 下临时存在。修改前可先运行 `python edit/verify.py` 检查网页播放版。不同编码环境的输出大小、压缩细节和哈希值可能不同。

用 `python edit/restore.py` 合并原版分卷，输出至 `build/pycnocline-master.mp4`。

## 时间线

[timeline.json](timeline.json) 按播放顺序列出 28 个镜头、3 张动态字幕卡和 2 次切黑，合计 1440 帧。每秒 24 帧。

| 字段 | 用途 |
| --- | --- |
| file | 相对 edit 目录的无声视频片段 |
| in_frame | 本片段中从零计的起始帧 |
| frames | 输出帧数，包含变速效果 |
| speed | 播放速度，1 为原速 |
| filters | 变速后应用的 FFmpeg 视频滤镜，依次执行 |
| original_time | 在五分钟版本中的位置，单位秒，仅供查找 |
| card | river、where、title 为字幕卡，black 为切黑 |

例如把开头镜头的 in_frame 从 30 改成 24，开场会从早 6 帧的画面开始，后续镜头的起点保持不变。片段仅保留部分剪辑余量，延长镜头时请检查帧数。修改各段时长时，需保持总长 1440 帧，并相应调整混音和网页章节时间。

## 声画对位

- [build.py](build.py) 从本地镜头读帧，拼接后编码，写入片源署名。
- [cards.py](cards.py) 绘制等深线、漂浮颗粒、下潜标记和文字。等深线为美术效果。
- [sound.py](sound.py) 以秒为单位放置声音事件。cut 的前三个参数分别为预告片起点、原片音轨起点与截取时长。
- sources/mix.flac 保留原片五分钟的时标，未用区间已静音。sonar.wav 与 voice.wav 为独立的声呐和警告音源。
- [chapters.js](../site/chapters.js) 读取 [index.html](../index.html) 里的 data-sec 数值，控制六个观看入口。
