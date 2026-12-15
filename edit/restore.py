"""Restore the original trailer offline. This script only uses the Python standard library."""
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
DIGEST = "7b8bb959d542107067c21b487ff4ad9e063beef5ca15ce1f749ccb786abb5464"


def restore():
    target = ROOT / 'build' / 'pycnocline-master.mp4'
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        if sha256(target.read_bytes()).hexdigest() == DIGEST:
            return target
        raise FileExistsError(f'Please move the existing file first: {target}')
    checksum = sha256()
    temp = NamedTemporaryFile(dir=target.parent, delete=False)
    path = Path(temp.name)
    try:
        with temp:
            for index in range(4):
                part = ROOT / 'media' / 'master' / f'pycnocline.part{index:02d}'
                with part.open('rb') as src:
                    while chunk := src.read(1024 * 1024):
                        checksum.update(chunk)
                        temp.write(chunk)
        if checksum.hexdigest() != DIGEST:
            raise ValueError('Master SHA-256 mismatch. Check the four original parts.')
        path.replace(target)
    finally:
        path.unlink(missing_ok=True)
    return target


if __name__ == '__main__':
    print('SHA-256 verified:', restore())
