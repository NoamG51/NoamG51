"""Dishes 4 to 10: four recipe loops and a finished dish each, made the same way as the first three in scenes.py."""
from styles import *

SHAPE = (4, 3)
POSTER = {'spaghetti_bolognese_4': .5, 'butter_chicken_3': .2, 'chocolate_chip_cookies_4': .8, 'fried_rice_4': .45, 'shepherds_pie_4': .85, 'ratatouille_2': .4}
FRAMES = {'chocolate_chip_cookies_4': 32, 'shepherds_pie_4': 28, 'fried_rice_4': 24, 'ratatouille_2': 24, 'spaghetti_bolognese_4': 24}  # the rest loop in 20
CUT = {'chocolate-chip-cookies-4', 'shepherds-pie-4'}
STEAM = {'spaghetti-bolognese-2': .14, 'spaghetti-bolognese-3': .24, 'spaghetti-bolognese-4': .16, 'butter-chicken-4': .24, 'ratatouille-3': .14, 'ratatouille-4': .3,
         'fried-rice-1': .4, 'fried-rice-3': .16, 'shepherds-pie-1': .14, 'shepherds-pie-2': .14, 'shepherds-pie-3': .24,
         'spaghetti-bolognese-5': .2, 'butter-chicken-5': .22, 'fried-rice-5': .22, 'shepherds-pie-5': .2}

CARROT = ('#ee7a18', '#e0670e', '#f58d2c')
MEAT = ('#7a4128', '#8f5234', '#66331f', '#a06343')
GARLIC = ('#fbf3da', '#f3e6c0')
CHOC = ('#4a2412', '#5a2d18', '#3c1c0e')
VEG = {'eggplant': ('#3b1144', '#efe6c4'), 'zucchini': ('#35742a', '#e9ecb6'), 'pepper': ('#cf1d10', '#dd3a20')}


# ---------- shared parts ----------
def fused(objs):
    """Several shapes as one object, so that a pile can copy it."""
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    return objs[0]


def cube(kind, k=.2, seed=0, fried=0.):
    """A chunk of a vegetable with its skin on one side."""
    skin, flesh = VEG[kind]
    side = lambda P: np.maximum(P[..., 2] / .62, P[..., 0] if seed % 2 or fried else 0) / k
    c = lambda P: mix(mix(flesh, skin, step(.55, .72, side(P))), '#b8691c', fried * step(-.1, .8, noise(P, 1.1 / k, seed)))
    return box(k, k * .92, k * .62, c, mat(rough=.24, sss=.3, coat=.5), k * .35, k * .12, 4, seed, 12)


def cubes(k=.2, fried=0., kinds=('eggplant', 'zucchini', 'pepper')):
    return [cube(n, k, 2 * i + j, fried) for i, n in enumerate(kinds) for j in (0, 1)]


def crumbles(cols=MEAT, k=.15):
    """Browned mince: clumps of short, crooked strands."""
    m = mat(rough=.5, sss=.12, coat=.25, bump=.7, bscale=24)
    out = []
    for i in range(6):
        g = []
        for j in range(4 + i % 2):
            a, d = rng.uniform(0, tau), rng.uniform(-.4, .4, 3) * [k * 1.5, k * 1.5, k * .8]
            L, w = k * rng.uniform(.5, .85), k * rng.uniform(-.25, .25)
            u, v = np.array([math.cos(a), math.sin(a), rng.uniform(-.3, .3)]), np.array([-math.sin(a), math.cos(a), 0])
            c = lambda t, b, P, c=cols[(i + j) % len(cols)], q=i + 5 * j: mix(mix(c, '#c08a5c', .55 * step(.3, .9, noise(P, 1.2 / k, q, 3))), '#3a1a0e', .7 * step(.15, .9, noise(P, .9 / k, q + 9, 3)))
            g.append(tube([d - u * L, d + v * w, d + u * L], [k * .2, k * .33, k * .3, k * .18], c, m, nv=9, n=12))
        out.append(fused(g))
    return out


def peas(k=.12):
    return [ball(c, mat(rough=.25, coat=.6, sss=.3), (k, k, k), .01, nu=18, nv=12) for c in ('#5fae2c', '#74bf3c')]


def grains(k=.1, cols=('#fbf7ea', '#f6edd4')):
    return [ball(c, mat(rough=.35, sss=.4), (k, k * .34, k * .34), nu=12, nv=8) for c in cols]


def parsley_bits(n, R, z, L=.2, floor=None):
    return pile([I.fan(L, c, i, 5, .1) for i, c in enumerate(('#2d7d26', '#3a8f2c', '#256c20'))], R, n, .03, z, .1, tilt=22, floor=floor)


def copies(objs, n):
    """n of each. The ones to copy go away."""
    out = [dup(o) for o in objs for _ in range(n)]
    for o in objs:
        bpy.data.objects.remove(o)
    return out


def surface(R, z, cols, amp=.06, f=2.2, seed=3, dome=0., m=None, streak=None):
    """The top of whatever fills a pan or a bowl: cols are dark, light."""
    def c(s, t, P):
        k = mix(*cols, .5 + .55 * noise(P, f, seed, 4))
        return mix(k, streak, .5 * step(.35, .9, noise(P, .6 * f, seed + 5))) if streak else k
    return disk(R, c, m or mat(rough=.17, sss=.25, coat=.8), z=lambda s, t, P: z + dome * (1 - s ** 2) + amp * noise(P, f, seed, 4) + .05 * step(.93, 1, s), nr=120, nt=220)


def drape(xy, over, r, low):
    """Lift a line in the plane over round things of radius r."""
    at = [o.matrix_basis.translation for o in over]
    z = [max([low] + [p.z + .75 * math.sqrt(r * r - d) for p in at if (d := (p.x - x) ** 2 + (p.y - y) ** 2) < r * r]) for x, y in xy]
    z = np.convolve(np.pad(z, 2, 'edge'), [.15, .2, .3, .2, .15], 'valid')
    return np.column_stack([xy, z])


def stir(bits, tool, at=(-.1, 0), r=(1., .85), z=.68, lean=38, turn=10, push=.22, lift=.13, reach=.5):
    """Move a tool round a pan. What it passes is pushed along and rides up."""
    base = [(o, o.matrix_basis.translation.copy(), rng.uniform(0, tau)) for o in bits]
    def go(t):
        a = tau * t
        x, y = at[0] + r[0] * math.cos(a), at[1] + r[1] * math.sin(a)
        tool.location = (x, y, z)
        tool.rotation_euler = (0, 0, math.radians(lean + turn * math.sin(a)))
        for o, p, ph in base:
            k = math.exp(-((p.x - x) ** 2 + (p.y - y) ** 2) / reach)
            o.location = (p.x - push * math.sin(a) * k, p.y + push * math.cos(a) * k, p.z + lift * k + .015 * math.sin(2 * a + ph))
    return go


def toss(bits, H=1.5, a=.2, b=.72, spin=1.):
    """Bits that leave the pan together and land where they came from."""
    base = [(o, o.matrix_basis.translation.copy(), rng.uniform(.35, 1.) ** 1.3, rng.uniform(-.05, .05), rng.uniform(0, tau)) for o in bits]
    def go(t):
        for o, p, k, d, ph in base:
            u = min(max((t - a - d) / (b - a), 0), 1)
            h = 4 * u * (1 - u) * k * (1.15 - .12 * p.x)  # the far side of the pan flips higher
            g = h * min(1, H / 1.5)
            o.location = (p.x * (1 - .16 * g) - .5 * g, p.y * (1 - .16 * g) + .3 * g, p.z + H * h)
            o.delta_rotation_euler = (tau * spin * u, 0, tau * spin * u * math.cos(ph))
    return go


def stirrer(s=1.35, tilt=-33):
    return wooden_spoon().put(s=s).put(rot=(0, tilt, 0)).rig()


def big_spoon(L=3.6, s=1.25, tilt=-33):
    return I.spoon(L=L).put(s=s).put(rot=(0, tilt, 0)).rig()


def coin(R, skin, face, th=.07):
    """A round slice, standing up and facing +x."""
    f = lambda s, t, P: mix(face(s, t, P) if callable(face) else np.broadcast_to(C(face), P.shape), skin, step(.93, .96, s))
    g = Group([disk(R, f, I.FLESH(), z=th, nr=30, nt=70), disk(R, f, I.FLESH(), z=-th, nr=30, nt=70), lathe([(R, th), (R * 1.02, 0), (R, -th)], skin, mat(rough=.3), nv=8)])
    return g.put(rot=(0, 90, 0))


def cut_up(whole, slices):
    """Lie what's being cut across the knife: the rest behind it, slices in front."""
    g = Group([whole])
    for i, s in enumerate(slices):
        g.append(s.put(rot=(0, 34 - 6 * i, 0)).put((-.45 - .3 * (len(slices) - 1 - i), 0, 0)))
    return g.put(rot=(0, 0, 132)).put((.1, .25, BZ))


