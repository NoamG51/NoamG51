"""Cooking actions. Each function builds a set and returns anim(t), t in 0..1, or None for a still."""
from kit import *
import ingredients as I

TABLE = '#b9d0e2'
POSTER = {'shakshuka_4': .36, 'pizza_1': .75, 'guacamole_1': .6, 'pizza_2': .6, 'pizza_3': .72, 'guacamole_4': .3}
FRAMES = {'shakshuka_4': 32, 'pizza_1': 28, 'pizza_2': 32, 'pizza_3': 32, 'guacamole_1': 32}  # the rest loop in 20


def set_(at=(0, 0, .3), w=9., elev=44, azim=0, k=1.9):
    t = mesh([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], TABLE, mat(rough=.55))
    studio(k, .5)
    c = camera(at, elev, 26, azim)
    c.data.angle = 2 * math.atan(w / 2 / 26)
    return t


def ease(x, a=0., b=1.): return float(step(a, b, x))
def wave(t, n=1): return .5 - .5 * math.cos(tau * n * t)


def board(hx=3.6, hy=2.3, a=0.):
    b = box(hx, hy, .16, lambda P: wood(P), mat(rough=.45, coat=.15), .14, n=150)
    return put(b, (0, 0, .16), (0, 0, a))


BZ = .32  # top of the board


def knife(L=3.4):
    """Edge down along +x, tip at the origin, handle behind at -x."""
    n = 60
    x = np.linspace(0, 1, n)
    top = .78 - .58 * np.clip((x - .45) / .55, 0, 1) ** 2
    bot = .18 * x ** 5
    mid = bot + np.minimum(.2, (top - bot) * .45)  # the bevel, which has to stay under the spine at the tip
    k = np.minimum(1, (top - bot) / .3)  # thinner towards the tip
    V, F = [], []
    for sgn in (-1, 1):
        for i in range(n):
            V += [(x[i] * L - L, 0, bot[i]), (x[i] * L - L, sgn * .035 * k[i], mid[i]), (x[i] * L - L, sgn * .045 * k[i], top[i])]
    for q in (0, n * 3):
        for i in range(n - 1):
            for j in range(2):
                a = q + i * 3 + j
                F.append((a, a + 3, a + 4, a + 1))
    for i in range(n - 1):
        F.append((i * 3 + 2, i * 3 + 5, n * 3 + i * 3 + 5, n * 3 + i * 3 + 2))
    F += [(0, 1, n * 3 + 1), (1, 2, n * 3 + 2, n * 3 + 1)]  # heel
    b = mesh(V, F, '#d5dae0', mat(rough=.24, metal=1.), smooth=False)
    h = put(box(1.05, .12, .2, COBALT, mat(rough=.3, coat=.5), .1, n=30), (-L - .95, 0, .56))
    g = Group([b, h, put(box(.12, .1, .24, '#c9ced6', steel(), .05, n=12), (-L, 0, .54))])
    for i in range(3):
        g.append(put(ball('#e8ebef', steel(), (.06, .13, .06), nu=14, nv=10), (-L - .45 - .5 * i, 0, .56)))
    return g


def pan(R=2.7):
    iron = mat(rough=.38, coat=.15, bump=.12, bscale=30)
    p = lathe([(0, 0), (.86 * R, 0), (.95 * R, .1), (1.04 * R, .75), (1.06 * R, .8), (1.0 * R, .82), (.9 * R, .2), (.84 * R, .12), (0, .12)], '#23262b', iron, nv=160, nu=140)
    h = box(1.15, .27, .1, '#23262b', iron, .09, n=40, warp=lambda P: P * np.stack([np.ones(len(P)), 1 + .25 * P[:, 0], np.ones(len(P))], -1))
    return Group([p, put(h, (1.04 * R + 1.05, 0, .72), (0, -5, 0))]).put(rot=(0, 0, -32))


def dice(cols, k=.14, flat=.75, m=None):
    m = m or mat(rough=.2, sss=.4, coat=.5)
    return [box(k, k * .9, k * flat, c, m, k * .45, k * .2, 6, i, 10) for i, c in enumerate(cols)]


ONION = ('#fbf7e2', '#f3efcf', '#f8f2d8')
PEPPER = ('#d3200f', '#e23a1c', '#c21709')
TOM = ('#dd2a14', '#e8432a', '#cf1d0c')


def strip(c='#d3200f', L=.55):
    return tube([(-L, 0, 0), (0, .16, 0), (L, 0, 0)], [.05, .1, .1, .05], lambda t, a, P: mix(c, '#f07a4a', step(.2, .9, np.sin(a)) * .7), I.FLESH(), nv=14, n=20, flat=.65)


def garlic_slice():
    return disk(lambda t: .15 * (1 + .15 * np.cos(t)), '#fbf3da', I.FLESH(), z=lambda s, t, P: .03 * (1 - s ** 4), nr=8, nt=24)


def half_slice(R=.95, th=.07, col=None):
    """An onion slice standing on its flat side, facing +x."""
    out = lambda t: np.where(np.sin(t) >= -.02, 1., .02 / np.maximum(np.abs(np.sin(t)), .02)) * R
    def face(s, t, P):
        r = np.hypot(P[..., 0], P[..., 1]) / R
        line = np.exp(-(((r * 7.5) % 1 - .5) / .11) ** 2)
        return mix(mix('#fdfae8', '#c4cf8c', .8 * line), '#dfe3b4', step(.95, .98, r))
    g = Group([disk(out, face, I.FLESH(), z=th), disk(out, face, I.FLESH(), z=-th), disk(out, '#e6e8c0', I.FLESH(), z=lambda s, t, P: th * (2 * step(.9, 1, s) - 1))])
    return g.put(rot=(90, 0, 90))


