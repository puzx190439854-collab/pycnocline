"""Generate moving bathymetry, chapter cards and the title lockup at 24 fps."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, math, subprocess as sp
rng = np.random.default_rng(8721)
W, H = (720, 1280)


def clip(t):
    return min(max(t, 0), 1)



def sm(t):
    t = clip(t)
    return t * t * (3 - 2 * t)



def typeon(im, txt, x, y, size, gap, color, face='sans'):
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-' + ('Bold' if face == 'bold' else 'Regular') + '.ttc', size, 2) if face != 'mono' else ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', size)
    d = ImageDraw.Draw(im)
    widths = [font.getlength(k) for k in txt]
    x = x - (sum(widths) + (len(txt) - 1) * gap) / 2
    box = d.textbbox((0, 0), txt, font=font)
    for c, w in zip(txt, widths):
        d.text((round(x), round(y - (box[1] + box[3]) / 2)), c, font=font, fill=color)
        x += w + gap



def topo(phase):
    y, x = np.mgrid[-60:H + 60, -54:W + 54].astype('f')
    X = x - 360
    Y = y - 640
    p = phase
    r = X * 0.94 + 116 * np.sin(y * 0.0063 + p) + 62 * np.sin(x * 0.007 + y * 0.0081) + 13 * np.sin(0.028 * x + 0.019 * y + np.sin(y * 0.025) * 1.6)
    z = np.sqrt(20000 + r * r) + np.cos(y * 0.005) * 75 + 25 * np.sin(x * 0.004 - y * 0.0113) + 20 * np.sin(0.022 * y + p) + 3 * np.sin(x * 0.072 + y * 0.064 + p + np.cos(x * 0.016) * 4)
    z = z + 3 * np.cos(y * 0.043 + np.cos(x * 0.033 + y * 0.01) * 4)
    ridges = np.exp(-((z / 24 - np.round(z / 24)) / 0.045) ** 2)
    ridges += np.exp(-((z / 120 - np.round(z / 120)) / 0.023) ** 2) * 0.75
    vis = (0.2 + 0.8 * (1 - np.exp(-(X / 300) ** 4 - (Y / 335) ** 4))) * (0.64 + 0.3 * np.cos(0.006 * x + y * 0.005))
    f = 0.36 + np.exp(-((x - 470) / 400) ** 2 - ((y - 320) / 540) ** 2) * 0.76
    col = f[:, :, None] * [5, 22, 22] + vis[:, :, None] * ridges[:, :, None] * [19, 50, 41] + [1, 3, 4]
    col += rng.normal(0, 1.8, x.shape)[:, :, None]
    im = Image.fromarray(np.uint8(np.clip(col, 0, 255)))
    return im

dust = [(rng.random() * 720, rng.random() * 1280, rng.uniform(0.4, 2), rng.uniform(4, 22), rng.uniform(0.3, 1.7)) for _ in range(118)]


def mark(d, y, s, c):
    for j in range(3):
        w = (27 - j * 6) * s
        dy = (j - 1) * s * 11
        d.line([(360 - w, y + dy - 6 * s), (360, y + dy + 4 * s), (360 + w, y + dy - 6 * s)], fill=c, width=int(3 * s), joint='curve')



def makecard(name, n, preview=False):
    if name == 'black':
        with open('black%d.raw' % n, 'wb') as f:
            f.write((bytes([16]) * 921600 + bytes([128]) * 460800) * n)
        return
    ix = ['river', 'where', 'title'].index(name)
    bg = topo([0, 2.8, 0.45][ix])
    end = ix == 2
    fg = Image.new('RGB', (720, 1280))
    d = ImageDraw.Draw(fg)
    mint = (176, 221, 205)
    amber = (245, 179, 91)
    bone = (239, 239, 202)
    if end:
        typeon(fg, '密度跃层', 360, 575, 123, 19, bone, 'bold')
        typeon(fg, 'PYCNOCLINE', 360, 709, 31, 16, mint, 'mono')
        typeon(fg, '第一人称深海探索游戏', 360, 865, 24, 6, (204, 207, 177))
        typeon(fg, 'GIANT LURKER   /   SOMERSBY     +     BLOOP   /   ANEES ANIMATES', 360, 1087, 14, 0, (134, 159, 145), 'mono')
        typeon(fg, '3D MODELS   CC BY 4.0      ·      DEEP RIVER   /   1905', 360, 1112, 14, 0, (134, 159, 145), 'mono')
        mark(d, 402, 1.14, amber)
        for a, b, s in [(575, 578, 7), (579, 582, -6), (583, 588, -3), (588, 650, 3)]:
            fg.paste(fg.crop((0, a, 720, b)), (s, a))
        col = np.asarray(fg).astype('f')
        col[579:650] *= [0.68, 0.93, 0.94]
        col *= np.clip(rng.normal(1, 0.085, (1280, 720, 1)), 0, 1.2)
        fg = Image.fromarray(np.uint8(np.clip(col, 0, 255)))
    else:
        if ix == 0:
            typeon(fg, '海底有一条河', 360, 630, 64, 12, bone)
            typeon(fg, 'MARIANA TRENCH   /   10 830 M', 360, 726, 19, 3, mint, 'mono')
        else:
            typeon(fg, '它流向哪里', 339, 630, 64, 12, bone)
            typeon(fg, '?', 556, 631, 69, 0, bone, 'mono')
            typeon(fg, 'DEPTH   /   – – – – – M', 360, 726, 19, 3, mint, 'mono')
        mark(d, 495, 1, amber)
    glow = fg.filter(ImageFilter.GaussianBlur(9)).point(lambda v: v * 0.26)
    fg = ImageChops.add(fg, glow)
    if not preview:
        proc = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pixel_format', 'rgb24', '-s', '720x1280', '-r', '24', '-i', '-', '-filter_threads', '2', '-pix_fmt', 'yuv420p', '-f', 'rawvideo', name + '.raw'], stdin=sp.PIPE)
    for j in [n // 2] if preview else range(n):
        t = j / 24
        u = j / (n - 1)
        off = int(83 * u)
        im = bg.crop((54, 18 + off, 774, 1298 + off))
        ink = ImageDraw.Draw(im, 'RGBA')
        for x, y, r, v, h in dust:
            xx = round(x + 7 * math.cos(t * h + x))
            yy = round((y - v * t) % 1280)
            al = int((60 + 35 * math.sin(t * h + x)) * min(1, r / 1.6))
            ink.ellipse((xx - r / 2, yy - r / 2, xx + r / 2, yy + r / 2), fill=(175, 245, 202, al))
        for k in range(-16, 17):
            y = 640 + k * 29
            if k % 4 == 0:
                l = 22
            elif k % 2 == 0:
                l = 11
            else:
                l = 6
            ink.line((0, y, l, y), fill=(159, 210, 197, 85))
            ink.line((719 - l, y, 719, y), fill=(159, 210, 197, 85))
        y = round(250 + 730 * (0.5 - 0.45 * math.cos(u * 2.4)))
        for x, s in [(11, 1), (709, -1)]:
            ink.polygon([(x, y - 6), (x + s * 10, y), (x, y + 6)], fill=(*amber, 195))
        zoom = 1 + (u - 0.5) * (0.046 if end else 0.031)
        l = int(W * (1 - zoom) / 2)
        top = int(H * (1 - zoom) / 2)
        panel = fg.resize((W - 2 * l, H - 2 * top), Image.Resampling.BILINEAR).crop((-l, -top, W - l, H - top))
        if end and j < 9:
            for k in range(7):
                y = int(rng.integers(511, 640))
                h = int(rng.integers(2, 12))
                panel.paste(panel.crop((0, y, 720, y + h)), (int((9 - j) * rng.uniform(-3, 3)), y))
        gain = sm((j - 2) / 10) * sm((n - j) / 8) if not end else (0.55 + 0.45 * sm(j / 7)) * sm((n - 1 - j) / 17)
        if gain < 0.999:
            panel = panel.point(lambda a: a * gain)
        im = ImageChops.add(im, panel)
        base = sm((j + 1) / 6) * sm((n - j) / 6) if not end else sm((n - j) / 12)
        if base < 0.999:
            im = im.point(lambda a: a * base)
        if preview:
            im.resize((360, 640), Image.Resampling.LANCZOS).save(name + '.png')
        else:
            proc.stdin.write(im.tobytes())
    if not preview:
        proc.stdin.close()
        assert proc.wait() == 0