CORE = lambda a, b, r=.45: (lambda s, t, P: mix(a, b, step(r - .05, r + .05, s) + .15 * noise(P, 6, 3)))


def carrot_cut(R=.42, n=5):
    c = lambda t, a, P: mix('#ee7a18', '#c9560c', .7 * step(.3, 1, noise(np.stack([t * 30, a * .3, a * 0], -1), 1., 3)))
    rest = Group([tube([(0, 0, R), (1.2, 0, R), (2.35, 0, R)], [R, R * 1.06, R * 1.02], c, mat(rough=.4, sss=.2, coat=.2), nv=36, n=60)])
    return cut_up(rest, [coin(R * (.82 + .035 * i), '#e06a10', CORE('#f7a23c', '#ee7a18')).put((0, 0, R * .84)) for i in range(n)])


def bulb_half(R=.9):
    """Half an onion, flat side down."""
    peeled = lambda s, t, P: mix('#fbf6df', '#cdd79a', .5 * step(.1, .9, noise(P * [6, .5, .5], 1.6, 3)) + .25 * s)
    return half(1., .88, peeled, '#fbf6df', I.FLESH(), I.FLESH()).put(rot=(180, 0, 0), s=R)


def onion_cut():
    g = Group()
    for i in range(5):
        g.append(half_slice(.92 - .045 * (4 - i)).put(rot=(0, 26 - 5 * i, 0)).put((-1.62 + .27 * i, 0, 0)))
    g.append(bulb_half(.95).put((.95, 0, .02)))
    return g.put(rot=(0, 0, 132)).put((.1, .25, BZ))


KNIFE = dict(loc=(1.32, 1.55), ang=42)


def cloves(*at):
    return [ground(put(I.clove(.4), rot=(0, 80, a)), BZ).put((x, y, 0)) for x, y, a in at]


def heap_of(objs, n, at, R=.8, h=.32, size=.16):
    return pile(objs, R, n, h, BZ + .5 * size, size).put((*at, 0))


# ---------- spaghetti bolognese ----------
def spaghetti_bolognese_1():
    """Chop the onion and carrot as small as you can."""
    set_((0, -.1, .3), 8.6)
    board()
    carrot_cut()
    heap_of(dice(ONION, .1), 62, (2.4, .85), .8, .32, .13)
    heap_of(dice(CARROT, .1, .9), 58, (-2.55, .75), .75, .3, .13)
    bulb_half(.78).put(rot=(-128, 0, 24)).put((2.65, -1.05, BZ + .62))
    return chopping(knife(), **KNIFE)


def fat(col='#8a5a1c', z=.15):
    return disk(2.4, col, mat(rough=.08, coat=1.), z=z)


def spaghetti_bolognese_2():
    """Brown the beef with the vegetables."""
    set_((.15, 0, .3), 8.4, 50)
    pan()
    fat()
    bits = pile(crumbles(('#7a4128', '#8f5234', '#b0604a', '#a8553f'), .2), 2.25, 125, .3, .28, .22)
    bits += pile(dice(ONION + ('#f2e2ae',), .11), 2.25, 62, .3, .36, .16, tilt=40)
    bits += pile(dice(CARROT, .11, .9), 2.2, 50, .3, .38, .16, tilt=40)
    return stir(bits, spatula().put(rot=(0, 8, 0)).rig(), z=.74)


def ragu(z=.42, chunks=150):
    g = Group([surface(2.42, z, ('#8f200c', '#c23a16'), streak='#d9661c')])
    g += pile(crumbles(k=.14), 2.3, chunks, .05, z + .02, .12)
    return g


def spaghetti_bolognese_3():
    """Let the sauce bubble low until it's thick."""
    set_((.15, .1, .4), 8.4, 48)
    pan()
    bits = ragu()[1:]
    bits += pile(dice(CARROT, .09), 2.25, 22, .03, .47, .1, tilt=30)
    s = stirrer()
    return both(bubbles(n=42, z=.45, c='#b02c10'), stir(bits, s, at=(-.35, -.15), r=(.7, .6), z=.5, turn=8, push=.16, lift=.05))


def strands(n, R, z, dome=.4, m=None, red=.5):
    """Cooked spaghetti: loose coils, each strand its own curl. Returns (object, its points) pairs."""
    m = m or mat(rough=.28, sss=.25, coat=.4)
    out = []
    for i in range(n):
        r, a = .62 * R * math.sqrt(rng.uniform()), rng.uniform(0, tau)
        cx, cy, k = r * math.cos(a), r * math.sin(a), rng.uniform(.3, .62) * R
        a0, w, d = rng.uniform(0, tau), rng.uniform(2.6, 4.6), 1 - 2 * (i % 2)
        lift, p = rng.uniform(0, .26), []
        for u in np.linspace(0, 1, 11):
            q = a0 + d * w * u
            x, y = cx + k * (1 - .2 * u) * math.cos(q), cy + k * (1 - .2 * u) * math.sin(q)
            e = math.hypot(x, y) / R
            if e > .97:
                x, y, e = x * .97 / e, y * .97 / e, .97
            p.append((x, y, z + dome * (1 - e * e) + lift + .05 * math.sin(5 * q + i)))
        sauce_ = lambda t, b, P, i=i: mix(('#f3cd6c', '#ecc05a', '#f7d680')[i % 3], '#d2571c', red * step(-.1, .8, noise(P, 1.5, 7, 3)))
        o = tube(p, .058, sauce_, m, nv=8, n=54)
        v = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get('co', v)
        out.append((o, v.reshape(-1, 3)))
    return out


def tongs():
    m = steel()
    g = Group()
    for s in (-1, 1):
        g.append(tube([(0, s * .2, 0), (0, s * .34, .5), (0, s * .42, 1.8), (0, s * .12, 3.9)], [.07, .1, .11, .1], STEEL, m, flat=.5))
        g.append(put(box(.17, .06, .26, STEEL, m, .05, n=12), (0, s * .22, .12)))
    return g


def spaghetti_bolognese_4():
    """Toss in the spaghetti."""
    set_((.15, .1, 1.15), 8.8, 36)
    pan()
    surface(2.42, .36, ('#8f200c', '#c23a16'))
    strands(125, 2.2, .4, .4)
    dome = lambda r: .4 * (1 - (r / 2.2) ** 2)
    pile(crumbles(k=.13), 2.0, 60, .1, .72, .12, floor=dome)
    pile([box(.13, .05, .02, '#fdf3cf', mat(rough=.6, sss=.3), .015, n=6)], 1.9, 46, .08, .82, .08, floor=dome)
    # what the tongs hold: strands that leave the pan, meet, and hang down the other side
    H, lifted, m = 2.2, Group(), mat(rough=.28, sss=.25, coat=.4)
    for i in range(44):
        a, b = i * 2.39996, i * 2.39996 + rng.uniform(2, 4.2)
        r, q, w, h = rng.uniform(.45, 1.0), rng.uniform(.45, 1.0), rng.uniform(.03, .2), H * rng.uniform(.88, 1.04)
        side = lambda a, r: [(k * math.cos(a + d), k * math.sin(a + d), z * h) for k, d, z in ((r * 1.25, .5, -.04), (r, .15, .02), (.62 * r, 0, .2), (.3 * r + .4 * w, 0, .52), (w, 0, .86))]
        c = lambda t, b_, P, i=i: mix(('#f3cd6c', '#ecc05a', '#f7d680')[i % 3], '#d2571c', .5 * step(-.1, .8, noise(P, 1.5, 7, 3)))
        lifted.append(tube(side(a, r) + [(0, 0, h)] + side(b, q)[::-1], .058, c, m, nv=8, n=70))
    lifted = lifted.rig()
    k = tongs().put(rot=(0, 24, 30)).rig()
    def go(t):
        up = .25 + .75 * wave(t) ** .8
        q = .12 * math.sin(tau * t)
        lifted.location = (-.1, .05, .68)
        lifted.scale = (1, 1, up)
        lifted.rotation_euler = (0, 0, q)
        k.location = (-.1, .05, .56 + .93 * H * up)
        k.rotation_euler = (0, 0, q)
    return go