def chopping(kn, z=BZ, lift=17, loc=(0, 0), ang=0, n=2):
    """Rock a knife on its tip."""
    r = kn.rig()
    def go(t):
        r.location = (loc[0], loc[1], z)
        r.rotation_euler = (0, math.radians(lift * wave(t, n)), math.radians(ang))
    return go


def sauce(R=2.42, z=.42, chunks=46, c=('#c2200c', '#e2451c', '#a51706'), body=mat, seed=3):
    """Simmering tomato sauce."""
    def col(s, t, P):
        n = noise(P, 2.2, seed, 4)
        o = step(.35, .9, noise(P, 1.3, seed + 5))
        return mix(mix(c[2], c[1], .5 + .55 * n), '#ee7a22', .35 * o)
    d = disk(R, col, mat(rough=.17, sss=.25, coat=.8), z=lambda s, t, P: z + .06 * noise(P, 2.2, seed, 4) + .05 * step(.93, 1, s), nr=120, nt=220)
    g = Group([d])
    T = dice(TOM + ('#c4200c', '#d63a1c'), .15, .6) + dice(('#e98a4e', '#e2542c'), .1)
    for i in range(chunks):
        r, a = R * .93 * math.sqrt(rng.uniform()), rng.uniform(0, tau)
        g.append(put(dup(T[rng.integers(len(T))]), (r * math.cos(a), r * math.sin(a), z + .0), (rng.uniform(-25, 25), rng.uniform(-25, 25), rng.uniform(0, 360))))
    for o in T:
        bpy.data.objects.remove(o)
    return g


def bubbles(R=2.2, z=.44, n=22, c='#d23414', avoid=()):
    out = []
    while len(out) < n:
        r, a = R * math.sqrt(rng.uniform()), rng.uniform(0, tau)
        x, y = r * math.cos(a), r * math.sin(a)
        if any(math.hypot(x - p[0], y - p[1]) < p[2] for p in avoid):
            continue
        b = ball(c, mat(rough=.06, coat=1., sss=.3), (1, 1, .75), nu=20, nv=14)
        out.append((b, x, y, rng.uniform(0, 1), rng.uniform(.07, .17)))
    def go(t):
        for b, x, y, p, k in out:
            q = (t * 2 + p) % 1
            s = k * math.sin(min(q / .8, 1) * pi / 2) * (1 if q < .8 else 0.02)
            b.location = (x, y, z)
            b.scale = (s, s, s)
    return go


def fried(R=.72, seed=1, set_white=1.):
    """An egg sitting in sauce."""
    o = lambda t: R * (1 + .1 * np.cos(3 * t + seed) + .06 * np.cos(5 * t + 2 * seed))
    w = disk(o, lambda s, t, P: mix('#fdfbf3', '#f3e8d8', step(.75, 1, s)), mat(rough=.14, sss=.5, rad=(1, .9, .7), coat=.7),
             z=lambda s, t, P: .13 * (1 - s ** 3.5) + .03 * noise(P, 3, seed))
    y = ball(lambda P: mix('#f59a04', '#fdb813', .5 + .5 * P[..., 2]), mat(rough=.06, sss=.5, rad=(1, .5, .1), coat=1.), (.36, .36, .28))
    return Group([w, put(y, (.04, .02, .16))])


def only(objs, i):
    for k, g in enumerate(objs):
        if k != i:
            for o in (g.flat() if isinstance(g, Group) else [g]):
                bpy.data.objects.remove(o)
    return objs[i] if isinstance(objs[i], Group) else Group([objs[i]])


def spatula():
    c = lambda P: wood(P, '#d8a468', '#ad7238')
    m = mat(rough=.55)
    b = box(.62, .38, .05, c, m, .05, n=26)
    h = tube([(.5, 0, .02), (.95, 0, .2), (1.7, 0, .85), (4., 0, 2.9)], [.13, .11, .1, .12], lambda t, a, P: wood(P, '#d8a468', '#ad7238'), m)
    return Group([b, h])


def scatter(objs, n, box_, z, tilt=12):
    g = Group()
    for i in range(n):
        g.append(put(dup(objs[rng.integers(len(objs))]), (rng.uniform(*box_[:2]), rng.uniform(*box_[2:]), z), (rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), rng.uniform(0, 360))))
    for o in objs:
        bpy.data.objects.remove(o)
    return g


def fall(objs, x, y, z0, z1, spread=.25, n=2):
    """Loop small things falling."""
    P = [(o, x + rng.normal() * spread, y + rng.normal() * spread, rng.uniform(0, 1), rng.uniform(0, 360)) for o in objs]
    def go(t):
        for o, a, b, p, r in P:
            q = (t * n + p) % 1
            o.location = (a, b, z0 + (z1 - z0) * (.25 * q + .75 * q * q))
            o.rotation_euler = (q * 4 + r, r, r)
    return go


def both(*f):
    return lambda t: [g(t) for g in f]


# ---------- shakshuka ----------
def shakshuka_1():
    """Chop onion, pepper and garlic."""
    set_((0, -.1, .3), 8.6)
    board()
    on = Group()
    for i in range(5):
        on.append(half_slice(.92 - .045 * (4 - i)).put(rot=(0, 26 - 5 * i, 0)).put((-1.62 + .27 * i, 0, 0)))
    peeled = lambda s, t, P: mix('#fbf6df', '#cdd79a', .5 * step(.1, .9, noise(P * [6, .5, .5], 1.6, 3)) + .25 * s)
    on.append(half(1., .88, peeled, '#fbf6df', I.FLESH(), I.FLESH()).put(rot=(180, 0, 0), s=.95).put((.95, 0, .02)))
    on.put(rot=(0, 0, 132)).put((.1, .25, BZ))
    pile(dice(ONION, .13), .75, 40, .3, BZ + .08, .16).put((-2.5, 1.05, 0))
    pile([strip(c) for c in PEPPER], .85, 17, .28, BZ + .1, .15, tilt=25).put((2.35, .75, 0))
    for x, y, a in ((-2.95, -.45, 20), (-2.3, -.3, 100), (-2.7, -1.0, -50)):
        ground(put(I.clove(.4), rot=(0, 80, a)), BZ).put((x, y, 0))
    ground(Group([I.pepper_whole(R=.72)]).put(rot=(0, 0, 30))).put((2.75, -1.3, BZ))
    return chopping(knife(), loc=(1.32, 1.55), ang=42)


