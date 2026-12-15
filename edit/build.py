"""Run with Python 3.10+ from any directory. Never overwrites the master."""
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

from cards import makecard

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / 'build'
FPS = 24
FRAME = 720 * 1280 * 3 // 2
FF = ['ffmpeg', '-nostdin', '-v', 'error', '-y']


def video_args(row):
    speed = row['speed']
    filters = []
    if speed != 1:
        filters = ['settb=1/24000', f'setpts=(PTS-STARTPTS)/{speed:.5f}',
                   'fps=24:round=near']
    filters.extend(row['filters'])
    return FF + [
        '-threads', '2', '-ss', str(row['in_frame'] / FPS), '-i', str(ROOT / row['file']),
        '-an', '-filter_threads', '1', '-vf', ','.join(filters) or 'null',
        '-frames:v', str(row['frames']), '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-'
    ]


def assemble(rows):
    command = FF + [
        '-f', 'rawvideo', '-s', '720x1280', '-pix_fmt', 'yuv420p', '-framerate', str(FPS),
        '-i', '-', '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-threads', '6',
        '-g', '48', '-crf', '16', '-preset', 'fast', '-maxrate', '6200k',
        '-bufsize', '12400k', '-colorspace', 'smpte170m', 'cut.mp4'
    ]
    with sp.Popen(command, stdin=sp.PIPE) as enc:
        for i, row in enumerate(rows):
            n = row['frames']
            if 'card' in row:
                name = row['card']
                makecard(name, n)
                path = Path(f'black{n}.raw' if name == 'black' else f'{name}.raw')
                with path.open('rb') as f:
                    shutil.copyfileobj(f, enc.stdin, FRAME)
                    size = f.tell()
                path.unlink()
            else:
                with sp.Popen(video_args(row), stdout=sp.PIPE) as dec:
                    size = 0
                    while chunk := dec.stdout.read(FRAME):
                        size += len(chunk)
                        enc.stdin.write(chunk)
                    if dec.wait():
                        raise RuntimeError(f'Decode failed at clip {i}')
            if size != n * FRAME:
                raise ValueError(f'Clip {i} produced {size//FRAME} frames, expected {n}')
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError('Encoder failed')


def main():
    rows = json.loads((ROOT / 'timeline.json').read_text(encoding='utf-8'))
    if sum(row['frames'] for row in rows) != 60 * FPS:
        raise ValueError('This sound mix requires a 1440-frame timeline')
    OUT.mkdir(exist_ok=True)
    initial = Path.cwd()
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        os.chdir(tmp)
        try:
            sp.run([sys.executable, str(ROOT / 'sound.py')], check=True)
            assemble(rows)
            credits = (ROOT / 'credits.txt').read_text(encoding='utf-8').strip()
            sp.run(FF + ['-i', 'cut.mp4', '-i', 'dub.wav', '-map', '0:v', '-map', '1:a',
                   '-metadata', 'title=密度跃层  /  PYCNOCLINE · 游戏概念预告片',
                   '-metadata', 'comment=' + credits, '-c:v', 'copy', '-c:a', 'aac',
                   '-b:a', '192k', '-movflags', '+faststart', 'final.mp4'], check=True)
            os.replace('final.mp4', OUT / 'pycnocline.mp4')
        finally:
            os.chdir(initial)
    print(OUT / 'pycnocline.mp4')


if __name__ == '__main__':
    main()
