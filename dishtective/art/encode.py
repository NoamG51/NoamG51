"""Turn renders into the files the game loads: python encode.py RENDERS ../src/art

RENDERS holds ing/ (ingredients), stills/ (finished dishes) and loops/<action>/ (frames).
"""
import pathlib
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image
from scenes import POSTER

FPS = 12
CUT = {'shakshuka-4', 'guacamole-1', 'pizza-1', 'pizza-2', 'pizza-3'}  # these end somewhere new: hold, then fade back to the start
STEAM = {'shakshuka-2': .16, 'shakshuka-3': .26, 'shakshuka-4': .2, 'shakshuka-5': .3}


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def ingredient(src, dst):
    """Tint the shadow navy, soften it, and fade it out before the picture's edge."""
    p = np.asarray(Image.open(src).convert('RGBA')).astype(float) / 255
    h, w = p.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    fade = smooth(np.minimum(x, w - 1 - x) / (w * .2)) * smooth(np.minimum(y, h - 1 - y) / (h * .2))
    shadow = np.clip(1 - p[..., :3].max(-1) / .10, 0, 1) * (p[..., 3] < .985)
    p[..., :3] = p[..., :3] * (1 - shadow[..., None]) + np.array([.05, .10, .30]) * shadow[..., None]
    soft = np.clip((p[..., 3] - .07) / .93, 0, 1) * .8 * fade  # drop the faint haze, which would show as a box
    p[..., 3] = p[..., 3] * (1 - shadow) + soft * shadow
    im = Image.fromarray((p * 255 + .5).astype('uint8'))
    if src.stem == 'plate':  # keep the plate and its shadow, drop the empty space
        im = im.crop((0, round(h * .225), w, round(h * .9)))
    im.save(dst, quality=84, method=4)


def steam(shape, t, amount, seed=3):
    """Wisps that rise and sway, and join up at the end of the loop."""
    h, w = shape
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(float)
    up = 1 - y / (h * .66)  # 0 at the food, 1 near the top
    env = np.clip(up / .25, 0, 1) * np.clip((.98 - up) / .6, 0, 1) * (up > 0)
    out = np.zeros(shape)
    for k in range(7):
        c = w * (.27 + .055 * k + r.uniform(-.02, .02))
        a, b, d = r.uniform(0, 2 * np.pi, 3)
        mid = c + w * (.012 + .05 * up) * np.sin(up * r.uniform(4, 7) - 2 * np.pi * t + a) + w * .03 * up * np.sin(up * 2.4 + b)
        wide = w * (.014 + .05 * np.clip(up, 0, 1))
        out += np.exp(-((x - mid) / wide) ** 2) * (.5 + .5 * np.sin(up * 7 - 2 * np.pi * t + d)) * r.uniform(.6, 1)
    return np.clip(out * env * amount, 0, .6)[..., None]


def steamed(im, name, t):
    p = np.asarray(im.convert('RGB')).astype(float)
    if name in STEAM:
        a = steam(p.shape[:2], t, STEAM[name])
        p = p + (252 - p) * a
    return p


def loop(d, out):
    name = d.name
    fr = [Image.open(f).convert('RGB') for f in sorted(d.glob('[0-9]*.png'))]
    best = round(POSTER.get(name.replace('-', '_'), .35) * len(fr))
    if name in CUT:
        fr += [fr[-1]] * 9 + [Image.blend(fr[-1], fr[0], (i + 1) / 6) for i in range(5)]
    px = [steamed(f, name, i / len(fr)).astype('uint8') for i, f in enumerate(fr)]
    Image.fromarray(px[best]).save(out / f'{name}.webp', quality=82, method=4)
    h, w = px[0].shape[:2]
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
                    '-an', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', str(out / f'{name}.mp4')],
                   input=b''.join(p.tobytes() for p in px), check=True)


src, out = map(pathlib.Path, sys.argv[1:3])
out.mkdir(parents=True, exist_ok=True)
for f in sorted((src / 'ing').glob('*.png')):
    ingredient(f, out / f'{f.stem}.webp')
for f in sorted((src / 'stills').glob('*.png')):
    Image.fromarray(steamed(Image.open(f), f.stem, .3).astype('uint8')).save(out / f'{f.stem}.webp', quality=84, method=4)
for d in sorted((src / 'loops').glob('*/')):
    if not (d / 'tmp.png').exists():  # still rendering
        loop(d, out)
print(len(list(out.glob('*.webp'))), 'pictures,', len(list(out.glob('*.mp4'))), 'loops,', round(sum(f.stat().st_size for f in out.iterdir()) / 1e6, 1), 'MB')