def shakshuka_2():
    """Soften them in olive oil."""
    set_((.15, 0, .3), 8.4, 50)
    pan()
    disk(2.4, '#7a5a1c', mat(rough=.08, coat=1.), z=.15)
    bits = pile(dice(ONION + ('#f2e2ae', '#eed28a'), .14), 2.25, 135, .22, .22, .17, tilt=40)
    bits += pile([strip(c) for c in PEPPER], 2.2, 40, .25, .3, .2, tilt=25)
    bits += pile([garlic_slice()], 2.1, 14, .15, .42, .2, tilt=20)
    base = [(o, o.matrix_basis.translation.copy(), rng.uniform(0, tau)) for o in bits]
    s = spatula().put(rot=(0, 8, 0)).rig()  # the handle has to clear the rim of the pan
    def go(t):
        a = tau * t
        x, y = 1.0 * math.cos(a) - .1, .85 * math.sin(a)
        s.location = (x, y, .68)
        s.rotation_euler = (0, 0, math.radians(38 + 10 * math.sin(a)))
        for o, p, ph in base:
            dx, dy = p.x - x, p.y - y
            k = math.exp(-(dx * dx + dy * dy) / .5)
            o.location = (p.x - .22 * math.sin(a) * k, p.y + .22 * math.cos(a) * k, p.z + .13 * k + .02 * math.sin(2 * a + ph))
    return go


def shakshuka_3():
    """Simmer with tomato and cumin."""
    set_((.15, .1, .5), 8.4, 46)
    pan()
    sauce(chunks=80)
    b = bubbles(n=46)
    sp = I.spoon(L=2.2)
    sp.append(disk(lambda t: .37 * (1 + .28 * np.cos(t) ** 2), '#8a5a26', mat(rough=.95, bump=.8, bscale=30), z=lambda s, t, P: .14 * (1 - s ** 2) - .03))
    r = sp.rig()
    grains = [ball('#8f5e28', mat(rough=.8), (.07, .03, .03), nu=8, nv=6) for _ in range(70)]
    f = fall(grains, .1, .1, 1.95, .46, .2)
    def tap(t):
        r.location = (.2, .3, 2.1 + .09 * abs(math.sin(tau * 2 * t)))
        r.rotation_euler = (math.radians(20 + 9 * math.sin(tau * 2 * t)), math.radians(-6), math.radians(24))
    return both(b, f, tap)


SPOTS = [(-1.15, .75), (1.05, .95), (-.95, -1.05), (1.2, -.9)]


def shell(R=.55):
    """Half an eggshell, open towards +x."""
    a = np.linspace(0, pi / 2, 30)
    jag = lambda t, s, r, z: (r, z + .05 * R * np.sign(np.sin(7 * t)) * np.abs(np.sin(7 * t)) ** .5 * (s > .93))
    o = lathe(np.stack([np.sin(a) * .78, -np.cos(a) * 1.02], -1) * R, '#cf9262', mat(rough=.42, sss=.2), jag, raw=True, nu=150)
    i = lathe(np.stack([np.sin(a) * .74, -np.cos(a) * .97], -1) * R, '#fbf6ec', mat(rough=.4, sss=.2), jag, raw=True, nu=150)
    return Group([o, i]).put(rot=(0, 90, 0))


def shakshuka_4():
    """Crack in the eggs."""
    set_((.15, .15, .7), 8.4, 42)
    pan()
    sauce(chunks=60)
    b = bubbles(n=22, avoid=[(x, y, .95) for x, y in SPOTS])
    for i, (x, y) in enumerate(SPOTS[:3]):
        fried(.78, i).put((x, y, .43), (0, 0, 70 * i))
    x, y = SPOTS[3]
    L, R = shell().rig(), shell().put(rot=(0, 0, 180)).rig()
    land = fried(.78, 5).rig()
    yolk = ball('#fba808', mat(rough=.06, sss=.5, rad=(1, .5, .1), coat=1.), (.31, .31, .31))
    wh = lathe([(0, -.4), (.22, -.36), (.38, -.18), (.39, .02), (.27, .3), (.13, .6), (.06, .85), (0, 1.)], '#fffdf6', mat(rough=.05, coat=1., alpha=.45))
    def go(t):
        o = ease(t, .12, .34)
        for e, s in ((L, 1), (R, -1)):
            e.location = (x - s * .62 * o, y, 2.55 + .18 * o)
            e.rotation_euler = (0, math.radians(s * -38 * o), 0)
        q = min(max((t - .24) / .26, 0), 1)
        z = 2.5 - 1.95 * q * q
        hide = t < .2 or q >= 1
        k = 1 + .7 * math.sin(q * pi)
        yolk.location, yolk.scale = (x, y - .24, z + .14), (.95, .95, 1)  # bulges out of the white, towards us
        wh.location, wh.scale = (x, y, z), (1.1 - .1 * k, 1.1 - .1 * k, .6 * k)
        yolk.hide_render = wh.hide_render = hide
        s = ease(t, .49, .62)
        w = 1 + .08 * math.sin((t - .5) * 40) * math.exp(-(max(t - .5, 0)) * 9)
        land.location = (x, y, .43)
        land.scale = (max(s * w, .001), max(s * w, .001), max(.4 + .6 * s, .001))
        land.hide_render = t < .485
    return both(b, go)


def herb_bits(n, R, z, cs=('#3f8f2c', '#5aa838', '#2f7a24'), L=.3):
    return pile([put(leaf(L, L * .37, c, cup=.3, bend=.15, tip=1.), s=1.) for c in cs], R, n, .03, z, .1, tilt=16)


