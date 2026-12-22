"""Render the game's pictures with Blender (pip install bpy numpy pillow).

  python render.py ingredients --out DIR [names...]   one transparent still life each
  python render.py scenes --out DIR [names...]        one still of each cooking action
  python render.py scenes --loop --out DIR [names...] every frame of each action
"""
import argparse
import pathlib
import sys
import time
import traceback

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bpy
import numpy as np
from PIL import Image, ImageFilter
import kit

ap = argparse.ArgumentParser()
ap.add_argument('what', choices=['ingredients', 'scenes'])
ap.add_argument('names', nargs='*')
ap.add_argument('--px', type=int, default=400)
ap.add_argument('--samples', type=int, default=32)
ap.add_argument('--threads', type=int, default=0, help='0 uses every core')
ap.add_argument('--loop', action='store_true', help='scenes only: render every frame of the action')
ap.add_argument('--shard', default='0/1', help='render every n-th name, starting at i: i/n')
ap.add_argument('--out', type=pathlib.Path, required=True)
a = ap.parse_args()
i, n = map(int, a.shard.split('/'))
bad = []


def threads():
    r = bpy.context.scene.render
    if a.threads:
        r.threads_mode, r.threads = 'FIXED', a.threads


def still(name):
    import ingredients as I
    kit.reset()
    g = kit.Group(getattr(I, name)())
    kit.frame(g.flat())
    v = kit.verts(g.flat())
    kit.studio(max(v.max(0) - v.min(0)) / 3)
    kit.catcher()
    kit.setup(a.px, a.samples, True)
    threads()
    kit.shoot(a.out / f"{name.replace('_', '-')}.png")


def moving(anim, frames, tmp):
    """The part of the picture that changes during the loop, as a small mask.

    The noise seed is fixed, so tiny rough renders only differ where something moved.
    """
    kit.setup((160, 120), 4, False)
    s = bpy.context.scene.cycles
    s.use_denoising = s.use_adaptive_sampling = False
    first, mask = None, np.zeros((120, 160), bool)
    for f in range(0, frames, 2):
        anim(f / frames)
        kit.shoot(tmp)
        im = Image.open(tmp).convert('RGB')
        px, soft = (np.asarray(p).astype(int) for p in (im, im.filter(ImageFilter.GaussianBlur(2))))
        first = first or (px, soft)
        # sharp changes, and faint ones that cover some ground: soft shadows
        mask |= (np.abs(px - first[0]).max(-1) > 14) | (np.abs(soft - first[1]).max(-1) > 5)
    m = Image.fromarray((mask * 255).astype('uint8'))
    return m.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(9))


def loop(name):
    import scenes as S
    kit.reset()
    anim = getattr(S, name)()
    frames = S.FRAMES.get(name, 20)
    d = a.out / name.replace('_', '-')
    d.mkdir(parents=True, exist_ok=True)
    size = (a.px, a.px * 3 // 4)
    threads()
    mask = moving(anim, frames, d / 'tmp.png')
    soft = mask.resize(size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(size[0] / 110))
    ys, xs = np.nonzero(np.asarray(soft))  # everything the blend touches has to be rendered
    # one good frame for everything that stays still
    kit.setup(size, a.samples * 3, False)
    anim(0)
    kit.shoot(d / 'tmp.png')
    base = Image.open(d / 'tmp.png').convert('RGB')
    r = bpy.context.scene.render
    kit.setup(size, a.samples, False)
    r.use_border = True
    r.border_min_x, r.border_max_x = max(xs.min() - 2, 0) / size[0], min(xs.max() + 3, size[0]) / size[0]
    r.border_min_y, r.border_max_y = 1 - min(ys.max() + 3, size[1]) / size[1], 1 - max(ys.min() - 2, 0) / size[1]
    print(name, 'moving area', round((r.border_max_x - r.border_min_x) * (r.border_max_y - r.border_min_y), 2), flush=True)
    for f in range(frames):  # frame 0 too: with less noise than the others, it would flicker once a loop
        anim(f / frames)
        kit.shoot(d / 'tmp.png')
        Image.composite(Image.open(d / 'tmp.png').convert('RGB'), base, soft).save(d / f'{f:03d}.png')
    (d / 'tmp.png').unlink()


def scene(name):
    import scenes as S
    kit.reset()
    anim = getattr(S, name)()
    kit.setup((a.px, a.px * 3 // 4), a.samples, False)
    threads()
    if anim:
        anim(S.POSTER.get(name, .35))
    kit.shoot(a.out / f"{name.replace('_', '-')}.png")


if a.what == 'ingredients':
    from ingredients import NAMES
    job = still
else:
    from scenes import NAMES
    job = loop if a.loop else scene
for name in (a.names or NAMES)[i::n]:
    t = time.time()
    try:
        job(name)
        print('OK', name, round(time.time() - t, 1), flush=True)
    except Exception:
        bad.append(name)
        traceback.print_exc()
if bad:
    sys.exit(f'FAILED {bad}')