def spaghetti_bolognese_5():
    set_((0, -.05, .4), 7.6, 48)
    bowl(2.75, .5)
    strands(150, 1.95, .3, .55, red=.22)
    top = lambda s, t, P: .98 + .4 * (1 - s ** 2) + .07 * noise(P, 4, 3, 4) - .12 * step(.85, 1, s)
    disk(lambda t: 1.32 * (1 + .1 * np.cos(3 * t + 1) + .07 * np.cos(5 * t)), lambda s, t, P: mix('#8f200c', '#bd3a16', .5 + .6 * noise(P, 3, 2, 4)), mat(rough=.22, sss=.2, coat=.7), z=top, nr=90, nt=160)
    pile(crumbles(k=.14), 1.3, 110, .16, 1.04, .12, floor=lambda r: .38 * (1 - (r / 1.35) ** 2))
    pile(dice(CARROT, .07), 1.0, 9, .03, 1.14, .1, floor=lambda r: .36 * (1 - (r / 1.2) ** 2))
    pile([box(.13, .045, .018, '#fff6d6', mat(rough=.6, sss=.3), .015, n=6)], .9, 46, .1, 1.26, .08, floor=lambda r: .34 * (1 - (r / 1.2) ** 2))
    m = mat(rough=.24, sss=.25, rad=(.4, 1, .2), sscale=.06, coat=.45)
    for i, (a, L) in enumerate(((20, .62), (150, .56), (265, .42))):
        put(leaf(L, .4 * L, ('#2f8026', '#3a8f2c', '#54a638')[i], '#a9d374', cup=-.32, bend=.2, broad=.6, quilt=.1, nveins=4, m=m), (.0, .05, 1.76), (0, -4, a))
    return None


# ---------- butter chicken ----------
def morsels(cols, k=.3, char=0., n=4):
    m = mat(rough=.36, sss=.3, coat=.45, bump=.35, bscale=9)
    c = lambda P, i: mix(mix(cols[0], cols[1], .5 + .6 * noise(P, 3, i, 3)), '#3a1608', char * step(.25, .8, noise(P, 3.4, i + 9, 3)))
    return [box(k * (1 + .12 * (i % 3)), k * .8, k * .62, lambda P, i=i: c(P, i), m, k * .42, k * .16, 4, i, 14) for i in range(n)]


def butter_chicken_1():
    """Stir the chicken with yogurt, garlic and spices."""
    set_((.2, .1, .8), 7.6, 46)
    bowl(2.25, 1.25)
    def c(s, t, P):
        r = np.hypot(P[..., 0], P[..., 1])
        swirl = step(.1, .95, np.sin(3 * t + 3.2 * r) * .7 + .5 * noise(P, 2, 4))
        return mix(mix('#fbeed8', '#f2c894', .5 + .5 * noise(P, 2, 2)), '#d9661c', .95 * swirl)
    disk(2.05, c, mat(rough=.25, sss=.4, coat=.5), z=lambda s, t, P: .95 + .16 * (1 - s ** 2) + .07 * noise(P, 2.4, 3, 4), nr=120, nt=240)
    bits = pile(morsels(('#f2b27c', '#e88a4a'), .3), 1.65, 19, .16, 1.06, .28, tilt=35)
    bits += pile(dice(GARLIC, .07), 1.85, 26, .05, 1.2, .1, tilt=40)
    g = [ball('#a8481a', mat(rough=.9), (.03, .03, .03), nu=6, nv=5)]
    bits += pile(g, 1.9, 110, .08, 1.14, .05)
    return stir(bits, big_spoon(), at=(-.3, -.15), r=(.75, .65), z=1.22, lift=.1, reach=.55)


def butter_chicken_2():
    """Char it on skewers over the coals."""
    set_((0, 0, 1.0), 8.2, 48)
    f = coals()
    sk = []
    tikka = morsels(('#e0691c', '#c24e12'), .36, .9, 6)
    for i, y in enumerate((-1.25, -.05, 1.15)):
        g = Group([tube([(-2.75, 0, 0), (3.55, 0, 0)], .045, STEEL, steel(), n=8), put(ball(STEEL, steel(), (.16, .16, .05)), (3.6, 0, 0))])
        for j in range(6 - (i != 1)):
            o = dup(tikka[(2 * i + j) % 6])
            g.append(put(o, (-1.9 + .74 * j + .3 * (i != 1), 0, 0), (rng.uniform(-25, 25), rng.uniform(-8, 8), rng.uniform(-10, 10))))
        sk.append((g.rig(), y, i))
    for o in tikka:
        bpy.data.objects.remove(o)
    def go(t):
        f(t)
        for r, y, i in sk:
            r.location = (0, y, 1.82)
            r.rotation_euler = (math.radians(24 * math.sin(tau * t + 1.9 * i)), 0, math.radians(-7 + 2 * i))
    return go


def butter_chicken_3():
    """Melt the butter with garlic and spices."""
    set_((.15, 0, .3), 8.4, 50)
    pan()
    w = water(2.42, .22, ('#d9940f', '#f6c437'), .035, .45, .74)
    foam = bubbles(R=2.2, z=.24, n=150, c='#fdeeb4')
    m = mat(rough=.2, sss=.5, rad=(1, .7, .3), sscale=.15, coat=.4)
    pats = []
    for i, (x, y, k) in enumerate(((-1.05, .75, .42), (-.75, -1.05, .36), (1.15, .8, .33))):
        g = Group([put(box(k, k * .85, .16, '#fbdc68', m, .1, .02, 3, i), (0, 0, .14)),
                   disk(lambda t, k=k, i=i: 1.55 * k * (1 + .1 * np.cos(3 * t + i)), '#fbe382', mat(rough=.06, sss=.3, coat=1.), z=lambda s, t, P: .1 * np.sqrt(1 - s ** 4), nr=20, nt=60)])
        pats.append((g.rig(), x, y, i))
    bits = pile(dice(('#f3dfa0', '#ecc878', '#dba94e'), .07, .6), 2.1, 85, .04, .27, .1, tilt=30)
    bits += pile([ball(c, mat(rough=.85), (.035, .035, .03), nu=6, nv=5) for c in ('#b2430f', '#c9641a', '#8a4a12')], 2.1, 190, .03, .27, .05)
    s = stir(bits, spatula().put(rot=(0, 6, 0)).rig(), at=(.1, -.1), r=(.75, .7), z=.36, push=.3, lift=.03, reach=.7)
    def go(t):
        both(w, foam, s)(t)
        for r, x, y, i in pats:
            a = tau * t + 2 * i
            r.location = (x + .13 * math.cos(a), y + .1 * math.sin(a), .2)
            r.rotation_euler = (0, 0, i + .25 * math.sin(a))
    return go


GRAVY = ('#d4590f', '#f08a28')


def cream_swirl(turns, R, z, w=.05):
    a = np.linspace(.6, turns * tau, 90)
    r = R * a / a[-1]
    return tube(np.stack([r * np.cos(a), r * np.sin(a), z + 0 * a], -1), lambda t: w * (.5 + .7 * np.sin(pi * np.clip(t, .04, .97))), '#fff8ea', mat(rough=.15, sss=.5, coat=.6), nv=12, n=240, flat=.4)


def butter_chicken_4():
    """Pour in the cream and let it bubble."""
    set_((.05, .2, .75), 8.4, 44)
    pan()
    surface(2.42, .42, GRAVY, streak='#f7a848')
    b = bubbles(n=34, z=.45, c='#ec7c1c', avoid=[(-.35, .15, 1.0)])
    ch = pile(morsels(('#d9691e', '#b84e14'), .29, .6), 2.0, 17, .03, .5, .25, tilt=25)
    for o in ch:  # room for the cream
        p = o.matrix_basis.translation
        d = math.hypot(p.x + .35, p.y - .15)
        if d < 1.05:
            p.x, p.y = -.35 + (p.x + .35) / d * (1.05 + .25 * d), .15 + (p.y - .15) / d * (1.05 + .25 * d)
            o.matrix_basis.translation = p
    sw = Group([cream_swirl(2.6, .85, .5, .075)]).rig()
    jug = I.cream()[0].put(rot=(0, 0, -25), s=.62).rig()
    fall_ = tube([(0, 0, 1.), (.0, 0, .5), (0, 0, 0)], lambda t: .1 - .045 * t, '#fffaf0', mat(rough=.12, sss=.5, coat=.6), nv=14, n=40)
    v = np.empty(len(fall_.data.vertices) * 3)
    fall_.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)
    def go(t):
        b(t)
        a = tau * t
        sw.location, sw.rotation_euler = (-.35, .15, 0), (0, 0, -a)
        jug.location = (1.35, .25, 2.45 + .03 * math.sin(a))
        jug.rotation_euler = (0, math.radians(-58 + 2 * math.sin(a)), 0)
        P = v.copy()
        z = P[:, 2].copy()
        P[:, 0] += -.35 + .47 * z ** 2 + .02 * np.sin(9 * z + 2 * a)
        P[:, 1] += .15 + .1 * z ** 2 + .02 * np.cos(7 * z + 2 * a)
        P[:, 2] = .46 + z * (2.06 + .03 * math.sin(a))
        fall_.data.vertices.foreach_set('co', P.ravel())
        fall_.data.update()
    return go