def shakshuka_5():
    set_((.1, -.1, .3), 9.2, 50)
    pan()
    sauce(chunks=70)
    for i, (x, y) in enumerate(SPOTS + [(.05, 0)]):
        fried(.74, i).put((x * 1.02, y * 1.02, .43), (0, 0, 70 * i))
    herb_bits(34, 2.2, .56)
    for i, (x, y, a) in enumerate(((-3.3, -1.7, 10), (-3.0, -2.25, 40))):
        ground(I.slice_(.95).put(rot=(6 + 10 * i, 0, a)), .02 + .25 * i).put((x, y, 0))
    return None


# ---------- guacamole ----------
def guacamole_1():
    """Halve the avocados and take out the stones."""
    set_((0, 0, .5), 8.2, 46)
    board()
    A = I.avocado_half(True).put(s=1.15).rig()
    B = I.avocado_half(False).put(s=1.15).rig()
    ground(I.avocado_half(True).put(rot=(8, 0, 30), s=.95), BZ).put((-2.45, -.9, 0))
    ground(I.avocado_half(False).put(rot=(10, 0, -40), s=.95), BZ).put((2.45, 1.15, 0))
    ground(I.spoon(L=2.4)).put(rot=(0, 0, 150)).put((2.9, -1.35, BZ))
    def go(t):
        # slide apart, then fall open like a book (turning first would push one half through the other)
        m = ease(t, .1, .42) * (1 - ease(t, .9, 1.))
        r = ease(t, .2, .52) * (1 - ease(t, .84, .95))
        A.location, B.location = (-.1 * m, -1.12 * m, BZ + .86), (.1 * m, 1.14 * m, BZ + .86)
        A.rotation_euler = (math.radians(-90 + 102 * r), 0, math.radians(8))
        B.rotation_euler = (math.radians(90 - 86 * r), 0, math.radians(8))
    return go


def chili_ring(c='#cf150c'):
    n = 40
    t, q = np.linspace(0, tau, n, endpoint=False), np.linspace(0, tau, 10, endpoint=False)
    P = np.stack([np.stack([(.17 + .05 * np.cos(a)) * np.cos(t), (.17 + .05 * np.cos(a)) * np.sin(t), np.full(n, .05 * np.sin(a))], -1) for a in q], 1)
    return grid(P, c, I.FLESH(), cu=True, cv=True)


def guacamole_2():
    """Chop onion, tomato, chili and cilantro."""
    set_((0, -.05, .3), 8.6)
    board()
    pile(dice(TOM, .17), .85, 30, .34, BZ + .1, .2).put((-2.5, 1.0, 0))
    pile(dice(ONION, .12), .75, 38, .3, BZ + .08, .15).put((-.55, 1.45, 0))
    pile([chili_ring('#3f8f25'), chili_ring('#53a230'), chili_ring('#cf150c')], .62, 11, .15, BZ + .07, .12, tilt=20).put((2.55, 1.05, 0))
    pile([put(I.fan(.36, c, i, 3, .02, .07)) for i, c in enumerate(('#58a536', '#74b944', '#489630'))], .95, 30, .4, BZ + .1, .15, tilt=28).put((.65, -.25, 0))
    I.bunch(lambda i: I.fan(.5, '#58a536' if i % 2 else '#74b944', i, 3, .02, .07), '')[0].put(rot=(0, 0, 200), s=.8).put((2.5, -1.35, BZ))
    return chopping(knife(), loc=(1.45, .95), ang=40, n=2)


def fork():
    m = steel()
    g = Group([tube([(.6, 0, .02), (1.1, 0, .25), (2.2, 0, .32), (3.5, 0, .2)], [.16, .07, .08, .15], '#dfe3e8', m, flat=.4), put(box(.28, .3, .05, '#dfe3e8', m, .05, n=14), (.42, 0, 0))])
    for i in range(4):
        y = (i - 1.5) * .165
        g.append(tube([(.25, y, 0), (-.2, y, .0), (-.75, y, .14)], [.055, .05, .02], '#dfe3e8', m, nv=10))
    return g


def guac(R=2.05, z=.95, seed=1, bits=True, n=1.):
    def col(s, t, P):
        return mix(mix('#8fb43a', '#c3d662', .5 + .6 * noise(P, 2.4, seed, 4)), '#e3e48c', .5 * step(.3, 1, noise(P, 3.4, seed + 3)))
    g = Group([disk(R, col, mat(rough=.38, sss=.35, sscale=.1, coat=.25, bump=.35, bscale=7), z=lambda s, t, P: z + .32 * (1 - s ** 2) + .11 * noise(P, 2.6, seed, 5), nr=130, nt=240)])
    g += pile(dice(('#b7cf55', '#cfdc74', '#a3c043'), .2, .8, mat(rough=.35, sss=.4, coat=.2)), R * .92, 26, .3, z + .02, .3, tilt=50)
    if bits:
        fl = lambda r: .32 * (1 - (r / R) ** 2)
        for o, k in ((dice(TOM, .14), 34), (dice(ONION, .11), 34), ([chili_ring()], 8)):
            q = pile(o, R * .92, int(k * n / 1.5), .03, z + .06, .1, tilt=35, floor=fl)
            g += q.put(rot=(0, 0, rng.uniform(0, 360)))
        g += pile([I.fan(.2, c, i, 3, .02, .07) for i, c in enumerate(('#3f8f2c', '#58a536'))], R * .9, 14, .03, z + .12, .1, tilt=20, floor=fl)
    return g


def guacamole_3():
    """Mash, leaving some chunks."""
    set_((.2, .1, .8), 7.4, 46)
    bowl(2.25, 1.25)
    guac(bits=False)
    pile(dice(('#cbdb70', '#dde58c', '#a9c648'), .3, .8, mat(rough=.35, sss=.4, coat=.2)), 1.75, 15, .35, 1.12, .4, tilt=40)
    f = fork().rig()
    def go(t):
        h = wave(t, 2)
        a = tau * t
        f.location = (.35 * math.cos(a) - .15, .35 * math.sin(a), 1.42 + .6 * h)
        f.rotation_euler = (0, math.radians(-34 - 6 * h), math.radians(28))
    return go


