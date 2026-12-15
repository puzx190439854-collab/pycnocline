"""Render the trailer mix in the build directory. All cue times are in seconds."""
import numpy as np
from scipy import signal, ndimage
from scipy.io.wavfile import read, write
import subprocess
from pathlib import Path
media = Path(__file__).resolve().parent / 'sources'
R = 44100
pcm = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(media / 'mix.flac'), '-ac', '2', '-ar', str(R), '-f', 's16le', '-'])
w = np.frombuffer(pcm, dtype='<i2').reshape(-1, 2).astype(float) / 32768
_, v = read(media / 'voice.wav')
v = v.astype(float) / 32768
_, ping = read(media / 'sonar.wav')
ping = ping.astype(float) / 32768
rng = np.random.default_rng(891)
out = np.zeros((R * 60, 2))


def slide(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)



def filt(x, f, typ='bandpass', order=3):
    return signal.sosfilt(signal.butter(order, f, fs=R, btype=typ, output='sos'), x, axis=0)



def rms(x):
    return np.mean(x ** 2) ** 0.5



def place(a, X, db, fade=0.05, tail=0.24, pan=0):
    x = X.copy()
    if len(x.shape) == 1:
        x = np.column_stack([x, x])
    n = round(a * R)
    t = np.arange(len(x)) / R
    x *= 10 ** (db / 20) / max(1e-07, rms(x))
    x *= np.array([np.sqrt(1 - pan), np.sqrt(1 + pan)])
    x *= (np.sin(slide(t / fade) * 1.570796) * np.sin(slide((t[-1] - t) / tail) * 1.570796))[:, None]
    end = min(len(out), n + len(x))
    out[n:end] += x[:end - n]



def cut(a, s, d, db, fade=0.06, tail=0.3, lo=0, rev=False):
    x = w[round(R * s):round(R * (s + d))]
    if rev:
        x = x[::-1]
    if lo:
        x = filt(x, lo, 'lowpass')
    place(a, x, db, fade, tail)



def sonar(a, db):
    place(a, ping, db, 0.004, 0.18)



def wash(a, d, db, pan=0):
    t = np.arange(round(R * d)) / R
    x = filt(rng.standard_normal(len(t)), [42, 342])
    x /= x.std()
    y = filt(rng.standard_normal(len(t)), [232, 3300])
    y /= y.std()
    z = (t / d) ** 3
    place(a, (x + y * z * 0.43) * (0.09 + z), db, 0.22 * d, 0.044, pan)



def thud(a, db):
    cut(a, 112.435, 1.35, db, 0.009, 0.5, 380)



def echo(a, s, d, db):
    x = w[round(R * s):round(R * (s + d))]
    y = []
    for j in range(2):
        t = np.arange(3 * R) / R
        h = filt(rng.standard_normal(len(t)), [70, 1500]) * np.exp(-1.85 * t) * slide(t / 0.055)
        y.append(signal.fftconvolve(h, x[:, j])[:int(3.5 * R)])
    place(a, np.column_stack(y), db, 0.055, 0.71)


# A diver hears a moving mass. The cut holds on the return of the sonar.
cut(0, 125.25, 3.055, -16, 0.075, 0.075)
sonar(0.087, -31)
wash(2.04, 1, -23, 0.21)
echo(2.81, 127.92, 0.25, -32)
cut(2.98, 63, 3.35, -34, 0.04, 0.8)
sonar(3.23, -29)
cut(3.06, 289.49, 3.12, -24, 0.018, 1.87, 210)
wash(5.11, 0.95, -28, 0.31)

# Station and dive cage. Let the air lock shut across the cut.
cut(5.79, 2, 3.68, -24, 0.43, 0.39)
cut(7.7, 7.27, 1.67, -22, 0.09, 0.19)
cut(9.07, 14.44, 2.56, -22, 0.08, 0.8)
cut(9.94, 21.67, 6.22, -21, 0.35, 0.65)
cut(12.47, 33.86, 2.88, -24, 0.37, 0.29)
cut(14.95, 44.83, 1.52, -25, 0.09, 0.5)
cut(15.41, 54.38, 1.17, -23, 0.021, 0.2)
cut(16.32, 61.57, 1.45, -27, 0.13, 0.3)
sonar(16.53, -32)
cut(17.22, 70.97, 2.74, -16, 0.16, 0.127)
echo(19.19, 72.88, 0.36, -33)

# Retreat to the sea floor.
cut(19.94, 77.69, 2.34, -21, 0.095, 0.3)
cut(21.03, 86.24, 1.27, -22, 0.07, 0.25)
cut(21.85, 95.62, 1.23, -21, 0.075, 0.15)
cut(22.56, 99.94, 2.99, -21, 0.1, 0.63)
wash(24.12, 0.91, -23, -0.36)
thud(24.99, -20)
cut(24.96, 116.91, 2.31, -24, 0.16, 0.28)
sonar(25.19, -34)
cut(26.72, 131.59, 2.08, -19, 0.22, 0.27)
cut(28.22, 143.3, 3.47, -18, 0.32, 0.48)
"# Carry a single continuous extract of the previous film's public domain Deep River adaptation."
cut(16.95, 243.84, 30.12, -21.3, 7.1, 0.15)
cut(30.94, 163.98, 1.73, -23, 0.26, 0.3)
cut(32.18, 174.4, 1.45, -21, 0.079, 0.25)
cut(33.2, 178.57, 1.48, -22, 0.09, 0.32)
cut(33.88, 182.04, 3.01, -20, 0.14, 0.43)
cut(35.77, 185.8, 2.16, -23, 0.34, 0.55)
cut(36.5, 194.3, 1.78, -25, 0.22, 0.4)
cut(37.81, 211.01, 2.8, -24, 0.32, 0.56)
cut(39.19, 202.67, 5.51, -29, 0.65, 0.65)
sonar(40.01, -36)
cut(42.25, 150.95, 2.52, -25, 0.33, 0.33, 435)
sonar(44.47, -34)
cut(46.97, 62, 2.56, -33, 0.14, 0.25)
sonar(47.12, -36)

# The flare and the intake. No reveal of the fate of the sub.
cut(49.31, 274.06, 4.62, -15, 0.031, 0.19)
cut(53.77, 277.98, 0.7, -15.4, 0.16, 0.055)
cut(49.37, 16.5, 0.74, -22, 0.006, 0.29)
warning = filt(v, [250, 4100])
warning = np.tanh(0.165 * warning / rms(warning) * 2.1)
warning = filt(warning, [315, 3950])
place(50.81, warning, -22, 0.03, 0.23, -0.11)
place(50.91, warning, -34, 0.03, 0.22, 0.4)
wash(53.23, 1.205, -23)
cut(54.897, 289.407, 4.35, -20, 0.02, 1.42)
echo(54.95, 112.43, 0.33, -31)
cut(54.91, 144.52, 4.8, -26, 0.32, 2.46, 540)
sonar(57.54, -33)

# Shape the transients of the impact and protect mobile playback
y = filt(out, 31, 'highpass', 2)
y += 0.09 * filt(y, [520, 4200], order=2)
y += 0.1 * filt(y, [98, 219], order=2)
y *= 1.21
p = ndimage.maximum_filter1d(abs(y).max(axis=1), size=2300)
gain = np.minimum(1.0, 0.735 / (p + 1e-07))
gain = np.convolve(gain, np.ones(785) / 785, 'same')
y *= gain[:, None]
y *= 1.04
write('dub.wav', R, np.int16(np.clip(y, -1, 1) * 32767))