def naan(i):
    """A teardrop with blisters, charred where they touched the oven."""
    edge = lambda t: 1.35 * (1 + .3 * np.exp(-(np.angle(np.exp(1j * (t - .2))) / .55) ** 2) + .03 * np.cos(5 * t + i)) * (1 - .32 * np.sin(t) ** 2)
    blister = lambda P: step(.2, .75, noise(P, 2.7, 4 + i, 2))
    def c(s, t, P):
        k = mix(mix('#f8e4b8', '#ecc684', .5 + .6 * noise(P, 2.4, 2 + i, 4)), '#d79a4c', .75 * step(.8, 1, s))
        k = mix(k, '#c07a34', .6 * blister(P))
        return mix(k, '#4a2411', .95 * step(.42, .72, noise(P, 4.2, 4 + i, 2) + .15 * noise(P, 11, 3)))
    return disk(edge, c, mat(rough=.6, sss=.15, coat=.12, bump=.3, bscale=10), z=lambda s, t, P: .13 * (1 - s ** 9) + .09 * blister(P) * (1 - s ** 4) + .05 * step(.7, .93, s) * (1 - s ** 12), nr=110, nt=220)


def butter_chicken_5():
    set_((-.15, -.25, .5), 7.6, 48)
    copper = mat(rough=.25, metal=1.)
    bowl(2.0, 1.0, '#c06f30', '#96521f', copper).location = (.45, .15, 0)
    top = Group([surface(1.86, .82, GRAVY, streak='#f7a848')])
    top += pile(morsels(('#cf6119', '#ab4711'), .29, .7), 1.6, 13, .05, .92, .3, tilt=30)
    a = np.linspace(.4, 2.2 * tau, 80)  # cream, over whatever is there
    xy = np.stack([(.25 + .95 * a / a[-1]) * np.cos(a), (.25 + .95 * a / a[-1]) * np.sin(a)], -1)
    top.append(tube(drape(xy, top[1:], .28, .87), lambda t: .055 * (.5 + .7 * np.sin(pi * np.clip(t, .04, .97))), '#fff8ea', mat(rough=.15, sss=.5, coat=.6), nv=12, n=240, flat=.6))
    top += pile([cilantro_bit(c, i) for i, c in enumerate(('#3f9430', '#55a83a'))], 1.2, 9, .02, 1.1, .1, tilt=16)
    top.put((.45, .15, 0))
    for i, (x, y, a) in enumerate(((-2.15, -1.6, 24), (-2.25, -1.95, -10))):
        put(naan(i), (x, y, .1 + .16 * i), (0, 3 * i, a))
    return None


def cilantro_bit(c, i):
    return I.cilantro_leaf(.34, c, i)


# ---------- falafel ----------
GREEN = ('#a9aa60', '#bdb878', '#8a9a48', '#d2c794', '#5f8232')


def crumb_(k=.09):
    """Ground chickpeas and herbs."""
    m = mat(rough=.85, bump=.8, bscale=20)
    return [box(k, k * .8, k * .7, lambda P, c=c, i=i: mix(c, '#eadfb6', .5 * step(0, .9, noise(P, .8 / k, i))), m, k * .4, k * .35, 1.2 / k, i, 8) for i, c in enumerate(GREEN)]


def falafel_1():
    """Chop the onion, garlic and herbs."""
    set_((0, -.05, .3), 8.6)
    board()
    herbs = [put(I.fan(.36, c, i, 7, .3)) for i, c in enumerate(('#1f6a1f', '#2d7d26', '#348a2c'))] + [I.cilantro_leaf(.36, c, i) for i, c in enumerate(('#55a83a', '#6fb848'))]
    pile(herbs, 1.0, 40, .42, BZ + .1, .15, tilt=28).put((.65, -.25, 0))
    pile(dice(ONION, .2), .85, 26, .36, BZ + .12, .24).put((-2.45, 1.0, 0))
    bulb_half(.8).put((.0, 1.55, BZ + .02))
    ground(I.garlic_whole().put(s=.62)).put((2.6, 1.0, BZ))
    cloves((1.75, 1.45, 30), (2.0, .55, 110), (2.85, .05, -40))
    I.parsley()[0].put(rot=(0, 0, 205), s=.72).put((2.45, -1.45, BZ))
    return chopping(knife(), loc=(1.45, .95), ang=40)


def falafel_2():
    """Pulse with chickpeas into coarse crumbs."""
    set_((.12, 0, 2.08), 7.6, 20, -10)
    blender()
    lathe([(0, 1.45), (.86 * jar(1.45), 1.45), (.86 * jar(2.8), 2.8), (.6, 2.9), (0, 2.92)], '#8f9a48', mat(rough=.8))
    body = Group()
    for n, crumb in enumerate(copies(crumb_(.085), 300)):  # pressed against the glass, and heaped on top
        q, u = rng.uniform(0, tau), rng.uniform()
        if n % 4:
            z = 1.5 + 1.38 * u
            p = (.88 * jar(z) * math.cos(q), .88 * jar(z) * math.sin(q), z)
        else:
            r = .95 * math.sqrt(u)
            p = (r * math.cos(q), r * math.sin(q), 2.95 + .06 * math.sin(3 * q))
        body.append(put(crumb, p, rng.uniform(0, 360, 3), rng.uniform(.6, 1.35)))
    body = body.rig()
    bits = [(o, rng.uniform(0, tau), rng.uniform(.15, .85), rng.uniform(.15, 1.), int(rng.integers(1, 3)), rng.uniform(0, 1)) for o in
            copies([I.chickpea(i) for i in (1, 2, 3)], 9) + copies([I.fan(.17, '#2d7d26', 1, 5, .1), I.fan(.17, '#55a83a', 2, 5, .1)], 9)]
    def go(t):
        body.rotation_euler = (0, 0, tau * t)
        for o, a, r, h, n, p in bits:
            q = a + tau * n * t
            u = (2 * t + .12 * p) % 1  # two pulses
            o.location = (r * math.cos(q) * .95, r * math.sin(q) * .95, 2.86 + .1 * p + .85 * h * 4 * u * (1 - u))
            o.rotation_euler = (q * 2, q, a)
    return go


def falafel_ball(i, R=.5, brown=1., k=(1, 1, .9)):
    raw = lambda P: mix(mix(mix('#a9aa5c', '#c6bf7c', .5 + .6 * noise(P, 3 / R, i, 4)), '#e6dbb0', .7 * step(.2, .7, noise(P, 5 / R, i + 3, 3))), '#4f7a28', .85 * step(.45, .6, noise(P, 7 / R, i + 6, 2)))
    def done(P):
        c = mix(mix('#a9641f', '#c98432', .5 + .6 * noise(P, 3 / R, i, 4)), '#5f3009', .85 * step(.2, .8, noise(P, 4.4 / R, i + 3, 3)))
        return mix(c, '#6f8a34', .55 * step(.55, .85, noise(P, 5 / R, i + 8, 2)))
    return ball(done if brown else raw, mat(rough=.8, bump=1.1, bscale=14, coat=.1 * brown), (R * k[0], R * k[1], R * k[2]), .075 * R, 4.6 / R, i, 110, 70)


def falafel_3():
    """Season it, and shape small balls."""
    set_((.5, -.05, .7), 8.8, 46)
    X = -.75
    bowl(2.1, 1.2).location = (X, .3, 0)
    m = mat(rough=.8, bump=.8, bscale=18)
    c = lambda s, t, P: mix(mix('#9aa04e', '#bdb870', .5 + .6 * noise(P, 5, 4, 4)), '#5f8430', .7 * step(.35, .7, noise(P, 7, 9, 2)))
    disk(1.9, c, m, z=lambda s, t, P: .85 + .4 * (1 - s ** 2) + .1 * noise(P, 3, 5, 5), nr=130, nt=240).location = (X, .3, 0)
    bits = pile(crumb_(.1), 1.95, 420, .12, .96, .08, floor=lambda r: .38 * (1 - (r / 1.95) ** 2)).put((X, .3, 0))
    spice = pile([ball('#8a4f1c', mat(rough=.8), (.07, .028, .028), nu=8, nv=6)], .62, 110, .08, 1.24, .05, floor=lambda r: .34 * (1 - (r / 1.9) ** 2)).put((X - .3, .5, 0))
    put(box(1.15, 1.75, .06, WHITE, ENAMEL(), .06, n=60), (3.05, -.35, .07), (0, 0, -6))
    for i, (x, y) in enumerate(((2.55, .75), (3.5, .6), (2.6, -.35), (3.55, -.45), (2.65, -1.45))):
        put(falafel_ball(i, .43, 0), (x, y, .5), (30 * i, 20, 50 * i))
    return stir(bits + spice, stirrer(1.25), at=(X - .1, .2), r=(.65, .55), z=1.32, lift=.09, reach=.45)