def guacamole_4():
    """Fold it together and squeeze over the lime."""
    set_((.15, .1, .95), 7.4, 42)
    bowl(2.25, 1.25)
    guac(seed=4)
    l = I.citrus_half(*I.LIME, R=.85).rig()
    only(I.lime(), 1).put(s=.8).put((-3.6, -1.6, 0))
    # drops of juice from the low edge of the lime
    dr = [lathe([(0, -.085), (.05, -.07), (.082, -.01), (.06, .07), (.022, .15), (0, .2)], '#f6fccb', mat(rough=.02, trans=.6, ior=1.2, coat=1.), nu=20, nv=20) for _ in range(9)]
    rows = [((-.2, .1, .38)[i % 3] + rng.normal() * .05, .4 + rng.normal() * .04, (0., .45, .2)[i % 3] + i // 3 / 3 + rng.uniform(-.09, .09)) for i in range(9)]
    def go(t):
        q = wave(t, 2)
        l.location = (.1, .05, 2.9)
        l.rotation_euler = (math.radians(118), 0, math.radians(14))
        l.scale = (1 - .13 * q, 1 + .05 * q, 1 + .05 * q)
        for o, (x, y, p) in zip(dr, rows):
            q = (2 * t + p) % 1
            o.location = (x, y, 2.05 - 1.0 * (.35 * q + .65 * q * q))
    return go


def chip():
    o = lambda t: 1 / np.maximum(np.maximum(np.cos(t), np.cos(t - tau / 3)), np.cos(t + tau / 3)) ** .82 * .5
    c = lambda s, t, P: mix(mix('#f0c25a', '#dfa034', .5 + .6 * noise(P, 5, 3, 4)), '#b87420', .6 * step(.8, 1, s) + .5 * step(.8, 1.1, noise(P, 6, 9)))
    k = disk(o, c, mat(rough=.5, bump=.6, bscale=12), z=lambda s, t, P: .16 * P[..., 0] ** 2 + .04 * noise(P, 3, 2), nr=30, nt=90)
    s = k.modifiers.new('s', 'SOLIDIFY')
    s.thickness = .045
    return k


def guacamole_5():
    set_((0, -.1, .4), 9.4, 46)
    bowl(2.0, 1.15)
    guac(1.83, .88, 6)
    ch = [chip(), chip()]
    for i in range(54):
        a = i * tau / 54 + rng.normal() * .05
        r = rng.uniform(2.65, 3.5)
        put(dup(ch[i % 2]), (r * math.cos(a), r * math.sin(a), rng.uniform(.12, .42)), (rng.uniform(-28, 28), rng.uniform(-28, 28), rng.uniform(0, 360)), 1.15)
    for k, (x, y, a) in enumerate(((.7, .35, 20), (.95, .1, 50))):
        put(dup(ch[0]), (x, y, 1.65), (62, 8 * k, a), 1.15)
    for o in ch:
        bpy.data.objects.remove(o)
    ground(I.citrus_half(*I.LIME, R=.62).put(rot=(40, 0, 10))).put((-2.75, -2.6, .1))
    I.fan(.42, '#58a536', 2, 3, .05, .07).matrix_basis = Matrix.Translation((-.5, -.3, 1.42)) @ Matrix.Rotation(-.3, 4, 'X')
    return None


# ---------- pizza ----------
DOUGH = ('#f7e8c8', '#ecd6aa')


def dust(n, R, z, c='#fdfaf2'):
    b = ball(c, mat(rough=1.), (.035, .035, .015), nu=8, nv=6)
    for i in range(n):
        r, a = R * rng.uniform() ** .6, rng.uniform(0, tau)
        put(dup(b), (1.35 * r * math.cos(a), r * math.sin(a), z), s=rng.uniform(.4, 1.5))


def pizza_1():
    """Mix flour, yeast and water, and let the dough double."""
    set_((0, .1, .75), 8.4, 42)
    board(3.7, 2.4)
    dust(700, 2.35, BZ)
    R, H = 2.0, 1.25
    put(bowl(R, H), (.05, -.25, BZ))
    Group(I.flour()).put(s=.95).put((-3.05, 1.75, BZ))
    only(I.yeast(), 0).put(s=.72).put((3.0, 1.6, BZ))
    flour = lambda s, t, P: mix(mix(*DOUGH, .35 + .4 * noise(P * 2, 1.6, 3)), '#fffaf0', .75 * step(.1, .8, noise(P * 2, 2.4, 9, 4)))
    d = disk(1., flour, mat(rough=.62, sss=.4, rad=(1, .8, .5), sscale=.2, bump=.25, bscale=4), nr=70, nt=150)
    v = np.empty(len(d.data.vertices) * 3)
    d.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)
    q = np.hypot(v[:, 0], v[:, 1])
    lump, pock = noise(v, 1.5, 5, 2), noise(v, 5, 8, 2)
    d.location = (.05, -.25, BZ)

    def go(t):
        g = ease(t, .04, .86)
        edge = .3 + .7 * g  # where the dough meets the bowl, as a share of its height
        P = v * (np.interp(edge, [.08, .34, .8, 1.03], [.46, .74, .92, 1.]) * R * .985)
        P[:, 2] = H * edge + (.2 + .62 * g) * np.maximum(1 - q ** 2.5, 0) ** .6 + (.07 * lump - .03 * g * step(.5, 1., pock)) * (1 - q ** 6)
        d.data.vertices.foreach_set('co', P.ravel())
        d.data.update()
    return go


def base(R=2.35, baked=0.):
    """Pizza dough with a puffy rim."""
    def z(s, t, P):
        puff = .3 + .06 * np.cos(5 * t + 1) + .05 * np.cos(9 * t) + .1 * baked * np.cos(7 * t + 2)
        return BZ + .06 + puff * np.exp(-((s - .91) / .062) ** 2) * (s < .995) + .02 * noise(P, 3, 2)
    def col(s, t, P):
        c = mix(*DOUGH, .4 + .4 * noise(P, 2, 2))
        if baked:
            c = mix(c, '#cf8434', baked * (.95 * step(.8, .92, s) + .3 * noise(P, 2, 4)))
            c = mix(c, '#4a2410', baked * step(.35, .85, noise(P, 3.2, 11, 4)) * step(.84, .92, s) * .9)
        return c
    o = lambda t: R * (1 + .015 * np.cos(3 * t) + .012 * np.cos(5 * t + 1))
    return Group([disk(o, col, mat(rough=.55, sss=.3, rad=(1, .8, .5), sscale=.15, bump=.2, bscale=5), z=z, nr=150, nt=260)])


def red(R=1.95, z=.42, seed=4):
    c = lambda s, t, P: mix(mix('#c4210c', '#e34a20', .5 + .6 * noise(P, 2.6, seed, 4)), '#a81a08', step(.9, 1, s) * .5)
    return disk(lambda t: R * (1 + .025 * np.cos(4 * t) + .02 * np.cos(9 * t + 1)), c, mat(rough=.24, sss=.2, coat=.55),
                z=lambda s, t, P: z + .035 * noise(P, 3, seed, 4) - .06 * step(.94, 1, s), nr=100, nt=200)


def pizza_2():
    """Spread the tomato sauce."""
    set_((.2, 0, .4), 8.4, 48)
    board(3.7, 2.75)
    dust(420, 2.3, BZ)
    base()
    r = red(z=0.)
    m = mat(rough=.2, metal=1.)
    cup = lathe([(0, -.5), (.35, -.45), (.58, -.2), (.62, 0), (.58, 0), (.53, -.2), (.3, -.4), (0, -.45)], '#dfe3e8', m, nv=80)
    l = Group([cup, tube([(.58, 0, -.02), (.95, 0, .5), (2.9, 0, 2.0)], [.06, .07, .1], '#dfe3e8', m, flat=.5), disk(.5, '#c9280f', mat(rough=.15, coat=.7), z=-.16)]).rig()
    def go(t):
        g = ease(t, .02, .82)
        k = .3 + .7 * g
        r.location, r.scale = (0, 0, .42), (k, k, 1)
        a = tau * 2.5 * g + .6
        d = max(k * 1.95 - .55, 0)
        up = ease(t, .84, .96)
        l.location = (d * math.cos(a), d * math.sin(a), .96 + 1.0 * up)
        l.rotation_euler = (0, 0, math.radians(35))
    return go


def cheese_bit(seed, k=.34, melt=0.):
    m = mat(rough=.2, sss=.55, rad=(1, .85, .65), sscale=.15, coat=.6)
    o = lambda t: k * (1 + .14 * np.cos(2 * t + seed) + .1 * np.cos(3 * t + 2 * seed) + .3 * melt)
    c = lambda s, t, P: mix(mix('#fffaf0', '#f6ead0', .5 + .5 * noise(P, 4, seed)), '#d99a4a', melt * step(.35, .9, noise(P, 3.5, seed + 9)) * .75)
    return disk(o, c, m, z=lambda s, t, P: (.15 - .1 * melt) * np.sqrt(1 - s ** 4) + .02 * noise(P, 5, seed), nr=30, nt=60)


TOPS = [(-.2, 1.35), (1.05, .85), (1.35, -.35), (.45, -1.3), (-.8, -1.15), (-1.45, -.15), (-1.05, .85), (.1, .15), (.65, .1), (-.45, -.35)]


PEP = [(-.8, .8), (.45, 1.2), (1.3, .3), (.95, -.9), (-.3, -1.3), (-1.3, -.45), (-.47, -.1)]


def pizza_3():
    """Tear over the mozzarella, then add pepperoni."""
    set_((.1, .1, .5), 8.4, 48)
    board(3.7, 2.75)
    dust(420, 2.3, BZ)
    base()
    red()
    ps = []
    for i, (x, y) in enumerate(TOPS):
        ps.append((_rig(cheese_bit(i, .36)), x, y, .02 + .055 * i, rng.uniform(0, 6)))
    for i, (x, y) in enumerate(PEP):
        ps.append((_rig(I.pepperoni_slice(cup=.03)), x, y, .5 + .05 * i, i * 1.4))
    def go(t):
        for o, x, y, s, a in ps:
            q = (t - s) / .12
            z = (.46 if s < .5 else .56) + 2.6 * (1 - min(max(q, 0), 1) ** 2)
            if q > 1:
                z += .1 * abs(math.sin((q - 1) * 3)) * math.exp(-(q - 1) * 2)
            o.location = (x, y, z)
            o.rotation_euler = (.5 * (1 - min(max(q, 0), 1)), .4 * (1 - min(max(q, 0), 1)), a)
            for c in o.children:
                c.hide_render = q < 0
    return go


def _rig(o): return Group([o]).rig()


def pie(R=2.35, a0=0., a1=tau):
    """Baked pizza, or only the slice between two angles, with solid cut faces."""
    k, whole = R / 2.35, a1 - a0 > 6.28
    nt = max(int((a1 - a0) / tau * 560), 90)
    turn = np.linspace(a0, a1, nt, endpoint=not whole)
    edge = lambda t: R * (1 + .015 * np.cos(3 * t) + .012 * np.cos(5 * t + 1))
    flat = lambda s, t, r: np.stack([s * r * np.cos(t), s * r * np.sin(t), np.zeros_like(s)], -1)

    def rim_z(s, t, P):
        u = np.clip(np.abs(s - .9) / .1, 0, 1)
        puff = .34 * k * (1 + .16 * noise(flat(np.ones_like(t), t, 1.), 1.7, 5))
        return BZ + .02 + puff * np.sqrt(1 - u ** 2.2) * (1 + .05 * noise(P, 3, 2)) + .03 * step(.4, .8, noise(P, 4.4, 11, 3)) * (1 - u ** 2)

    def rim_c(s, t, P):
        top, char = step(.8, .88, s), step(.42, .8, noise(P, 4.4, 11, 3))
        c = mix(mix('#f4d8a0', '#dc9c4a', top), '#b06a28', .75 * step(-.1, .9, noise(P, 2.1, 4)) * top)
        c = mix(c, '#9c581f', .7 * step(.94, 1., s))
        c = mix(c, '#fdf0d6', .3 * step(.2, .8, noise(P, 3.6, 23, 4)))  # flour
        return mix(c, '#3f1f0f', .85 * char * top)

    def melt(s, P):
        m = step(-.5, -.15, noise(P, 1.9, 8, 3)) * (1 - step(.9, .97, s + .03 * noise(P, 3, 5)))
        return m, noise(P, 5., 12, 3)

    def top_z(s, t, P):
        m, b = melt(s, P)
        return .395 + .08 * m + .03 * noise(P, 3.4, 6, 3) + .018 * noise(P, 10, 14, 2) * m + .03 * step(.3, .7, b) * m - .08 * step(.95, 1, s)

    def top_c(s, t, P):
        m, b = melt(s, P)
        c = mix(mix('#fdf1c6', '#f4cb70', .5 + .6 * noise(P, 2.6, 2, 3)), '#e59a3a', .7 * (1 - step(.5, 1., m)))
        c = mix(mix(c, '#cd7f30', .8 * step(.28, .62, b)), '#7d3c14', .75 * step(.6, .95, b))
        return mix(mix('#b01d09', '#dc4519', .5 + .5 * noise(P, 3, 4)), c, m)

    g = Group()
    for lo, hi, n, wide, z, c, m in ((.78, 1., 70, 1., rim_z, rim_c, mat(rough=.6, sss=.25, rad=(1, .7, .4), sscale=.12, bump=.45, bscale=9)),
                                     (0., 1., 190, .845, top_z, top_c, mat(rough=.24, sss=.3, rad=(1, .7, .4), sscale=.1, coat=.5, bump=.18, bscale=8))):
        S, T = np.meshgrid(np.linspace(lo, hi, n), turn, indexing='ij')
        P = flat(S, T, edge(T) * wide)
        col = c(S, T, P)
        P = P.copy()
        P[..., 2] = z(S, T, P * [1, 1, 0])
        g.append(grid(P, col, m, cv=whole))
    if not whole:
        for a in (a0, a1):
            S, H = np.meshgrid(np.linspace(0, 1, 170), np.linspace(0, 1, 26), indexing='ij')
            T = np.full_like(S, a)
            P = flat(S, T, edge(T))
            in_ = S < .815
            hi = np.where(S > .79, rim_z(S, T, P), 0)
            hi = np.maximum(hi, np.where(S < .84, top_z(np.minimum(S / .845, 1), T, P), 0))
            P[..., 2] = BZ + .004 + (hi - BZ - .006) * H
            c = mix(mix('#fbecc8', '#ecd09a', .5 + .5 * noise(P, 6, 31)), '#b98b52', .8 * step(.35, .7, noise(P * [1, 1, 1.5], 8, 8, 2)))
            c = mix(c, '#b8752f', 1 - step(.03, .12, H))
            c = np.where((in_ & (H > .5))[..., None], C('#c2270d'), np.where((~in_ & (H > .93))[..., None], C('#c07f35'), c))
            c = np.where((in_ & (H > .68))[..., None], C('#fbe5a6'), c)
            g.append(grid(P, c, mat(rough=.65, sss=.2, rad=(1, .7, .4), sscale=.08)))
    for i, (x, y) in enumerate(PEP):
        if whole or (math.atan2(y, x) - a0) % tau < a1 - a0:
            g.append(put(I.pepperoni_slice(.43 * k, .09, .03, .8), (x * k, y * k, .52), (rng.uniform(-3, 3), rng.uniform(-3, 3), 77 * i)))
    return g


def fire():
    """Glows, and fades out towards its outline."""
    m = bpy.data.materials.new('fire')
    m.use_nodes = True
    n = m.node_tree
    n.nodes.clear()
    out, both_, clear, glow, col, face, soft = (n.nodes.new('ShaderNode' + x) for x in (
        'OutputMaterial', 'MixShader', 'BsdfTransparent', 'Emission', 'Attribute', 'LayerWeight', 'MapRange'))
    col.attribute_name = 'Col'
    glow.inputs['Strength'].default_value = 1.15
    face.inputs['Blend'].default_value = .5
    for x, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (.25, .95, .85, 0.)):
        soft.inputs[x].default_value = v
    n.links.new(col.outputs['Color'], glow.inputs['Color'])
    n.links.new(face.outputs['Facing'], soft.inputs['Value'])
    n.links.new(soft.outputs['Result'], both_.inputs[0])
    n.links.new(clear.outputs[0], both_.inputs[1])
    n.links.new(glow.outputs[0], both_.inputs[2])
    n.links.new(both_.outputs[0], out.inputs[0])
    return m


