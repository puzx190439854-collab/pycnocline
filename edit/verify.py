"""Check project links, timeline, media integrity and full decode. Standard library only."""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / 'media/pycnocline.mp4'


def require(ok, label):
    if not ok:
        raise SystemExit(f'Failed: {label}')


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.chapters = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ('href', 'src', 'poster'):
                require((ROOT / value).is_file(), value)
            if key == 'data-sec':
                self.chapters.append(float(value))


def check(path):
    parser = Page()
    parser.feed((ROOT / 'index.html').read_text(encoding='utf-8'))
    starts = parser.chapters
    require(len(starts) == 6 and starts == sorted(set(starts))
            and starts[0] == 0 and starts[-1] < 60, 'chapter order')
    rows = json.loads((ROOT / 'edit/timeline.json').read_text(encoding='utf-8'))
    require(sum(item['frames'] for item in rows) == 1440, 'timeline')
    for item in rows:
        if 'file' in item:
            require((ROOT / 'edit' / item['file']).is_file(), item['file'])
    for name in ['mix.flac', 'voice.wav', 'sonar.wav']:
        require((ROOT / 'edit/sources' / name).is_file(), name)
    if path.resolve() == PREVIEW:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        require(digest == '039acff2f9086b1996fa495f8400054c96975384b01c6ea9424672e2dde7d0ef', 'preview SHA-256')
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)]))
    video, audio = info['streams']
    require((video['width'], video['height'], video['r_frame_rate'], video['nb_frames'])
            == (720, 1280, '24/1', '1440'), 'video format')
    require(audio['channels'] == 2 and audio['codec_name'] == 'aac', 'audio format')
    require(all(abs(float(st['duration']) - 60) < .025 for st in (video, audio)), 'duration')
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-threads', '4', '-i', str(path),
                    '-f', 'null', '-'], check=True)
    print('OK', path.name, '1440 frames, 60 s, stereo, six chapters')


if __name__ == '__main__':
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else PREVIEW)