def falafel_4():
    """Fry until deep golden."""
    set_((.35, .1, .95), 8.2, 48)
    f = fryer()
    fl = []
    for i, (x, y) in enumerate(((-.75, .5), (.2, .75), (.75, -.05), (.05, -.2), (-.75, -.55), (.2, -1.0))):
        fl.append((falafel_ball(i, .44), x - .1, y - .1, rng.uniform(0, tau), 50 * i))
    fizz = bubbles(R=1.25, z=1.16, n=80, c='#fbe39a')
    def go(t):
        f(t)
        fizz(t)
        for o, x, y, p, a in fl:
            q = tau * t + p
            o.location = (x + .04 * math.cos(q), y + .04 * math.sin(q), 1.22 + .07 * math.sin(tau * t) + .035 * math.sin(2 * q))
            o.rotation_euler = (.16 * math.sin(q), .16 * math.cos(q), a)
    return go


def falafel_5():
    set_((0, -.1, .4), 6.8, 48)
    bowl(2.75, .42)
    spots = [(-1.0, .75), (.15, 1.05), (.75, .1), (-.45, -.2), (-1.45, -.45)]
    for i, (x, y) in enumerate(spots):
        put(falafel_ball(i, .6), (x, y, .72), (40 * i, 25, 70 * i))
    crumbly = lambda s, t, P: mix(mix(mix(mix('#a8b054', '#c9c480', .5 + .7 * noise(P, 12, 2, 4)), '#ece0b4', .85 * step(.1, .5, noise(P, 17, 6, 3))), '#4f7a28', .85 * step(.42, .55, noise(P, 19, 12, 2))), '#7a3f12', step(.88, .95, s))
    rough_ = lambda s, t, P: .04 * (noise(P, 15, 6, 4) - .6 * step(.4, .7, noise(P, 6, 15, 2))) * (1 - s ** 8)
    half(.6, .5, '#a9641f', crumbly, mat(rough=.8, bump=1., bscale=14), mat(rough=.9, bump=1., bscale=26), rough_).put((-.15, -1.4, .62), (48, 0, 12))
    pile(crumb_(.05), .5, 14, .02, .12, .05).put((-.75, -1.75, 0))
    # tahini, in its own dish and over the top
    m = mat(rough=.18, sss=.3, coat=.6)
    bowl(.72, .42).location = (1.75, -1.15, .12)
    disk(.62, '#f0e2c0', m, z=lambda s, t, P: .42 + .03 * np.sin(12 * s - t)).location = (1.75, -1.15, 0)
    for i, (x, y) in enumerate(spots):  # a zigzag over each, from side to side
        u = np.linspace(-1, 1, 70)
        d, e = .5 * u, .2 * np.sin(4.5 * pi * u / 2 + i) * (1 - .3 * u ** 2)
        c, w = math.cos(.5 + .35 * i), math.sin(.5 + .35 * i)
        px, py = c * d - w * e, w * d + c * e
        tube(np.stack([x + px, y + py, .74 + .56 * np.sqrt(np.maximum(1 - (px ** 2 + py ** 2) / .4, 0))], -1), lambda t: .05 * np.sin(pi * np.clip(t, .07, .93)) ** .5, '#f6ebd0', m, nv=12, n=160)
    pile(dice(TOM, .12) + dice(('#cfe6a0', '#7fb84a', '#e6f0c4'), .12), .72, 30, .3, .3, .2, tilt=40).put((1.75, .75, 0))
    parsley_bits(12, .8, .62, .26).put((1.7, .75, 0))
    return None


# ---------- chocolate chip cookies ----------
def choc_block(nx, ny):
    m = mat(rough=.28, sss=.05, coat=.3)
    g = Group([put(box(nx * .3, ny * .3, .1, CHOC[0], m, .03), (nx * .3, 0, .1))])
    for i in range(nx):
        for j in range(ny):
            g.append(put(box(.265, .265, .12, CHOC[1], m, .07, n=14), ((i + .5) * .6, (j - (ny - 1) / 2) * .6, .25)))
    return g


def chunks(k=.16, n=5):
    m = mat(rough=.3, coat=.35)
    return [box(k * (1 + .3 * (i % 2)), k * (.8 + .15 * (i % 3)), k * .75, CHOC[i % 3], m, k * .16, k * .22, 3.5, i, 10) for i in range(n)]


def chocolate_chip_cookies_1():
    """Cut the chocolate into chunks."""
    set_((0, -.1, .3), 8.6)
    board()
    choc_block(3, 4).put(rot=(0, 0, 132)).put((.1, .25, BZ))
    pile(chunks(.19), .95, 24, .3, BZ + .12, .24).put((.95, -.75, 0))
    pile(chunks(.05), 1.5, 60, .02, BZ + .03, .05).put((.75, -.6, 0))
    heap_of(chunks(.17), 34, (2.55, .85), .8, .4, .22)
    choc_block(2, 2).put(rot=(0, 0, 24)).put((-3.0, .75, BZ))
    return chopping(knife(), **KNIFE)


def paddle():
    m = mat(rough=.28, metal=1.)
    return Group([tube([(0, 0, 1.75), (0, 0, 1.15)], .15, '#b9c0cb', m, n=10),
                  tube([(0, 0, 1.2), (.5, 0, 1.02), (.62, 0, .6), (.4, 0, .12), (0, 0, 0), (-.4, 0, .12), (-.62, 0, .6), (-.5, 0, 1.02), (0, 0, 1.2)], .075, '#b9c0cb', m, n=120),
                  tube([(0, 0, 1.2), (0, 0, 0)], .06, '#b9c0cb', m, n=6), tube([(-.58, 0, .66), (.58, 0, .66)], .06, '#b9c0cb', m, n=6)])


def chocolate_chip_cookies_2():
    """Beat the butter and sugar until pale, then the egg."""
    set_((-.35, -.1, 1.7), 8.9, 31, -24)
    mixer()
    p = paddle().rig()
    def z(s, t, P):
        r = np.hypot(P[..., 0], P[..., 1])
        return .92 + .16 * s ** 2 + .085 * np.sin(9 * r - 2 * t) * step(0, .3, s) * (1 - s ** 8) + .03 * noise(P, 4, 3)
    c = lambda s, t, P: mix(mix('#fdf0c4', '#f3dc98', .5 - .5 * np.sin(9 * np.hypot(P[..., 0], P[..., 1]) - 2 * t)), '#fff8e2', .4 * step(.2, .8, noise(P, 3, 6)))
    b = Group([disk(1.22, c, mat(rough=.4, sss=.4, coat=.2), z=z, nr=120, nt=220)]).rig()
    Group(I.butter()).put(s=.62).put(rot=(0, 0, -30)).put((-3.3, -1.5, 0))
    for i, (x, y, a) in enumerate(((1.6, -2.35, 20), (2.55, -2.0, 70))):
        ground(put(I.egg_shape(('#d99a68', '#e8b98e')[i], .55), rot=(0, 82, a))).put((x, y, 0))
    def go(t):
        a = tau * t
        p.location = (MIX + .3 * math.cos(a), .3 * math.sin(a), .98)
        p.rotation_euler = (0, 0, -2 * a)
        b.location, b.rotation_euler = (MIX, 0, .38), (0, 0, a)
    return go


COOKIE = ('#e3b266', '#cf9142')


def chocolate_chip_cookies_3():
    """Fold in the flour and chocolate."""
    set_((.1, .1, .8), 7.8, 46)
    bowl(2.25, 1.25)
    def c(s, t, P):
        k = mix('#ecc888', '#d8a85c', .5 + .6 * noise(P, 2.6, 4, 4))
        return mix(k, '#fffdf6', .95 * step(.1, .55, noise(P * [1, 1.6, 1], 1.5, 12, 3)))
    disk(2.05, c, mat(rough=.6, sss=.35, rad=(1, .8, .5), bump=.4, bscale=9), z=lambda s, t, P: .92 + .34 * (1 - s ** 2) + .13 * noise(P, 2.1, 5, 5), nr=130, nt=240)
    bits = pile(chunks(.17), 1.85, 25, .08, 1.0, .18, floor=lambda r: .34 * (1 - (r / 2.05) ** 2))
    Group(I.flour()).put(s=.8).put((-3.2, 1.7, 0))
    pile(chunks(.17), .5, 12, .2, .1, .2).put((3.35, -1.75, 0))
    return stir(bits, stirrer(1.4), at=(-.3, -.1), r=(.8, .65), z=1.22, lift=.12, reach=.5, push=.26)