def flames(spots):
    """Tongues of fire (x, y, height, width) that sway as they rise."""
    th, s = np.meshgrid(np.linspace(0, tau, 22, endpoint=False), np.linspace(0, 1, 34), indexing='ij')
    c = mix(mix('#ffd23c', '#ff9a10', step(.1, .5, s)), '#ee3a06', step(.45, 1., s))
    m = fire()
    fl = [(grid(np.stack([np.cos(th), np.sin(th), s], -1), c, m, cu=True), *spot, rng.uniform(0, tau), int(rng.integers(1, 4))) for spot in spots]
    def go(t):
        for o, x, y, h, w, p, n in fl:
            q = p - tau * n * t
            r = w * np.sin(pi * (.28 + .72 * s)) * (1 + .14 * np.sin(8 * s + q))
            sway = w * 1.3 * s ** 1.5 * np.sin(5 * s + q)
            P = np.stack([x + sway + r * np.cos(th), y + .6 * r * np.sin(th), .05 + h * (1 + .15 * math.sin(q * 1. + 2)) * s], -1)
            o.data.vertices.foreach_set('co', P.ravel())
            o.data.update()
    return go


def pizza_4():
    """Bake as hot as the oven goes."""
    bpy.data.objects.remove(set_((0, .5, 1.12), 7.9, 21))
    bpy.context.scene.cycles.transparent_max_bounces = 64  # flames overlap a lot
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        o.data.energy *= .16
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .1
    # brick floor and vault, with mortar behind the gaps
    m = mat(rough=.85, bump=.6, bscale=5)
    for i in range(-4, 5):
        for j in range(-4, 5):
            put(box(.58, .58, .1, ('#a56a48', '#96593a', '#b27a55')[(i * 3 + j) % 3], m, .05, .01, 3, 0, 10), (i * 1.2, j * 1.2, .1))
    a, y = np.meshgrid(np.linspace(0, pi, 60), [-.5, 4.4], indexing='ij')
    grid(np.stack([4.15 * np.cos(a), y, .1 + 3.65 * np.sin(a)], -1), '#6b3a28', mat(rough=.95))
    for j in range(1, 5):
        for k in range(15):
            a = pi * (k + .5) / 15
            c = ('#a4553a', '#8f4329', '#b5674a')[(k * 2 + j) % 3]
            o = box(.42, .55, .34, c, m, .07, .015, 3, k, 10)
            o.matrix_basis = Matrix.Translation((4.1 * math.cos(a), j * 1.14 - 1.2, .1 + 3.6 * math.sin(a))) @ Matrix.Rotation(pi / 2 - a, 4, 'Y')
    mesh([(-5, 4.4, 0), (5, 4.4, 0), (5, 4.4, 5), (-5, 4.4, 5)], [(0, 1, 2, 3)], '#4a2114', mat(rough=.9))
    pie(2.1).put((0, .55, -.1))
    for x, y, z, a in ((-2.55, 3.0, .43, 14), (-1.5, 3.25, .43, -10), (-2.1, 3.2, .8, 4), (2.2, 3.15, .43, 9), (2.95, 2.9, .43, -22), (2.5, 3.15, .8, -6), (.35, 3.05, .43, 3)):
        put(tube([(-.85, 0, 0), (0, .05, 0), (.85, 0, 0)], .23, lambda t, a, P: mix('#22100b', '#ff5a10', step(.35, 1., noise(P * [1, 2, 2], 4, 3))), mat(rough=.9, emit=.9)), (x, y, z), (0, 0, a))
    roof = lambda x: 3.2 * math.sqrt(1 - (x / 3.75) ** 2)
    f = flames([(x, y + rng.normal() * .08, min(h * rng.uniform(.75, 1.2), roof(x) - .1), w * rng.uniform(.85, 1.2))
                for y, h, w, n in ((4.0, 2.1, .36, 15), (3.7, 1.55, .32, 14), (3.45, 1., .26, 12))
                for x in np.linspace(-3.05, 3.05, n) + rng.normal(size=n) * .07])
    gl = [light((sx * 2.4, 2.6, 1.5), 1.4, 170, (1, .56, .25), (0, .4, .5)) for sx in (-1, 1)]
    light((0, -4.2, 4.6), 2.6, 330, (1, .9, .78), (0, .3, .4))
    def go(t):
        f(t)
        for i, l in enumerate(gl):
            l.data.energy = 170 * (1 + .14 * math.sin(tau * 3 * t + i * 2) + .08 * math.sin(tau * 5 * t + i))
    return go


def pizza_5():
    set_((.15, -.1, .3), 8.6, 50)
    board(3.7, 2.75)
    a0, a1, off = math.radians(-62), math.radians(-14), .62
    mid = np.array([math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0]) * off
    pie(a0=a1, a1=a0 + tau)
    pie(a0=a0, a1=a1).put(mid)
    # cheese that still holds on to the slice
    for a, rs in ((a0, (.75, 1.1, 1.62)), (a1, (.6, 1.2, 1.5))):
        for r in rs:
            p, e = np.array([r * math.cos(a), r * math.sin(a), .44]), mid * .2
            sag = [0, 0, rng.uniform(.03, .1)]
            tube([p - e, p, p + mid * .5 - sag, p + mid, p + mid + e], lambda t: .013 + .02 * np.abs(2 * t - 1) ** 2.5, '#fbe6a8', mat(rough=.2, sss=.3, coat=.5), nv=12, n=50, flat=.7)
    leaves = [put(leaf(.12, .05, c, cup=.3, bend=.15, tip=1.)) for c in ('#5f6d2c', '#7a8438', '#4d5a24')]
    for i in range(120):
        r, a = 1.85 * math.sqrt(rng.uniform()), rng.uniform(0, tau)
        x, y = r * math.cos(a), r * math.sin(a)
        if min(abs(r * math.sin(a - a0)), abs(r * math.sin(a - a1))) < .1:
            continue
        d = min(math.hypot(x - u, y - v) for u, v in PEP)
        at = np.array([x, y, .5 if d > .43 else .56 + .09 * (d / .43) ** 3]) + mid * ((a - a0) % tau < a1 - a0)
        put(dup(leaves[i % 3]), at, (rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(0, 360)), rng.uniform(.8, 1.15))
    for o in leaves:
        o.location = (0, 0, -9)
    return None


NAMES = [f'{d}_{i}' for d in ('shakshuka', 'guacamole', 'pizza') for i in range(1, 6)]