def dough_ball(seed, R=.62, n=9):
    """A scoop of dough that go(x, y, z, q) bakes into a cookie: q from 0 to 1."""
    nr, nt = (46, 90) if R < 1 else (120, 240)
    S, T = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, tau, nt, endpoint=False), indexing='ij')
    U = np.stack([S * np.cos(T), S * np.sin(T), 0 * S], -1)
    n1, n3 = noise(U, 3, seed, 4), noise(U, 2.4, seed + 6)
    crack = np.exp(-(noise(U, 3.4, seed + 2, 3) / .07) ** 2) * (1 - step(.8, .97, S)) * step(-.3, .3, n3)
    o = grid(U, '#e8c484', mat(rough=.62, sss=.2, rad=(1, .7, .4), sscale=.1, bump=.8, bscale=13), cv=True)
    col = o.data.color_attributes['Col']
    ch, bits = copies(chunks(.085 if R < 1 else .14, 5), n // 5 + 1), []
    for i in range(n):
        r, a = .8 * math.sqrt((i + .4) / n), i * 2.39996 + seed
        bits.append((ch[(i * 7) % len(ch)] if len(ch) % 7 else ch[i], r * math.cos(a), r * math.sin(a), rng.uniform(0, tau), rng.uniform(.7, 1.15)))
    for c in set(ch) - {b[0] for b in bits}:
        bpy.data.objects.remove(c)
    edge = 1 + .03 * np.cos(3 * T + seed) + .025 * np.cos(5 * T + 2 * seed) + .012 * np.cos(11 * T + seed)
    ring = .5 + .5 * np.cos(26 * (S + .05 * n3))  # it sinks in rings towards the rim
    def go(x, y, z, q):
        w, h = R * (.62 + .38 * q), R * (.6 - .41 * q)
        top = lambda s: h * np.maximum(1 - s ** (2.1 + 3.2 * q), 0) ** (.5 + .05 * q)
        P = np.stack([U[..., 0] * w * edge, U[..., 1] * w * edge, top(S) + R * (.05 * n1 + q * (.022 * ring * step(.45, .7, S) - .05 * crack - .03 * (1 - S))) * (1 - S ** 8)], -1)
        o.data.vertices.foreach_set('co', P.reshape(-1, 3).ravel())
        raw = mix('#f0d29c', '#e2ba78', .5 + .5 * n1)
        done = mix(mix(*COOKIE, .5 + .6 * n1), '#9a5418', .9 * step(.6, 1, S + .08 * n3))
        done = mix(mix(done, '#b9762c', .35 * (1 - ring) * step(.45, .7, S)), '#f3d596', .75 * crack)
        c = np.ones((nr * nt, 4))
        c[:, :3] = (raw * (1 - q) + done * q).reshape(-1, 3)
        col.data.foreach_set('color', c.ravel())
        o.data.update()
        o.location = (x, y, z)
        for b, u, v, r, k in bits:
            b.location = (x + u * w, y + v * w, z + float(top(np.array(math.hypot(u, v)))) + .015 * R)
            b.rotation_euler = (.7 * v, -.7 * u, r)
            b.scale = (k, k, k)
    return go


def cookie_tray(z, X=2.3, Y=1.45):
    m = mat(rough=.4, metal=.85)
    put(box(X, Y, .05, '#6f7884', m, .05, n=50), (0, 1.75, z))
    put(box(X * .95, Y * .93, .012, '#f6efe0', mat(rough=.8), .01, n=30), (0, 1.75, z + .06))
    for s in (-1, 1):
        put(box(X, .05, .1, '#8b95a3', m, .04, n=20), (0, 1.75 + s * Y, z + .07))
        put(box(.05, Y, .1, '#8b95a3', m, .04, n=20), (s * X, 1.75, z + .07))


def chocolate_chip_cookies_4():
    """Bake until the edges turn golden."""
    k = []
    def fill():
        cookie_tray(.7)
        for i in range(6):
            k.append((dough_ball(i, .66), -1.45 + 1.45 * (i % 3), 1.05 + 1.4 * (i // 3), i))
    g = stove(fill, (0, .3, 1.5), 6.9, 30, -6, rack=.6)
    def go(t):
        g(t)
        for f, x, y, i in k:
            f(x, y, .77, ease(t, .08 + .012 * i, .8 + .02 * i))
    return go


def chocolate_chip_cookies_5():
    set_((.2, -.1, .55), 7.8, 46)
    for i, (x, y, z, s) in enumerate(((-1.55, .75, .02, 1.), (.35, 1.05, .02, 1.02), (-.6, -.75, .02, 1.), (-.55, .4, .3, 1.04))):
        dough_ball(i + 3, 1.18 * s, 11)(x, y, z, 1.)
    pile(chunks(.12), .5, 9, .05, .08, .14).put((-2.75, -1.55, 0))
    z = np.linspace(.06, 2.35, 40)
    lathe(np.stack([.66 + .07 * z, z], -1), '#ffffff', glass(), raw=True, nu=120).location = (2.45, -.55, 0)
    lathe([(0, .02), (.62, .02), (.68, .08), (.7, .2)], '#eef4f8', glass(), nv=20).location = (2.45, -.55, 0)
    tube([(.825 * math.cos(a), .825 * math.sin(a), 2.35) for a in np.linspace(0, tau, 40)], .022, '#eef4f8', mat(rough=.05, coat=1., alpha=.7), nv=8, n=120).location = (2.45, -.55, 0)
    z = np.linspace(.1, 1.8, 30)
    lathe(np.concatenate([[(0, .1)], np.stack([.64 + .07 * z, z], -1), [(.7, 1.83), (0, 1.83)]]), '#fdfcf7', mat(rough=.2, sss=.5, rad=(1, .9, .8), sscale=.2), raw=True).location = (2.45, -.55, 0)
    return None


# ---------- ratatouille ----------
def long_cut(R, skin, face, rest_c, L=2.3, n=5):
    rest = Group([tube([(0, 0, R), (L * .5, 0, R), (L, 0, R)], [R, R * 1.04, R], rest_c, mat(rough=.24, coat=.4, sss=.1), nv=48, n=60)])
    return cut_up(rest, [coin(R * (.9 + .02 * i), skin, face).put((0, 0, R * .9)) for i in range(n)])


def ratatouille_1():
    """Cut all the vegetables into chunks."""
    set_((0, -.05, .35), 8.6)
    board()
    green = lambda t, a, P: mix('#2c6a24', '#7fae52', .35 + .6 * noise(np.stack([np.cos(a) * 5, np.sin(a) * 5, t * 3], -1), 1.7, 6))
    long_cut(.5, '#35742a', lambda s, t, P: mix(mix('#f1edc4', '#e2e6a6', s), '#cfd890', .7 * np.exp(-((s - .5) / .1) ** 2) * (np.sin(9 * t) > .3)), green, 2.2)
    heap_of(cubes(.2, kinds=('eggplant',)), 30, (-2.55, .75), .8, .4, .26)
    heap_of(cubes(.18, kinds=('pepper',)), 26, (2.5, 1.0), .75, .36, .24)
    ground(Group([I.tomato_half()]).put(rot=(38, 0, -10), s=.62), BZ).put((1.85, -1.5, 0))
    ground(Group([I.pepper_whole(R=.62)]).put(rot=(0, 0, 30)), BZ).put((3.05, -.75, 0))
    return chopping(knife(), **KNIFE)


def ratatouille_2():
    """Fry the eggplant, zucchini and pepper until golden."""
    set_((.15, .2, .95), 8.8, 44)
    p = pan()
    p.append(fat('#b8862a', .16))
    low = pile(cubes(.21, .5), 2.1, 62, .06, .3, .2, tilt=40)
    up = pile(cubes(.21, .55), 1.8, 40, .2, .45, .2, tilt=40)
    p += low + up
    r = p.rig()
    f = both(toss(up, 1.75), toss(low, .16))
    fizz = bubbles(R=2.2, z=.18, n=60, c='#f3dc98')
    def go(t):
        f(t)
        fizz(t)
        q = math.sin(tau * t)
        r.location = (-.14 * q, .2 * q, .1 * max(math.sin(tau * (t + .1)), 0))
        r.rotation_euler = (math.radians(-3.5 * math.sin(tau * (t + .08))), math.radians(2.5 * math.sin(tau * (t + .08))), 0)
    return go


def ratatouille_3():
    """Stir them into soft onion, garlic and tomato."""
    set_((.15, .05, .35), 8.4, 49)
    pan()
    sauce(chunks=60)
    bits = pile(cubes(.21, .35), 2.1, 66, .14, .5, .22, tilt=40)
    bits += pile(dice(('#f6ecc4', '#f2e2ae'), .11, .6), 2.2, 34, .04, .52, .12, tilt=30)
    return stir(bits, stirrer(), at=(-.25, -.1), r=(.95, .8), z=.62, push=.3, lift=.13)


def ratatouille_4():
    """Let it bubble low, with the lid half on."""
    set_((.15, .15, 1.15), 8.4, 44)
    pot()
    sauce(2.07, 1.32, 50)
    pile(cubes(.2, .3), 1.9, 56, .06, 1.4, .2, tilt=35)
    herb = [put(leaf(.42, .17, c, '#a9d374', cup=-.3, bend=.2, broad=.6, quilt=.1, nveins=4)) for c in ('#2f8026', '#3a8f2c')]
    pile(herb, .9, 5, .02, 1.6, .1, tilt=12).put((-.7, -.6, 0))
    b = bubbles(R=1.85, z=1.36, n=46)
    l = lid_(2.2).rig()
    def go(t):
        b(t)
        l.location = (1.2, .85, 1.98 + .03 * abs(math.sin(tau * 2 * t)))
        l.rotation_euler = (math.radians(-2 + 1.2 * math.sin(tau * 2 * t + 1)), math.radians(-7 + 1.8 * abs(math.sin(tau * 2 * t))), 0)
    return go


def ratatouille_5():
    set_((.1, -.1, .3), 8.8, 50)
    pan()
    sauce(chunks=50)
    pile(cubes(.23, .3), 2.15, 84, .2, .5, .24, tilt=40)
    m = mat(rough=.24, sss=.25, rad=(.4, 1, .2), sscale=.06, coat=.45)
    for i, (x, y, a, L) in enumerate(((-.1, .1, 20, .8), (.05, .05, 145, .75), (0, 0, 265, .62), (1.25, .8, 60, .5), (-1.2, -.7, 200, .5))):
        put(leaf(L, .4 * L, ('#2f8026', '#3a8f2c', '#48a234')[i % 3], '#a9d374', cup=-.32, bend=.2, broad=.6, quilt=.1, nveins=4, m=m), (x, y, 1.02), (0, -6, a))
    return None


# ---------- fried rice ----------
WOK = lambda r: .08 + 1.45 * (np.abs(r) / 2.7) ** 2.2  # the height of its inside


def wok():
    iron = mat(rough=.34, coat=.25, bump=.1, bscale=30)
    r = np.linspace(0, 2.7, 60)
    pr = np.concatenate([np.stack([r, np.maximum(WOK(r) - .09, 0)], -1), [(2.78, 1.55), (2.76, 1.6), (2.7, 1.58)], np.stack([r, WOK(r)], -1)[::-1]])
    h = tube([(2.65, 0, 1.42), (3.1, 0, 1.62), (3.4, 0, 1.72)], [.13, .11, .11], '#23262b', iron)
    w = tube([(3.35, 0, 1.7), (4.2, 0, 1.98), (5.2, 0, 2.3)], [.15, .19, .17], lambda t, a, P: wood(P, '#c98e52', '#8f5528'), mat(rough=.45, coat=.3))
    ear = tube([(-2.6, -.45, 1.45), (-3.05, -.4, 1.62), (-3.05, .4, 1.62), (-2.6, .45, 1.45)], .09, '#23262b', iron)
    return Group([lathe(pr, '#23262b', iron, raw=True, nu=160), h, w, ear]).put(rot=(0, 0, -32))


def fried_rice_1():
    """Steam the rice."""
    set_((.15, .2, 1.35), 8.6, 42)
    pot()
    surface(2.07, 1.28, ('#e9e0c8', '#fbf6e6'), .05, 5, dome=.16, m=mat(rough=.6, sss=.4))
    pile(grains(.115), 1.95, 950, .05, 1.33, .06, tilt=35, floor=lambda r: .16 * (1 - (r / 2.07) ** 2))
    l = lid_(2.2).rig()
    def go(t):
        q = wave(t)
        l.location = (1.45, 1.35, 2.35 + .22 * q)
        l.rotation_euler = (math.radians(-10 - 2 * q), math.radians(14 + 3 * q), 0)
    return go


def fried_rice_2():
    """Dice the carrot and mince the garlic."""
    set_((0, -.05, .3), 8.6)
    board()
    pile(dice(GARLIC + ('#efdca6',), .06, .7), .95, 260, .3, BZ + .05, .1).put((.65, -.25, 0))
    heap_of(dice(CARROT, .15, .9), 46, (-2.45, .95), .85, .4, .2)
    ground(I.garlic_whole().put(s=.62)).put((2.65, 1.25, BZ))
    cloves((1.75, 1.6, 30), (1.95, .95, 110))
    ground(I.carrot_one(.72).put(rot=(0, 0, 196)), BZ).put((1.75, -1.5, 0))
    return chopping(knife(), loc=(1.45, .95), ang=40)


def curds(n, R, h, z0, k=.4, floor=None):
    """Soft folds of scrambled egg."""
    m = mat(rough=.24, sss=.45, rad=(1, .7, .3), coat=.5)
    t = []
    for i in range(6):
        fold = lambda s, t, P, i=i: k * (.5 * noise(P, 1.5 / k, i, 2) * s + .28 * np.sin(5 * P[..., 0] / k + i) * s - .35 * s ** 2)
        c = lambda s, t, P, i=i: mix(mix('#fcc62e', '#fee18a', .5 + .6 * noise(P, 1.2 / k, i, 3)), '#fff6d8', .6 * step(.4, .8, noise(P, 1.4 / k, i + 7, 2)))
        o = disk(lambda t, i=i: k * (1 + .18 * np.cos(3 * t + i) + .12 * np.cos(5 * t + 2 * i)), c, m, z=fold, nr=22, nt=54)
        q = o.modifiers.new('s', 'SOLIDIFY')
        q.thickness, q.offset = .3 * k, 0
        t.append(o)
    return pile(t, R, n, h, z0, .7 * k, tilt=30, floor=floor)


def fried_rice_3():
    """Scramble the eggs in a very hot pan."""
    set_((.15, .1, .8), 8.6, 48)
    wok()
    disk(1.75, lambda s, t, P: mix('#fbc832', '#fde07a', .5 + .6 * noise(P, 2, 5)), mat(rough=.14, sss=.4, rad=(1, .7, .3), coat=.9), z=lambda s, t, P: np.maximum(WOK(1.75 * s) + .03, .62 + .05 * noise(P, 2, 3)), nr=80, nt=180)
    bits = curds(44, 1.6, .34, .7, .44, floor=lambda r: .16 * (r / 1.6) ** 2)
    fizz = bubbles(R=1.5, z=.7, n=40, c='#fdeba6')
    return both(fizz, stir(bits, spatula().put(rot=(0, -14, 0)).rig(), at=(0, -.05), r=(.75, .65), z=1.02, push=.34, lift=.2, reach=.5))


def mixed_rice(n, R, z, h, floor):
    """Rice with peas, carrot and egg, in two layers: what rests, and what can fly."""
    rice_ = lambda m, dz: pile(grains(.12, ('#f8ecca', '#eed9a4', '#e6c88a')), R, m, h, z + dz, .07, tilt=70, floor=floor)
    top = rice_(n, .06)
    top += pile(peas(.12), R * .92, n // 24, h, z + .12, .1, floor=floor)
    top += pile(dice(CARROT, .11, .9), R * .92, n // 28, h, z + .12, .1, floor=floor)
    top += curds(max(n // 70, 6), R * .85, h, z + .14, .24, floor=floor)
    return top


def fried_rice_4():
    """Toss it all over high heat."""
    set_((.1, .3, 1.95), 9.4, 32)
    bpy.context.scene.cycles.transparent_max_bounces = 64
    fl = lambda r: .3 * (r / 1.9) ** 2
    w = wok()
    w.append(disk(1.85, lambda s, t, P: mix('#f0dcae', '#d9b878', .5 + .6 * noise(P, 6, 4)), mat(rough=.6, bump=.8, bscale=30), z=lambda s, t, P: np.maximum(WOK(1.85 * s) + .02, .6 + .28 * s ** 2 - .05)))
    low = mixed_rice(560, 2.1, .66, .1, fl)
    up = mixed_rice(330, 1.6, .72, .26, fl)
    w += low + up
    r = w.rig()
    # the burner
    iron = mat(rough=.5, metal=.6)
    lathe([(0, 0), (1.5, 0), (1.55, .1), (1.45, .32), (1.2, .36), (0, .36)], '#2b2f36', iron)
    for a in np.linspace(0, tau, 4, endpoint=False) + .5:
        tube([(1.2 * math.cos(a), 1.2 * math.sin(a), .3), (1.75 * math.cos(a), 1.75 * math.sin(a), .75), (1.95 * math.cos(a), 1.95 * math.sin(a), 1.08)], .08, '#2b2f36', iron)
    f = flames([(q * math.cos(a), q * math.sin(a), h * rng.uniform(.8, 1.2), .2) for q, h, n in ((1.35, .95, 20), (1.85, .75, 14)) for a in np.linspace(0, tau, n, endpoint=False) + rng.normal(size=n) * .08])
    gl = light((0, -1.6, .7), 1.2, 60, (1, .5, .2), (0, 0, 1.2))
    t1, t2 = toss(up, 2.2, .22, .78, 1.), toss(low, .2, .22, .7, 0.)
    def go(t):
        f(t)
        t1(t)
        t2(t)
        q = math.sin(tau * t)
        r.location = (-.16 * q, .2 * q, .75 + .12 * max(math.sin(tau * (t + .06)), 0))
        r.rotation_euler = (math.radians(-5 * math.sin(tau * (t + .08))), math.radians(4 * math.sin(tau * (t + .08))), 0)
        gl.data.energy = 60 * (1 + .2 * math.sin(tau * 3 * t))
    return go


def fried_rice_5():
    set_((-.1, -.05, .75), 7.4, 46)
    bowl(2.15, 1.2)
    dome = lambda r: .75 * (1 - (r / 2.05) ** 2)
    disk(1.95, lambda s, t, P: mix('#f0dcae', '#d9b878', .5 + .6 * noise(P, 6, 4)), mat(rough=.6, bump=.8, bscale=30), z=lambda s, t, P: .8 + .72 * (1 - s ** 2), nr=80, nt=160)
    mixed_rice(1500, 2.08, .9, .05, dome)
    ring = lambda c: tube([(.1 * math.cos(a), .1 * math.sin(a), 0) for a in np.linspace(0, tau, 13)], .035, c, mat(rough=.3, coat=.4), nv=8, n=26)
    pile([ring('#3f8a2c'), ring('#7cba52'), ring('#cfe6a0')], 1.3, 26, .02, 1.12, .1, tilt=30, floor=dome)
    for k in range(2):  # chopsticks across the rim
        tube([(-3.3, -1.15 - .3 * k, 1.42), (0, -1.5 - .13 * k, 1.36), (2.9, -1.85 - .03 * k, 1.3)], [.085, .07, .04], '#8a2f1a', mat(rough=.3, coat=.5), nv=14, n=30)
    return None


# ---------- shepherd's pie ----------
def shepherds_pie_1():
    """Chop the onion and carrot, and boil the potatoes."""
    set_((.55, .05, .4), 10.4, 45)
    at = (-1.25, -.3, 0)
    put(board(3.05, 2.25), at)
    onion_cut().put(at)
    heap_of(dice(CARROT, .14, .9), 38, (2.05, .8), .7, .34, .18).put(at)
    heap_of(dice(ONION, .13), 34, (-2.15, 1.05), .65, .3, .16).put(at)
    ground(I.carrot_one(.7).put(rot=(0, 0, 18)), BZ).put((2.0, -1.45, 0)).put(at)
    P = (3.45, 1.05)
    pot(1.5, 1.2).put((*P, 0))
    m = mat(rough=.4, sss=.35, coat=.3)
    for i, (x, y, a) in enumerate(((-.6, .35, 20), (.5, .5, 80), (.15, -.5, 150), (-.75, -.45, 50), (.85, -.25, 10))):
        put(ball(lambda P, i=i: mix('#f6e2a2', '#ecd084', .5 + .5 * noise(P, 3, i)), m, (.46, .36, .34), .04, 2.5, i), (P[0] + x, P[1] + y, .86), (0, 0, a))
    w = disk(1.4, '#cfe6e6', mat(rough=.05, coat=1., alpha=.45), nr=40, nt=90)
    w.location = (*P, .98)
    old = set(bpy.data.objects)
    b = bubbles(R=1.25, z=.99, n=34, c='#f4fafa')
    c = chopping(knife(), loc=(1.32 + at[0], 1.55 + at[1]), ang=42)
    mine = [o for o in bpy.data.objects if o not in old and o.type == 'MESH' and not o.parent]
    def go(t):
        b(t)
        for o in mine:
            o.location.x += P[0]
            o.location.y += P[1]
        c(t)
    return go


def shepherds_pie_2():
    """Soften the vegetables, then brown the meat."""
    set_((.35, 0, .4), 8.6, 50)
    wide_pan()
    disk(2.36, '#8a5a1c', mat(rough=.08, coat=1.), z=.17)
    bits = pile(crumbles(k=.21), 2.2, 150, .34, .32, .22)
    bits += pile(dice(CARROT, .14, .9), 2.2, 30, .34, .4, .18, tilt=40)
    bits += pile(dice(('#f6ecc4', '#f2e2ae', '#eed28a'), .13), 2.2, 40, .3, .38, .16, tilt=40)
    return stir(bits, stirrer(), at=(-.3, -.1), r=(.95, .8), z=.66)


BROWN = ('#54260f', '#8a4a22')


def filling(z, R=2.45, n=70):
    surface(R, z, BROWN, streak='#a8602a')
    g = pile(crumbles(k=.17), R * .92, n, .04, z + .05, .15)
    g += pile(dice(CARROT, .14, .9), R * .92, int(n * .4), .04, z + .08, .14, tilt=30)
    g += pile(peas(.125), R * .92, int(n * .4), .04, z + .07, .12)
    return g


def shepherds_pie_3():
    """Add stock and peas, and let it thicken."""
    set_((.35, .2, .75), 8.6, 46)
    wide_pan()
    filling(.6)
    b = bubbles(R=2.2, z=.64, n=52, c='#7a3e1a')
    f = fall(copies(peas(.125), 13), .0, .25, 5.2, .55, .55, 1)
    return both(b, f)


def baker(R=2.1, H=.95, k=(1.22, .84)):
    """An oval baking dish."""
    g = Group([lathe([(0, 0), (.86 * R, 0), (.93 * R, .08), (R, H), (1.06 * R, H + .02), (1.06 * R, H + .08), (.96 * R, H + .06), (.88 * R, .14), (0, .12)], lambda t, s, P: mix(WHITE, COBALT, step(H - .015, H, P[..., 2])), ENAMEL(), nu=150, nv=220)])
    return g.put(s=(*k, 1))


def mash(R=2.02, z=.9, k=(1.22, .84), scoop=None):
    """Mashed potato, dragged into ridges with a fork. go(q) browns it."""
    nr, nt = 150, 260
    S, T = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, tau, nt, endpoint=False), indexing='ij')
    P = np.stack([S * R * np.cos(T) * k[0], S * R * np.sin(T) * k[1], 0 * S], -1)
    x, y = P[..., 0], P[..., 1]
    wavy = noise(P, 1.1, 3, 2)
    ridge = np.sin(21 * (y + .13 * np.sin(2.2 * x) + .07 * wavy)) * (.55 + .45 * noise(P, 2.6, 14, 2))
    lump, spots = noise(P, 2.2, 6, 4), noise(P, 1.7, 11, 3)
    h = z + .2 * (1 - S ** 3) + .075 * ridge * (1 - S ** 8) + .07 * lump + .02 * noise(P, 9, 17, 3)
    hole = 0 * S
    if scoop:
        d = np.hypot(x - scoop[0], y - scoop[1]) + .13 * noise(P, 3, 8, 3)
        hole = 1 - step(scoop[2] - .1, scoop[2] + .06, d)
        h = h - .5 * hole
    P[..., 2] = h
    o = grid(P, '#f6e6b8', mat(rough=.5, sss=.3, rad=(1, .8, .4), bump=.35, bscale=10, coat=.12), cv=True)
    col = o.data.color_attributes['Col']
    raw = mix('#fbf0cc', '#efdca4', .5 + .5 * lump)
    hot = step(-.35, .55, ridge) * step(-.9, .3, spots + .4 * S)
    done = mix(mix(mix('#fbe6ac', '#f0c66a', .5 + .6 * lump), '#b8651a', .95 * hot), '#5f2c0c', .9 * hot * step(-.05, .6, spots + .25 * lump))
    def go(q):
        c = np.ones((nr * nt, 4))
        k = np.clip(q * 1.5 - .5 * (1 - hot), 0, 1)[..., None]
        c[:, :3] = mix((raw * (1 - k) + done * k), C(BROWN[0]), hole).reshape(-1, 3)
        col.data.foreach_set('color', c.ravel())
        o.data.update()
    go(0)
    return o, go


def shepherds_pie_4():
    """Bake until golden."""
    out = []
    def fill():
        baker(1.75, .62).put((0, 1.6, .53))
        o, g = mash(1.68, .6)
        o.location = (0, 1.6, .53)
        out.append(g)
    g = stove(fill, (0, .3, 1.5), 6.9, 30, -6, rack=.45)
    def go(t):
        g(t)
        out[0](ease(t, .06, .9))
    return go


def shepherds_pie_5():
    set_((.05, -.1, .5), 7.8, 47)
    baker()
    at = (1.05, -.62, .8)
    _, brown = mash(scoop=at)
    brown(1)
    g = pile(crumbles(k=.13), .72, 34, .1, .72, .14)
    g += pile(peas(.11), .7, 14, .1, .84, .12)
    g += pile(dice(CARROT, .11, .9), .7, 13, .1, .84, .12)
    g.put((at[0], at[1], 0))
    parsley_bits(8, 1.2, 1.24, .19).put((-.75, .2, 0))
    I.spoon(L=3.).put(s=1.15).put(rot=(0, -30, -24)).put((1.1, -.68, 1.12))
    return None


NAMES = [f'{d}_{i}' for d in ('spaghetti_bolognese', 'butter_chicken', 'falafel', 'chocolate_chip_cookies', 'ratatouille', 'fried_rice', 'shepherds_pie') for i in range(1, 6)]
