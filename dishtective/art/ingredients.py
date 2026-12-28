"""Every ingredient picture. Each function builds one still life on the table."""
from kit import *

MATTE = lambda: mat(rough=.65, sss=.1, sscale=.05)
FLESH = lambda: mat(rough=.22, sss=.4, sscale=.12, coat=.5)
SKIN = lambda: mat(rough=.2, sss=.15, sscale=.1, coat=.7)
GREEN = '#5d8a2c'


def stem(h=.35, r=.05, lean=.12, col=GREEN):
    return tube([(0, 0, 0), (lean * .3, 0, h * .5), (lean, 0, h)], [r * 1.3, r, r * 1.25], col, MATTE(), n=16)


# ---------- fruit and veg ----------
def tomato_whole(R=1.):
    def mod(t, s, r, z):
        top = step(.2, 1, s)
        k = 1 + .045 * np.cos(5 * t + .6) * top + .02 * np.cos(3 * t)
        return r * k, z - .24 * np.exp(-(r / .3) ** 2) * (z > 0)
    a = np.linspace(0, pi, 90)
    pr = np.stack([np.sin(a) ** .92, -np.cos(a) * .8], -1)
    col = lambda t, s, P: mix(mix('#c9150c', '#e0301a', .5 + .5 * noise(P, 1.5, 1)), '#ef7a2a', .55 * np.exp(-((1 - s) / .14) ** 2))
    b = lathe(pr, col, SKIN(), mod, raw=True)
    g = Group([b, put(stem(.34, .045), (0, 0, .56))])
    for i in range(6):
        l = leaf(.62, .085, '#4c8a2b', '#7fae4a', cup=.6, bend=.12 + .1 * (i % 2), tip=.7, seed=i)
        g.append(put(l, (0, 0, .59), (0, -8, i * 60 + rng.uniform(-10, 10))))
    return ground(g).put(s=R)


def tomato_face(s, t, P):
    seg = np.abs(np.sin(2.5 * t))
    gel = step(.3, .4, s) * (1 - step(.76, .84, s)) * step(.28, .5, seg)
    c = mix('#f0604a', '#d8210f', step(.8, .97, s))
    c = mix(c, '#f59a80', (1 - step(.0, .33, s)) * .8)
    c = c * (1 - gel[..., None]) + mix('#d83a14', '#e8601c', noise(P, 6, 2) * .5 + .5) * gel[..., None]
    return c


def tomato_half(R=1.):
    g = half(lambda t: 1 + .03 * np.cos(5 * t), .78, '#cf1a0e', tomato_face, SKIN(), FLESH(),
             lambda s, t, P: -.05 * step(.3, .42, s) * (1 - step(.74, .84, s)) * step(.28, .5, np.abs(np.sin(2.5 * t))))
    seed = ball('#f3d98e', mat(rough=.25, coat=.6), (.075, .045, .03), nu=16, nv=10)
    for k in range(5):
        for j in range(6):
            a = (k + .5) * tau / 5 + (j % 2 - .5) * .46 + rng.normal() * .05
            r = .46 + .1 * (j // 2) + rng.normal() * .015
            g.append(put(dup(seed), (r * math.cos(a), r * math.sin(a), -.02), (0, 0, math.degrees(a))))
    bpy.data.objects.remove(seed)
    return g.put(s=R)


def tomato():
    return [tomato_whole().put((-.55, .35, 0), (0, 0, 20)), ground(tomato_half(.82).put(rot=(52, 0, 12))).put((.75, -.75, 0))]


def egg_shape(col, s=1.):
    a = np.linspace(0, pi, 70)
    pr = np.stack([np.sin(a) * (1 + .13 * np.cos(a)) * .76, -np.cos(a)], -1)
    return put(lathe(pr, col, mat(rough=.42, sss=.25, sscale=.08, bump=.05, bscale=30), raw=True), s=s)


def egg():
    br = lambda t, s, P: mix('#cf9262', '#bd7c50', .4 + .25 * noise(P, 9, 3))
    wh = lambda t, s, P: mix('#efdfc8', '#e4cfb2', .35 + .25 * noise(P, 7, 4))
    return [ground(put(egg_shape(br), rot=(0, 78, 25))).put((-.4, .55, 0)), ground(put(egg_shape(wh), rot=(0, 80, -35))).put((.5, -.7, 0))]


def onion_whole(dark='#a85a1c', light_='#e0a04c', R=1.):
    pr = [(0, -.8), (.3, -.78), (.8, -.5), (1, 0), (.82, .48), (.38, .78), (.15, 1.0), (.1, 1.25), (.13, 1.45), (.02, 1.46)]
    def col(t, s, P):
        line = noise(np.stack([np.cos(t) * 9, np.sin(t) * 9, P[..., 2] * .25], -1), 1.7, 5, 3)
        return mix(light_, dark, .45 + .75 * line) * (1 - .35 * step(.9, 1.3, P[..., 2]))[..., None]
    b = lathe(pr, col, mat(rough=.28, coat=.35, sss=.1), lambda t, s, r, z: (r * (1 + .012 * np.cos(17 * t)), z), nv=90)
    return ground(b).put(s=R)


def onion_half(ring='#cfd89c', flesh='#fbf8e6', skin='#c07a30', R=1.):
    def face(s, t, P):
        w = s + .012 * np.sin(3 * t)
        line = np.exp(-(((w * 7.5) % 1 - .5) / .1) ** 2) * step(.1, .2, s)
        c = mix(flesh, ring, .85 * line + .2 * s)
        return mix(c, skin, step(.965, .985, s))
    zf = lambda s, t, P: .015 * np.cos(s * 7.5 * tau) * (s < .95)
    return half(1., .82, skin, face, mat(rough=.3, coat=.3), FLESH(), zf).put(s=R)


def onion():
    return [onion_whole().put((-.6, .4, 0), (0, 0, 30)), ground(onion_half(R=.86).put(rot=(55, 0, 14))).put((.85, -.7, 0))]


def red_onion():
    return [onion_whole('#5e1038', '#a83a68').put((-.6, .4, 0)),
            ground(onion_half('#a02c68', '#f7e6ee', '#7a1a48', R=.86).put(rot=(55, 0, 14))).put((.85, -.7, 0))]


def clove(R=.5):
    pr = [(0, -.7), (.3, -.66), (.52, -.3), (.46, .15), (.2, .6), (.05, .95), (0, 1.)]
    f = lambda t, s, P: mix('#f7efdc', '#dcc7a8', step(.55, 1, s) * .6 + .2 * noise(P, 3, 8))
    b = lathe(pr, f, mat(rough=.4, sss=.35, sscale=.1, coat=.2), lambda t, s, r, z: (r * (1 + .1 * np.cos(3 * t)), z))
    return put(b, s=R)


def garlic_whole():
    pr = [(0, -.55), (.35, -.6), (.85, -.4), (1.02, 0), (.75, .42), (.32, .72), (.17, 1.), (.15, 1.35), (.17, 1.6), (.02, 1.61)]
    def mod(t, s, r, z):
        w = np.sin(pi * np.clip(s * 1.25, 0, 1)) ** .7
        return r * (1 - .17 * w * (1 - np.abs(np.sin(4.5 * t))) ** 2.2), z
    def col(t, s, P):
        l = noise(np.stack([np.cos(t) * 8, np.sin(t) * 8, P[..., 2] * .3], -1), 1.6, 5)
        return mix('#f8f2e6', '#c9a9b4', step(.25, 1.2, l) * .7 + .12)
    return ground(lathe(pr, col, mat(rough=.48, sss=.3, sscale=.1), mod, nu=180, nv=90))


def garlic():
    return [garlic_whole().put((-.45, .4, 0)), ground(put(clove(.62), rot=(0, 78, -20))).put((.75, -.85, 0)),
            ground(put(clove(.58), rot=(0, 80, 215))).put((-.25, -1.2, 0))]


def pepper_whole(c1='#c8120c', c2='#e02a14', R=1.):
    pr = [(0, -1.02), (.3, -1.12), (.62, -.95), (.8, -.3), (.98, .4), (.9, .85), (.55, 1.0), (.25, .84), (0, .78)]
    def mod(t, s, r, z):
        l = np.abs(np.cos(1.5 * t + .3)) ** .7
        return r * (.86 + .19 * l), z - .16 * (l - .5) * (1 - step(0, .3, s)) + .1 * (l - .5) * step(.7, .9, s) * (r > .1)
    col = lambda t, s, P: mix(c1, c2, .5 + .5 * noise(P, 1.3, 2))
    g = Group([lathe(pr, col, mat(rough=.27, sss=.12, coat=.22), mod, nu=160, nv=110)])
    g.append(put(disk(lambda t: .27 * (1 + .2 * np.cos(5 * t)), '#5f8f2e', MATTE(), z=lambda s, t, P: .1 * (1 - s)), (0, 0, .83)))
    g.append(put(stem(.6, .09, .2, '#4f7f27'), (0, 0, .85)))
    return ground(g).put(s=R)


def pepper_ring(c='#d01a0e', R=1., flesh='#f08a5c'):
    n = 160
    t = np.linspace(0, tau, n, endpoint=False)
    r = R * (.84 + .16 * np.abs(np.cos(1.5 * t)) ** .7)
    q = np.linspace(0, tau, 14, endpoint=False)
    P = np.zeros((n, 14, 3))
    for j, a in enumerate(q):
        rr = r + .085 * R * np.cos(a)
        P[:, j] = np.stack([rr * np.cos(t), rr * np.sin(t), np.full(n, .1 * R * np.sin(a))], -1)
    cc = mix(flesh, c, step(-.5, .4, np.cos(q)))[None].repeat(n, 0)
    return grid(P, cc, FLESH(), cu=True, cv=True)


def red_bell_pepper():
    return [pepper_whole().put((-.35, .3, 0), (0, 0, 10)), ground(put(pepper_ring(R=.72), rot=(24, 0, 20))).put((.95, -1.05, 0))]


def green_bell_pepper():
    return [pepper_whole('#2c6b1c', '#458f28').put((-.35, .3, 0), (0, 0, 60)),
            ground(put(pepper_ring('#4b9430', .72, '#d3e6a0'), rot=(24, 0, 20))).put((.95, -1.05, 0))]


def chili(c='#cf150c', R=1.):
    g = Group([tube([(-1.5, .25, 0), (-.7, .5, .04), (.2, .4, .06), (1.0, -.05, .05), (1.55, -.6, .02)],
                    [.2, .3, .31, .27, .2, .1, .01], c, mat(rough=.12, coat=.9, sss=.1), nv=28, n=80)])
    g.append(tube([(-1.42, .3, 0), (-1.62, .18, .01)], [.24, .17, .08], '#5c9130', MATTE(), nv=20, n=10))
    g.append(tube([(-1.58, .2, 0), (-1.85, .02, .08), (-2.0, -.2, .2)], [.08, .06, .075], '#4f8528', MATTE(), n=16))
    return g.put(s=R)


def chili_pepper():
    return [ground(chili()).put((0, .4, 0)), ground(chili('#3f8f25', .92).put(rot=(0, 0, 200))).put((.1, -.35, 0))]


def pear_outline(t):
    u = np.cos(t)  # +x is the narrow end
    return .82 + .06 * u + .34 * np.clip(u, 0, 1) ** 2.2 - .06 * np.sin(t) ** 2


def avo_face(s, t, P):
    c = mix('#f2e38c', '#c9d763', step(.35, .8, s))
    c = mix(c, '#7fae35', step(.78, .93, s))
    return mix(c, '#26331a', step(.955, .975, s))


def avocado_half(pit=True):
    hole = lambda s, t, P: -.3 * np.sqrt(np.clip(1 - ((P[..., 0] + .12) ** 2 + P[..., 1] ** 2) / .4 ** 2, 0, 1))
    g = half(pear_outline, .72, lambda s, t, P: mix('#2b3a1c', '#435a26', .5 + .5 * noise(P, 6, 1)), avo_face,
             mat(rough=.45, bump=.7, bscale=9), mat(rough=.3, sss=.35, sscale=.12, coat=.25), hole)
    if pit:
        g.append(put(ball(lambda P: mix('#7a4420', '#a8683a', .5 + .5 * noise(P, 3, 3)), mat(rough=.25, coat=.4), (.38, .38, .38)), (-.12, 0, .02)))
    return g


def avocado():
    a = ground(avocado_half().put(rot=(48, 0, -8))).put((.55, -.7, 0))
    pr = [(0, -.95), (.4, -.85), (.78, -.4), (.8, .05), (.6, .6), (.38, 1.0), (.18, 1.2), (0, 1.22)]
    w = lathe(pr, lambda t, s, P: mix('#1f2e17', '#4a6428', .45 + .5 * noise(P, 6, 1)), mat(rough=.38, bump=1., bscale=8, coat=.2),
              lambda t, s, r, z: (r * (1 + .012 * noise(np.stack([r * np.cos(t), r * np.sin(t), z], -1), 9, 2)), z))
    return [ground(put(w, rot=(0, 82, 24))).put((-.45, .7, 0)), a]


def citrus_whole(c1, c2, R=1., long=1.12, nip=.14):
    a = np.linspace(0, pi, 90)
    x = -np.cos(a)
    end = np.exp(-(np.sin(a) / .3) ** 2)  # the ends draw out into a tip
    pr = np.stack([.97 * np.sin(a), long * x + nip * np.sign(x) * end * np.where(x > 0, 1, .55)], -1)
    skin = lambda t, s, P: mix(c1, c2, .5 + .5 * noise(P, 1.6, 2))
    g = Group([lathe(pr, skin, mat(rough=.34, sss=.15, coat=.3, bump=.55, bscale=22), raw=True)])
    z = long + nip
    g.append(put(ball('#7d8f3a', MATTE(), (.1, .1, .05), .02, 6, nu=20, nv=12), (0, 0, z - .01)))  # where the stalk was
    return g.put(s=R)


def citrus_half(rind, pith, pulp, pulp2, n=10, R=1.):
    def face(s, t, P):
        seg = np.abs(np.sin(n / 2 * t))
        wall = step(.03, .09, seg * s) * step(.07, .12, s)
        inn = wall * (1 - step(.8, .84, s))
        fib = noise(np.stack([np.cos(t) * 14, np.sin(t) * 14, s * 2.5], -1), 1.5, 4)
        c = mix(pith, rind, step(.93, .975, s))
        return c * (1 - inn[..., None]) + mix(pulp, pulp2, .45 + .7 * fib) * inn[..., None]
    zf = lambda s, t, P: .025 * step(.03, .14, np.abs(np.sin(n / 2 * t)) * s) * (1 - step(.78, .85, s))
    return half(1., .85, rind, face, mat(rough=.3, coat=.4, bump=.5, bscale=16), mat(rough=.12, sss=.5, sscale=.15, coat=.9), zf).put(s=R)


def citrus(c1, c2, *f, long=1.12, nip=.14, tilt=70):
    return [ground(citrus_whole(c1, c2, long=long, nip=nip).put(rot=(0, tilt, -34))).put((-.5, .6, 0)),
            ground(citrus_half(*f, R=.95).put(rot=(54, 0, 10))).put((.7, -.75, 0))]


LIME = ('#5a9a22', '#eef2cf', '#a9cc4e', '#d3e58a')


def lime(): return citrus('#3f7f1a', '#6fab2c', *LIME)
def lemon(): return citrus('#f2b90c', '#fbd22a', '#f5c518', '#fdf6dc', '#f7dc58', '#fdf0a0', long=1.2, nip=.27, tilt=-72)
def orange(): return citrus('#ee7a08', '#f79420', '#f08a12', '#fdeccc', '#f58a1a', '#fbb550', long=.95, nip=-.03, tilt=42)


def apple():
    a = np.linspace(0, pi, 90)
    pr = np.stack([np.sin(a) ** .85 * (1 + .1 * -np.cos(a)), -np.cos(a) * .92], -1)
    def mod(t, s, r, z):
        return r * (1 + .03 * np.cos(5 * t)), z - .34 * np.exp(-(r / .33) ** 2) * (z > 0) + .16 * np.exp(-(r / .25) ** 2) * (z < 0)
    def col(t, s, P):
        st = noise(np.stack([np.cos(t) * 7, np.sin(t) * 7, P[..., 2] * .4], -1), 1.8, 3)
        return mix(mix('#b3141a', '#d83a28', .5 + .6 * st), '#d9c04a', step(.86, 1, s) + .35 * step(.5, 1.3, st))
    g = Group([lathe(pr, col, SKIN(), mod, raw=True), put(stem(.6, .04, .15, '#5a3a1c'), (0, 0, .55)),
               put(leaf(.8, .22, '#4f8f2c', bend=.25), (.05, 0, .9), (0, -20, -25))])
    return [ground(g)]


def carrot_one(R=1.):
    def col(t, a, P):
        ring = noise(np.stack([t * 40, a * .3, a * 0], -1), 1., 3)
        return mix('#ee7a18', '#c9560c', step(.3, 1, ring) * .8)
    g = Group([tube([(-1.7, 0, 0), (-.6, .06, 0), (.6, 0, 0), (1.9, -.12, 0)], lambda t: .42 * (1 - t) ** .45 * (1 - np.exp(-t * 40)) + .02 * np.sin(t * 60) * (1 - t),
                    col, mat(rough=.4, sss=.2, coat=.2), nv=28, n=110)])
    for i in range(9):
        a = rng.uniform(-.55, .55)
        L = rng.uniform(.8, 1.3)
        z = rng.uniform(.1, .5)
        g.append(tube([(-1.65, 0, 0), (-1.65 - L * .5, a * .3, z * .7), (-1.65 - L, a, z)], [.045, .03, .015], '#5f9a34', MATTE(), nv=8, n=14))
        for j in range(5):
            q = .5 + .12 * j
            for sd in (-1, 1):
                l = leaf(.34, .09, '#4c8f2c', bend=.2, tip=.8)
                g.append(put(l, (-1.65 - L * q, a * q * q * 1.1, z * q + .04), (0, -15, 180 + sd * 55 + math.degrees(a) * -.6)))
    return g.put(s=R)


def carrot():
    return [ground(carrot_one().put(rot=(0, 0, -28))).put((0, .5, 0)), ground(carrot_one(.9).put(rot=(0, 0, -14))).put((.15, -.55, 0))]


def potato():
    c = lambda P: mix(mix('#cfa164', '#b07f42', .5 + .5 * noise(P, 2, 4)), '#7a5226', step(.75, 1.2, noise(P, 7, 9)))
    m = mat(rough=.62, bump=.35, bscale=12)
    return [ground(put(ball(c, m, (1.25, .85, .75), .07, 1.4, 2), rot=(0, 0, 25))).put((-.35, .55, 0)),
            ground(put(ball(c, m, (.95, .75, .65), .07, 1.6, 5), rot=(0, 0, -20))).put((.65, -.75, 0))]


def cuke_face(s, t, P):
    seg = np.abs(np.cos(1.5 * t))
    c = mix('#d3e59c', '#eaf2c4', step(.3, .6, s))
    c = mix(c, '#a9cc62', step(.8, .93, s))
    return mix(c, '#2f6a22', step(.95, .975, s))


def cuke(skin1, skin2, face=cuke_face, seeds=True, bumpy=.02, cap=None):
    def col(t, a, P):
        st = noise(np.stack([np.cos(a) * 5, np.sin(a) * 5, t * 3], -1), 1.7, 6)
        return mix(skin1, skin2, .4 + .6 * st)
    b = tube([(-2, .1, 0), (-.7, .28, 0), (.6, .2, 0), (1.3, 0, 0)], lambda t: .5 * (1 - (1 - np.clip(t * 6, 0, 1)) ** 2.4) ** .5 + .02, col,
             mat(rough=.25, coat=.4, bump=.3, bscale=6), nv=48, n=110)
    out = Group([b])
    if cap:
        out.append(tube([(-1.95, .1, 0), (-2.35, 0, .04)], [.24, .17, .2], cap, MATTE(), n=12))
    def sl():
        g = Group([disk(.5, face, FLESH(), z=.07), lathe([(.5, .07), (.515, 0), (.5, -.07)], skin1, mat(rough=.3), nv=8), disk(.5, face, FLESH(), z=-.07)])
        if seeds:
            for i in range(15):
                a = i * tau / 15 + rng.normal() * .08
                r = .24 + .05 * (i % 2)
                g.append(put(ball('#f6f3d2', FLESH(), (.05, .022, .015), nu=12, nv=8), (r * math.cos(a), r * math.sin(a), .072), (0, 0, math.degrees(a))))
        return g
    out.append(sl().put(rot=(0, 90, 0)).put((1.32, 0, 0), (0, 0, -9)))
    out = ground(out)
    s1 = ground(sl().put(rot=(14, 0, 0))).put((.35, -.85, 0))
    s2 = ground(sl().put(rot=(24, 10, 60))).put((1.15, -.75, .05))
    return [out, s1, s2]


def cucumber(): return cuke('#1f5a1e', '#4a8a34')
def zucchini():
    f = lambda s, t, P: mix(mix('#f1edc4', '#e6e8ae', s), '#3c7a28', step(.94, .97, s))
    return cuke('#2f6a24', '#8db35a', f, cap='#7d9a4a')


def eggplant():
    pr = [(0, -1.5), (.4, -1.45), (.82, -1.0), (.85, -.4), (.62, .4), (.45, 1.0), (.36, 1.3), (0, 1.35)]
    g = Group([lathe(pr, lambda t, s, P: mix('#26092e', '#451452', .5 + .4 * noise(P, 1, 2)), mat(rough=.1, coat=1.), nv=90)])
    g.append(lathe([(.62, .72), (.5, 1.05), (.36, 1.38), (.12, 1.5), (0, 1.5)], '#5f8a34', MATTE(),
                   lambda t, s, r, z: (r * 1.04, z + .3 * (np.abs(np.cos(2.5 * t)) - .3) * (1 - s) ** 2)))
    g.append(put(stem(.55, .09, .15, '#567f2e'), (0, 0, 1.42)))
    return [ground(g.put(rot=(0, 80, 28)))]


def mushroom_one(R=1.):
    cap = lathe([(0, .85), (.5, .78), (.92, .4), (1.02, .05), (.9, -.08), (.6, .04), (.3, .08)],
                lambda t, s, P: mix('#f3e8d8', '#cdb193', .3 + .4 * noise(P, 3, 2) + .5 * step(.55, .8, s)), mat(rough=.5, sss=.3))
    st = lathe([(.33, .12), (.3, -.3), (.36, -.7), (.3, -.8), (0, -.82)], '#f2e9da', mat(rough=.6, sss=.3))
    return Group([cap, st]).put(s=R)


def mushroom():
    def R(t):
        x, y = np.cos(t), np.sin(t)
        return np.where(y > -.05, 1 / np.sqrt(x ** 2 + (y / .85) ** 2 + 1e-9), np.minimum(.95 / np.abs(y * 1.12 + 1e-9), .36 / np.abs(x + 1e-9)) .clip(0, 1.0))
    def face(s, t, P):
        g = step(-.1, 0, P[..., 1]) * (1 - step(.12, .2, P[..., 1])) * step(.32, .42, np.abs(P[..., 0]))
        return mix(mix('#fbf5e8', '#e0cdb0', step(.93, .98, s)), '#8a6242', g)
    h = Group([disk(R, face, mat(rough=.5, sss=.3), z=.12), disk(R, '#e8d9c0', mat(rough=.5), z=lambda s, t, P: .12 - .3 * np.sqrt(np.clip(1 - s ** 4, 0, 1)))])
    return [ground(mushroom_one().put(rot=(0, 10, 0))).put((-.6, .45, 0)), ground(h.put(rot=(60, 0, 12), s=.9)).put((.85, -.55, 0))]


def corn():
    k = ball(lambda P: mix('#f6c21c', '#fbd94e', P[..., 2] * 4 + .4), mat(rough=.2, sss=.4, coat=.5), (.115, .13, .12), nu=14, nv=10)
    g = Group([tube([(-1.6, 0, 0), (1.5, 0, 0)], [.42, .46, .4, .1], '#e8c85a', MATTE())])
    for i in range(30):
        x = -1.5 + i * .105
        r = .47 * (1 - max(0, (x - .2) / 1.75) ** 2.4)
        for j in range(16):
            a = j * tau / 16 + (i % 2) * .05
            g.append(put(dup(k), (x, 0, 0), (0, 0, 0)))
            put(g[-1], (0, -r * math.sin(a), r * math.cos(a)))
            sc = .55 + .45 * r / .47
            g[-1].matrix_basis = Matrix.Translation((x, r * math.cos(a), r * math.sin(a))) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Scale(sc, 4)
    bpy.data.objects.remove(k)
    for a, b in ((-28, .1), (24, .12), (-6, -.25), (50, .05)):
        l = leaf(2.6, .42, '#8dbb4c', '#c3d98c', cup=.9, bend=b, tip=.7, nveins=0)
        g.append(put(l, (-1.75, 0, -.25), (0, 0, a)))
    g.append(tube([(-1.6, 0, 0), (-2.1, 0, 0)], [.3, .2, .22], '#a9c46a', MATTE()))
    return [ground(g.put(rot=(0, 0, 28)))]


# ---------- herbs ----------
def fan(R, col, seed=0, lobes=5, curl=.0, teeth=.16):
    """A cilantro or parsley leaf: a fan of toothed lobes, stalk at the origin."""
    def out(t):
        a = np.angle(np.exp(1j * t))
        L = .5 + .5 * np.abs(np.cos(lobes / 2 * a)) ** .6
        L = L * (1 + teeth * np.cos(lobes * (3 if teeth < .1 else 5) * a))
        return R * L * (.35 + .65 * step(-.1, .7, (np.cos(a) + 1) / 2))
    def z(s, t, P): return .12 * R * s ** 2 * np.cos(3 * t + seed) + curl * R * s ** 2 * np.sin(17 * t + seed)
    def c(s, t, P): return mix(col, '#a8cc6c', .4 * np.exp(-(np.sin(lobes / 2 * np.angle(np.exp(1j * t))) * s / .08) ** 2) + .15 * noise(P, 4, seed))
    o = disk(out, c, LEAF(), z=z, nr=26, nt=150)
    return put(o, (R * .3, 0, 0))


def cilantro_leaf(R, col, seed=0):
    """Flat and deeply cut: three lobes, each split into three rounded teeth."""
    d = math.radians
    lobes = [(c + k, L * (1 if k == 0 else .8), 13) for c, L in ((0, 1.), (78, .84), (-78, .84)) for k in (0, 19, -19)]
    def out(t):
        a = np.angle(np.exp(1j * t))
        r = .1 + .2 * step(-.55, .3, np.cos(a))
        for c, L, w in lobes:
            r = np.maximum(r, L * np.clip(1 - ((a - d(c)) / d(w)) ** 2, 0, 1) ** .38)
        return R * r
    def z(s, t, P): return .1 * R * s ** 2 * np.cos(2 * t + seed) + .05 * R * np.sin(9 * P[..., 0] / R + seed) * s
    def c(s, t, P):
        a = np.angle(np.exp(1j * t))
        vein = sum(np.exp(-((a - d(c)) * s / .035) ** 2) for c in (0, 78, -78))
        return mix(col, '#b9dc84', .55 * vein * (1 - .6 * s) + .12 * noise(P, 4, seed))
    return put(disk(out, c, LEAF(), z=z, nr=22, nt=320), (R * .1, 0, 0))


def bunch(leafs, col, n=14, spread=1., seed=1, face=0):
    """Tied stalks that fan out. face: how far the leaves turn towards the camera, in degrees."""
    g = Group()
    r = np.random.default_rng(seed)
    for i in range(n):
        a = (i / (n - 1) - .5) * 1.5 * spread + r.normal() * .06
        L = r.uniform(1.5, 2.35) * (1 - .18 * abs(a))
        x, y, z = L * math.sin(a), L * math.cos(a), r.uniform(.12, .75)
        g.append(tube([(a * .12, -1.3, .1 + z * .1), (a * .1, -.4, .16), (x * .5, y * .45 - .2, z * .75), (x, y - .4, z)], [.045, .04, .03, .02], '#7fae44', MATTE(), nv=8, n=24))
        for k in range(3):
            g.append(put(leafs(i * 3 + k), (x * (1 - .06 * k), y - .4 - .16 * k, z + .02 + .001 * face * k), (r.uniform(-28, 28), r.uniform(-22, 12), 90 - math.degrees(a) + (k - 1) * 62)))
            if face:  # turn it about its own stalk
                at = Vector((x * (1 - .06 * k), y - .4 - .16 * k, z + .02))
                g[-1].matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(math.radians(face), 4, 'X') @ Matrix.Translation(-at) @ g[-1].matrix_basis
    g.append(tube([(-.16, -.5, .16), (0, -.52, .3), (.16, -.5, .16), (0, -.48, .03), (-.16, -.5, .16)], .035, '#e9dcc0', MATTE(), nv=8))
    return [ground(g)]


def cilantro(): return bunch(lambda i: cilantro_leaf(.62 + .08 * (i % 3), ('#3f9430', '#55a83a', '#6fb848')[i % 3], i), '', n=11, spread=1.1, face=38)
def parsley(): return bunch(lambda i: fan(.44 + .05 * (i % 3), '#1f611f' if i % 2 else '#2d7526', i, 7, .3), '#2a6', n=20, seed=4)


def basil_sprig(R=1.):
    """Broad, glossy, domed leaves in crossed pairs, smaller and paler towards the top."""
    g = Group([tube([(0, 0, -.5), (.02, 0, .2), (0, 0, .8)], [.08, .06, .03], '#8fb552', MATTE())])
    m = mat(rough=.24, sss=.25, rad=(.4, 1, .2), sscale=.06, coat=.45)
    for lay, (n, L, el, z, col) in enumerate([(2, 1.55, 6, 0, '#2c7d24'), (2, 1.4, 0, .16, '#38902c'), (2, 1.05, -20, .42, '#48a234'),
                                              (2, .74, -34, .56, '#5cb03e'), (2, .44, -56, .7, '#80c653')]):
        for i in range(n):
            l = leaf(L * rng.uniform(.95, 1.05), .4 * L, col, '#a9d374', cup=-.32, bend=.24, seed=i + lay, nveins=4, broad=.6, quilt=.1, m=m)
            g.append(put(l, (0, 0, z), (rng.uniform(-8, 8), el + rng.uniform(-4, 4), i * 360 / n + 18 + lay * 90 + rng.uniform(-7, 7) - 28 * (lay > 1))))
    return g.put(s=R)


def basil():
    m = mat(rough=.24, sss=.25, rad=(.4, 1, .2), sscale=.06, coat=.45)
    loose = leaf(1.05, .4, '#3a8f2c', '#a9d374', cup=-.3, bend=.12, broad=.6, quilt=.1, nveins=4, m=m)
    return [ground(basil_sprig().put(rot=(20, 0, 0))), ground(put(loose, (0, 0, 0), (0, 0, -20))).put((.75, -1.45, 0))]


def mint():
    """Crinkled, saw-edged leaves in crossed pairs, with the tip of the sprig towards us."""
    g = Group([tube([(0, 0, -1.5), (.05, 0, -.5), (0, 0, .5)], [.075, .065, .04], '#7d8a4a', MATTE())])
    m = mat(rough=.5, sss=.25, rad=(.4, 1, .2), sscale=.06, coat=.05)
    for lay, (L, el, z, col) in enumerate([(1.25, 14, -.72, '#2b8442'), (1.3, 6, -.3, '#35954c'), (1.08, -8, .05, '#44a75a'), (.74, -24, .3, '#60bb6c'), (.42, -46, .46, '#8bd18c')]):
        for i in range(2):
            l = leaf(L * rng.uniform(.95, 1.05), .31 * L, col, '#a5dcae', cup=.28, bend=.2, serr=.16, ruffle=.05, seed=i + 2 * lay, nveins=8, broad=.7, teeth=15, quilt=.2, nu=150, m=m)
            g.append(put(l, (0, 0, z), (rng.uniform(-8, 8), el + rng.uniform(-4, 4), 180 * i + 12 + 90 * lay + rng.uniform(-6, 6))))
    return [ground(g.put(rot=(40, 0, 0)))]


# ---------- bowls ----------
def heap(col, R=1., H=.62, peak=.72, rough=.95, grain=.03, m=None, seed=2):
    b = bowl(R, H)
    def z(s, t, P): return .66 * H + peak * R * (np.sqrt((1 - s) ** 2 + .012) - .11) * .9 + grain * noise(P, 5, seed, 5) * (1 - s ** 6) + .03 * noise(P, 1.6, seed)
    h = disk(.875 * R, col, m or mat(rough=rough, bump=.6, bscale=40, spec=.15), z=z, nr=110, nt=200)
    return Group([b, h])


def bowl_of(objs, n, size, R=1.15, H=.6, h=.55, tilt=180):
    return [Group([bowl(R, H), pile(objs, R * .92, n, h, .62 * H + .25 * size, size, tilt, keep=.84, floor=lambda r: .3 * (r / R) ** 3)])]


def powder(c1, c2, **k): return [heap(lambda s, t, P: mix(c1, c2, .5 + .6 * noise(P, 7, 5, 5)), grain=.055, **k)]
def paprika(): return powder('#c23a10', '#9c220a')
def turmeric(): return powder('#e8a00c', '#cc7d06')
def flour(): return powder('#f6edda', '#e6d8bd', R=1.1, peak=.95)


def cumin():
    def seed(c): return tube([(-.13, 0, 0), (0, .012, 0), (.13, 0, 0)], lambda t: .036 * np.sin(pi * np.clip(t, .03, .97)) ** .6,
                              lambda t, a, P: mix(c, '#e2c48a', step(.55, .9, np.sin(a * 5))), mat(rough=.6), nv=20, n=14)
    out = bowl_of([seed('#9a6a32'), seed('#855626'), seed('#ae8042')], 330, .1, R=1., H=.55, h=.5, tilt=28)
    for i in range(16):
        o = seed('#94632c')
        out.append(put(o, (rng.uniform(-.1, 1.4), rng.uniform(-1.55, -1.12), .04), (0, 0, rng.uniform(0, 360))))
    return out


def oregano():
    f = [leaf(.17, .06, c, c, cup=.5, bend=.2, m=mat(rough=.85)) for c in ('#6d7a3c', '#87904c', '#59672f', '#9a9a5c')]
    return bowl_of(f, 330, .09, R=1., H=.55, h=.55, tilt=45)


def yeast():
    g = [ball(c, mat(rough=.7), (.05, .038, .038), nu=10, nv=8) for c in ('#c9a26a', '#b58a50', '#d8b780')]
    b = box(.5, .5, .32, lambda P: mix('#e0cba4', '#cdb486', .5 + .5 * noise(P, 3, 2)), mat(rough=.8, bump=.4, bscale=14), .05, .03, 4)
    return bowl_of(g, 620, .07, R=1., H=.5, h=.4) + [ground(put(b, rot=(0, 0, 24))).put((1.0, -1.15, 0))]


def baking_powder():
    pr = [(0, 0), (.8, 0), (.82, .02), (.82, 1.3), (.86, 1.34), (.8, 1.36), (.78, 1.3), (.78, .9)]
    t = lathe(pr, lambda t, s, P: mix('#d8322a', '#f7f2e4', step(.35, .36, P[..., 2]) * (1 - step(1.0, 1.01, P[..., 2]))), mat(rough=.3, coat=.4), raw=False, nv=300)
    h = disk(.79, '#fbfaf5', mat(rough=.95, bump=.5, bscale=40), z=lambda s, t, P: 1.12 + .28 * (1 - s) + .04 * noise(P, 4, 1, 4))
    return [Group([t, h]), spoon_of('#fbfaf5').put((.25, -1.25, 0), (0, 0, -12))]


def spoon(col=None, m=None, L=2.):
    m = m or steel()
    col = col or '#d8dade'
    bw = disk(lambda t: .42 * (1 + .28 * np.cos(t) ** 2), col, m, z=lambda s, t, P: -.17 * (1 - s ** 2))
    s = bw.modifiers.new('s', 'SOLIDIFY')
    s.thickness = .03
    h = tube([(.5, 0, 0), (.9, 0, .12), (L * .7, 0, .16), (L + .5, 0, .1)], [.07, .05, .06, .1], col, m, flat=.35)
    return Group([bw, h])


def spoon_of(c):
    g = spoon()
    g.append(disk(lambda t: .38 * (1 + .28 * np.cos(t) ** 2), c, mat(rough=.95, bump=.5, bscale=40), z=lambda s, t, P: .16 * (1 - s ** 2) - .02))
    return ground(g)


def sugar():
    g = Group()
    m = mat(rough=.6, sss=.3, bump=1., bscale=34)
    for x, y, z, a in [(-.75, .1, 0, 12), (.35, .45, 0, -8), (.2, -.75, 0, 30), (-.2, .15, .78, 20), (1.2, -.5, 0, 55)]:
        g.append(put(box(.42, .42, .38, '#ffffff', m, .05, .012, 9), (x, y, z + .39), (0, 0, a)))
    return [g]


def beans(c1, c2, size=(.16, .1, .09), n=150, rough=.18, **k):
    o = [ball(lambda P, c=c: mix(c, c2, .3 + .4 * noise(P, 8, 2)), mat(rough=rough, coat=.5, sss=.1), size, .012, 5, i, 20, 14) for i, c in enumerate((c1, c1, c2))]
    return bowl_of(o, n, .16, **k)


def black_beans(): return beans('#1b1420', '#2f2230')
def lentils(): return beans('#8a5a2a', '#6d6a30', (.105, .105, .045), 300, .4)
def green_peas(): return beans('#5fae2c', '#7cc444', (.14, .14, .14), 130, .25)
def rice(): return bowl_of([ball(c, mat(rough=.35, sss=.4), (.1, .032, .032), nu=12, nv=10) for c in ('#fbf7ea', '#f4ecd6')], 420, .085, tilt=60)


def chickpea(i):
    """Round, with a little beak and a crease running back from it."""
    a = np.linspace(0, pi, 34)
    T, A = np.meshgrid(np.linspace(0, tau, 48, endpoint=False), a, indexing='ij')
    N = np.stack([-np.cos(A), np.sin(A) * np.cos(T), np.sin(A) * np.sin(T)], -1)
    x, y = N[..., 0], N[..., 1]
    crease = np.exp(-(y / .13) ** 2) * step(-.75, .1, x) * (1 - step(.8, .95, x))
    r = 1 + .34 * np.exp(-(1 - x) / .045) - .2 * crease + .035 * noise(N, 2.2, i)
    c = mix(mix('#f0d29a', '#dcb06a', .5 + .5 * noise(N, 3, i)), '#a8743a', .8 * crease + .6 * step(.965, 1, x))
    return grid(N * (r * .172)[..., None] * np.array([1.04, 1, .95]), c, mat(rough=.42, sss=.25, coat=.2), cu=True)


def chickpeas(): return bowl_of([chickpea(1), chickpea(2), chickpea(3)], 66, .22)


def olives():
    def o(c1, c2):
        def hole(P): return mix(mix(c1, c2, .5 + .5 * noise(P, 3, 2)), '#1c1a0c', step(.243, .25, P[..., 0]))
        return ball(hole, mat(rough=.14, coat=.8), (.26, .19, .19), nu=40, nv=60)
    a = [o('#6f7a22', '#8f9a34'), o('#2a1626', '#44203a'), o('#7d8428', '#9aa23c')]
    return bowl_of(a, 52, .26, h=.5)


def peanuts():
    def shell():
        return tube([(-.42, 0, 0), (0, .03, 0), (.42, 0, 0)], lambda t: .2 * (1 - (2 * t - 1) ** 8) ** .5 * (1 - .24 * np.exp(-((t - .5) / .16) ** 2)) + .001,
                    lambda t, a, P: mix('#d9a862', '#a8743a', .45 + .4 * np.cos(9 * a) * np.cos(t * 34)), mat(rough=.75, bump=.9, bscale=9), nv=40, n=40)
    g = Group()
    for x, y, a, z in [(-.6, .4, 20, 0), (.3, .5, -35, 0), (-.25, -.15, 80, 0), (.65, -.05, 10, 0), (.0, .25, -10, .32), (-.75, -.5, -30, 0)]:
        g.append(put(shell(), (x, y, .2 + z), (rng.uniform(0, 360), 0, a), 1.25))
    for x, y in [(.35, -.75), (.75, -.6), (.1, -.95), (.62, -.98)]:
        g.append(put(ball(lambda P: mix('#e3bd84', '#c98f50', .5 + .5 * noise(P, 4, 1)), mat(rough=.4, sss=.2), (.2, .13, .13), nu=24, nv=16), (x, y, .13), (0, 0, rng.uniform(0, 180))))
    return [g]


# ---------- dairy ----------
def mozzarella():
    c = lambda P: mix('#f8f2e2', '#ece0c6', .4 + .4 * noise(P, 2, 3))
    m = mat(rough=.2, sss=.6, rad=(1, .8, .6), sscale=.2, coat=.7)
    b = ball(c, m, (1, .95, .74), .03, 2, 3)
    cut = lambda: lathe([(0, -.1), (.5, -.1), (.63, -.06), (.66, 0), (.63, .06), (.5, .1), (0, .1)], lambda t, s, P: c(P), m,
                        lambda t, s, r, z: (r * (1 + .03 * np.cos(2 * t) + .02 * np.cos(5 * t)), z), nv=40)
    s = [ground(put(cut(), rot=(6 * (i > 0), -9 * (i > 0), 50 * i))).put((.02 + .46 * i, -1.0 + .13 * i, .13 * i)) for i in range(3)]
    return [ground(b).put((-.5, .45, 0))] + s


def wedge(col, m, wob=.0, h=.42, ang=.62, L=2.1, f=4):
    def warp(P):
        r = (P[:, 0] + 1) / 2 * L + .06
        a = P[:, 1] * ang * (1 - .0 * P[:, 0])
        return np.stack([r * np.cos(a), r * np.sin(a), P[:, 2]], -1)
    return box(1, .5, h, col, m, .045, wob, f, 3, 46, warp)


def parmesan():
    def c(P):
        rind = step(.86, .92, P[:, 0])
        body = mix('#f6e0a0', '#e6c06a', .5 + .6 * noise(P, 6, 2, 4))
        body = mix(body, '#fff6d8', step(.55, .8, noise(P, 13, 8, 2)))  # the little white crystals
        return body * (1 - rind[:, None]) + mix('#b9822f', '#8f5a1c', .5 + .6 * noise(P, 4, 9)) * rind[:, None]
    m = mat(rough=.6, sss=.2, bump=1., bscale=9)
    g = [ground(put(wedge(c, m, .045, .52, .5), rot=(0, 0, 14))).put((-1.05, .1, 0))]
    crumb = lambda P: mix('#f6e0a0', '#e6c06a', .5 + .5 * noise(P, 9, 4))
    for i, (x, y, k) in enumerate([(-.75, -.75, .2), (-.3, -1.0, .14), (-1.15, -.6, .1), (.1, -.85, .08), (-.62, -1.12, .07), (.32, -1.02, .1)]):
        g.append(put(box(k, k * .8, k * .7, crumb, m, .02, .05, 6, i, 14), (x, y, k * .7), (0, 0, rng.uniform(0, 360))))
    return g


def cheddar():
    m = mat(rough=.35, sss=.4, sscale=.12, coat=.15)
    c = lambda P: mix('#f59a1c', '#ee8610', .5 + .4 * noise(P, 2, 2))
    b = ground(put(box(1.1, .62, .55, c, m, .05, .01), rot=(0, 0, 22))).put((-.2, .45, 0))
    return [b] + [ground(put(box(.6, .5, .05, c, m, .03, .012, 2, i), rot=(3, 0, 14 + 16 * i))).put((.5 + .1 * i, -.95 + .1 * i, .1 * i)) for i in range(3)]


def feta():
    m = mat(rough=.7, sss=.35, rad=(1, .9, .8), bump=1., bscale=8)
    c = lambda P: mix('#fdfcf6', '#ebe6d6', step(.2, 1.1, noise(P, 6, 5, 4)))
    g = [ground(put(box(.95, .7, .45, c, m, .06, .05, 5), rot=(0, 0, 20))).put((-.3, .4, 0))]
    for i, (x, y, k) in enumerate([(.75, -.65, .27), (.15, -.95, .22), (1.2, -.2, .2), (-.55, -.85, .17), (.55, -1.2, .12), (1.1, -.9, .1)]):
        g.append(put(box(k, k, k * .9, c, m, .05, .05, 6, i, 14), (x, y, k * .9), (0, 0, rng.uniform(0, 90))))
    return g


def butter():
    m = mat(rough=.3, sss=.5, rad=(1, .7, .3), sscale=.15)
    d = box(1.75, 1.05, .07, lambda P: mix(WHITE, COBALT, step(.93, .94, np.maximum(np.abs(P[:, 0]) / 1.75, np.abs(P[:, 1]) / 1.05 * .97))), ENAMEL(), .07, n=120)
    g = [put(d, (0, 0, .07)), put(box(.85, .5, .42, '#fbdc68', m, .06, .012), (-.45, .05, .58))]
    for i in range(3):
        g.append(put(box(.07, .5, .42, '#fbdc68', m, .04, .012, 2, i), (.62 + .3 * i, .05, .46 - .1 * i), (0, 20 + 27 * i, 0)))
    return [Group(g).put(rot=(0, 0, 14))]


def cream_top(c, R, swirl=.0):
    def z(s, t, P): return swirl * (np.sin(3.2 * tau * s - t) * .5 + .5) * (1 - s ** 3) + swirl * 1.6 * np.exp(-(s / .14) ** 2)
    return disk(R, c, mat(rough=.22, sss=.5, rad=(1, .9, .7), sscale=.15, coat=.4), z=z, nr=120, nt=200)


def yogurt(): return [Group([bowl(1.15, .75), put(cream_top('#fdfcf7', 1.08, .15), (0, 0, .62))])]


def cream():
    pr = [(0, 0), (.62, 0), (.8, .2), (.84, .6), (.62, 1.15), (.58, 1.4), (.68, 1.62), (.7, 1.66), (.64, 1.66), (.52, 1.4), (.55, 1.2)]
    def mod(t, s, r, z):
        k = np.exp(-((np.angle(np.exp(1j * (t - pi)))) / .33) ** 2) * step(1.25, 1.65, z)
        return r + .3 * k, z + .1 * k
    j = lathe(pr, lambda t, s, P: mix(WHITE, COBALT, step(1.58, 1.6, P[..., 2])), ENAMEL(), mod, nu=160, nv=200)
    h = tube([(.6, 0, 1.4), (1.1, 0, 1.38), (1.22, 0, .95), (.8, 0, .5)], [.08, .075, .075, .08], WHITE, ENAMEL(), flat=.7)
    return [Group([j, h, put(cream_top('#fff6df', .62), (0, 0, 1.45))]).put(rot=(0, 0, 25))]


# ---------- pantry, meat, fish ----------
def spaghetti():
    g = Group()
    m = mat(rough=.4, sss=.2)
    for i in range(95):
        r, a = .42 * math.sqrt(i / 95), i * 2.39996
        y, z = r * math.cos(a), r * math.sin(a)
        f = 1.75
        g.append(tube([(-2, y * f + rng.normal() * .03, z * 1.2), (-.0, y * .8, z * .8), (2, y * f + rng.normal() * .03, z * 1.2)], .031, '#efc25c' if i % 3 else '#e4b248', m, nv=8, n=16))
    a = np.linspace(0, tau, 24)
    g.append(tube([(0 + .03 * math.sin(3 * q), .38 * math.cos(q), .38 * math.sin(q)) for q in a], .05, COBALT, MATTE(), nv=10, n=60))
    return [ground(g.put(rot=(0, 0, 32)))]


def honey():
    pr = [(0, .04), (.7, .04), (.84, .2), (.86, 1.0), (.7, 1.25), (0, 1.25)]
    gl = lathe([(0, 0), (.75, 0), (.92, .18), (.94, 1.05), (.76, 1.35), (.76, 1.62), (.8, 1.65), (.72, 1.65), (.7, 1.35), (.865, 1.03), (.85, .2), (.7, .05), (0, .05)], '#ffffff',
               mat(rough=.02, trans=1., ior=1.45), nv=160)
    h = lathe(pr, lambda t, s, P: mix('#c96500', '#f59b0c', P[..., 2] / 1.3), mat(rough=.08, coat=.6), nv=60)
    d = Group([tube([(0, 0, .7), (0, 0, 2.9)], .06, '#b57a3c', MATTE())])
    dip = lathe([(.0, 0), (.2, .02), (.3, .3), (.2, .6), (0, .62)], '#c08444', MATTE(), lambda t, s, r, z: (r * (.72 + .28 * (np.sin(z * 62) > 0)), z), nv=140)
    d.append(put(dip, (0, 0, .4)))
    return [Group([gl, h, d.put((.05, 0, .3), (0, 17, 0))])]


def chicken():
    def one():
        pr = [(0, -1.0), (.45, -.92), (.82, -.4), (.78, .15), (.45, .75), (.24, 1.2), (.17, 1.45)]
        c = lambda t, s, P: mix(mix('#d98a34', '#a34e12', .5 + .6 * noise(P, 2, 3, 4)), '#7a3208', step(.6, 1.2, noise(P, 4, 7)))
        return Group([lathe(pr, c, mat(rough=.25, sss=.2, coat=.6, bump=.35, bscale=11), lambda t, s, r, z: (r * (1 + .05 * np.cos(2 * t) + .02 * noise(np.stack([np.cos(t) * r, np.sin(t) * r, z], -1), 4, 1)), z)),
                      tube([(0, 0, 1.3), (0, 0, 2.0)], [.13, .11, .13], '#f3e6d0', MATTE()), put(ball('#f3e6d0', MATTE(), (.17, .15, .14)), (.08, 0, 2.05)), put(ball('#f3e6d0', MATTE(), (.17, .15, .14)), (-.09, 0, 2.03))])
    return [ground(one().put(rot=(0, 78, 35))).put((-.6, .1, 0)), ground(one().put(rot=(0, 80, -8), s=.95)).put((-.35, -1.15, 0))]


def bacon():
    g = []
    for i in range(3):
        nu, nv = 120, 40
        U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
        P = np.stack([U * 1.8, V * .36 + .05 * np.sin(U * 5 + i), .13 * np.sin(U * 9 + i * 2 + V * .5) + .05 * V * np.sin(U * 13)], -1)
        st = np.sin(V * 7 + .9 * noise(P * [.5, 1, 1], 1.4, i + 3) * 2 + 1)
        c = mix(mix('#a5281a', '#7e1a10', .5 + .5 * noise(P, 3, 8)), '#f2c49a', step(.15, .55, st))
        o = grid(P, c, mat(rough=.2, sss=.2, coat=.6))
        s = o.modifiers.new('s', 'SOLIDIFY')
        s.thickness = .06
        g.append(ground(put(o, rot=(0, 0, 22 + 4 * i))).put((0, .75 - .75 * i, 0)))
    return g


def pepperoni_face(s, t, P):
    fat = step(.3, .62, sum(noise(P, f, f, 1) for f in (17, 21, 26, 31)) / 1.9)
    c = mix(mix('#b02a16', '#cf4526', .5 + .5 * noise(P, 6, 1)), '#f3bd98', fat * .85)
    return mix(c, '#7d180d', step(.93, .985, s))


def pepperoni_slice(R=.42, cup=.0, th=.03, baked=0.):
    c = lambda s, t, P: mix(pepperoni_face(s, t, P), '#7a1d0c', baked * (.25 + .6 * step(.7, 1., s)))
    o = disk(R, c, mat(rough=.22, sss=.2, coat=.6), z=lambda s, t, P: cup * s ** 3 + .006 * noise(P, 20, 2), nr=60, nt=90)
    m = o.modifiers.new('s', 'SOLIDIFY')
    m.thickness = th
    return o


def pepperoni():
    skin = lambda t, a, P: mix(mix('#8f2414', '#6a150c', .5 + .6 * noise(P * [.4, 1, 1], 4, 2, 4)), '#e8cfc0', .55 * step(.35, .9, noise(P, 5, 7, 4)))
    b = tube([(-1.7, 0, 0), (0, .06, 0), (1.35, 0, 0)], lambda t: .5 * (1 - (1 - np.clip(t * 7, 0, 1)) ** 2.4) ** .5 + .015 * np.sin(t * 50) * (t > .1), skin,
             mat(rough=.45, coat=.2, bump=.5, bscale=9), nv=56, n=120)
    g = Group([b, put(pepperoni_slice(.5, th=.02), (1.36, 0, 0), (0, 90, 0))])
    out = [ground(g.put(rot=(0, 0, -20))).put((-.2, .5, 0))]
    for i in range(4):
        out.append(ground(put(pepperoni_slice(.5, th=.06), rot=(12 if i else 0, -8 * (i > 0), 40 * i))).put((-.75 + .5 * i, -.62 - .16 * i, .03 * i)))
    return out


def shrimp_one(R=1.):
    a = np.linspace(-.35, 4.0, 14)
    pts = [(.75 * math.cos(q) * (1 + .06 * q), .75 * math.sin(q) * (1 + .06 * q), 0) for q in a]
    col = lambda t, a, P: mix(mix('#f98a5e', '#fbc4a4', .5 + .5 * np.cos(a * 1)), '#e2542c', step(.72, .95, np.abs(np.sin(t * pi * 7))) * .9)
    g = Group([tube(pts, lambda t: (.36 * (1 - t) ** .5 * .9 + .07) * (1 + .05 * np.abs(np.sin(t * pi * 7))) * step(-.06, .06, t), col, mat(rough=.2, sss=.45, coat=.6), nv=28, n=130)])
    e = np.array(pts[-1])
    for k in (-34, 0, 34):
        g.append(put(leaf(.6, .15, '#e2512a', '#f7a07a', cup=.3, bend=.0, tip=1.), tuple(e - [0.02, .0, 0]), (0, 0, -36 + k)))
    return g.put(s=R)


def shrimp():
    return [ground(shrimp_one().put(rot=(8, 0, 60))).put((-.65, .5, 0)), ground(shrimp_one(.95).put(rot=(-6, 0, 200))).put((.8, -.55, 0))]


def salmon():
    def c(P):
        w = P[:, 0] * 5.2 + 1.8 * np.abs(P[:, 1]) + .35 * noise(P, 1.2, 3)
        l = np.exp(-((w % 1 - .5) / .1) ** 2)
        return mix(mix(mix('#f4703c', '#ee5a2a', .5 + .5 * noise(P, 2, 1)), '#fcc3a0', .85 * l), '#6d7a86', 1 - step(-.36, -.33, P[:, 2]))
    b = box(1.5, .75, .42, c, mat(rough=.2, sss=.4, coat=.6), .2, .02, 2, 0, 90, lambda P: P * np.stack([np.ones(len(P)), 1 - .12 * P[:, 0], 1 - .16 * P[:, 0]], -1))
    return [ground(put(b, rot=(0, 0, 24)))]


def ground_beef():
    """A mound of mince: fine strands that all came out of the grinder the same way, flecked with fat."""
    m = mat(rough=.38, sss=.35, coat=.25, bump=.6, bscale=22)
    R, H = 1.3, .8
    dome = lambda x, y: H * max(0, 1 - (x * x + y * y) / R ** 2) ** .6
    g = Group([put(disk(R * .95, '#8f2420', m, z=lambda s, t, P: (H - .08) * np.clip(1 - s * s, 0, 1) ** .6))])
    for i in range(330):
        r, a = 1.22 * math.sqrt((i + .5) / 330), i * 2.39996
        x, y = r * math.cos(a), r * math.sin(a)
        d = .5 + 1.1 * math.sin(1.3 * x + .6) + .9 * math.cos(1.5 * y) + rng.normal() * .22
        k, w, f = rng.uniform(.17, .3), rng.uniform(.02, .06), rng.uniform(0, tau)
        up = rng.uniform(-.01, .07)
        pts = []
        for u in np.linspace(-1, 1, 6):
            px = x + u * k * math.cos(d) - w * math.sin(3.4 * u + f) * math.sin(d)
            py = y + u * k * math.sin(d) + w * math.sin(3.4 * u + f) * math.cos(d)
            pts.append((px, py, dome(px, py) + up - .05 * u ** 4))
        base = ('#c9473f', '#bd3a34', '#d25a50', '#b3302c')[i % 4]
        fleck = lambda t, b, P, base=base, i=i: mix(base, '#f3cfc0', .85 * step(.42, .72, noise(P, 7, i % 9, 2)))
        g.append(tube(pts, [.042, .056, .058, .056, .042], fleck, m, nv=10, n=22))
    return [ground(g)]


def chocolate():
    m = mat(rough=.28, sss=.05, coat=.3)
    def bar(nx, ny):
        g = Group([put(box(nx * .3, ny * .3, .08, '#4a2412', m, .03), (0, 0, .08))])
        for i in range(nx):
            for j in range(ny):
                g.append(put(box(.265, .265, .1, '#552a15', m, .07, n=14), ((i - (nx - 1) / 2) * .6, (j - (ny - 1) / 2) * .6, .2)))
        return g
    return [bar(4, 3).put((-.1, .4, 0), (0, 0, 18)), bar(2, 1).put((.7, -1.15, 0), (0, 0, -14)), bar(1, 1).put((-.45, -1.2, 0), (0, 0, 40))]


def loaf(L=1.5, R=.82):
    def cut(P): return np.exp(-(((P[..., 0] + .35 * P[..., 1]) * 2.1 + .5) % 1 - .5) ** 2 / .02) * step(.35, .7, P[..., 2] / R) * step(1.35, 1.0, np.abs(P[..., 0]))
    def cr(P): return mix(mix('#c87c30', '#8f470f', .45 + .6 * noise(P, 2, 2)), '#f3d59c', cut(P) * .95)
    o = ball(cr, mat(rough=.6, bump=.6, bscale=7), (L, R, R * .85), .03, 3, 4, 120, 160)
    return o


def crumb(s, t, P):
    holes = step(.42, .7, noise(P, 8, 5, 3))
    return mix(mix('#f8e8c4', '#d3ac6c', holes), '#a2591a', step(.94, .975, s))


def toast(t):
    """Outline of a slice: flat base, domed top."""
    x, y = np.cos(t), np.sin(t)
    k = np.where(y < 0, 5., 2.6)
    return 1 / (np.abs(x / 1.02) ** k + np.abs(y / np.where(y < 0, .72, .85)) ** k) ** (1 / k)


def slice_(R=.8, th=.13):
    o = lambda t: R * toast(t)
    m = mat(rough=.85, bump=1., bscale=9)
    return Group([disk(o, crumb, m, z=th), disk(o, crumb, m, z=-th),
                  disk(o, '#a2591a', m, z=lambda s, t, P: th * (2 * step(.97, 1, s) - 1))])


def bread():
    g = [ground(put(loaf(), rot=(0, 0, 24))).put((-.35, .6, 0))]
    g.append(ground(slice_(.8).put(rot=(42, 0, 14))).put((.7, -.75, 0)))
    return g


def plate():
    """The empty enamel plate each found ingredient lands on. Not an ingredient, so not in NAMES."""
    pr = [(0, .04), (1.3, .04), (1.5, .07), (1.98, .3), (2.08, .34), (2.1, .3), (2.06, .26), (1.5, 0), (0, 0)]
    r = lambda t, s, P: mix(WHITE, COBALT, step(1.985, 2.0, np.hypot(P[..., 0], P[..., 1])))
    return [lathe(pr, r, ENAMEL(), nu=160, nv=260)]


def soy_sauce():
    """A bottle, and a small dish to dip in."""
    gl = lathe([(0, 0), (.5, 0), (.6, .12), (.6, 1.5), (.52, 1.85), (.22, 2.25), (.2, 2.6), (.17, 2.6), (.18, 2.25), (.48, 1.85), (.56, 1.5), (.56, .12), (.46, .04), (0, .04)], '#ffffff',
               mat(rough=.03, trans=1., ior=1.45), nv=180)
    liq = lathe([(0, .06), (.53, .06), (.53, 1.5), (.46, 1.8), (0, 1.8)], lambda t, s, P: mix('#2a0d04', '#5a2208', .3 + .2 * noise(P, 2, 3)), mat(rough=.05, coat=.8), nv=60)
    cap = lathe([(0, 2.55), (.27, 2.55), (.29, 2.6), (.29, 2.95), (.2, 3.05), (0, 3.05)], '#d0201a', mat(rough=.3, coat=.5), nv=60)
    dish = Group([bowl(.62, .22), put(disk(.5, '#3a1405', mat(rough=.04, coat=.9)), (0, 0, .16))])
    return [Group([gl, liq, cap]).put((-.35, .2, 0)), dish.put((.75, -.55, 0))]


NAMES = [n for n in '''tomato egg onion red_onion garlic red_bell_pepper green_bell_pepper chili_pepper avocado lime lemon orange apple
carrot potato cucumber zucchini eggplant mushroom corn cilantro parsley basil mint oregano cumin paprika turmeric flour yeast baking_powder
sugar honey mozzarella parmesan cheddar feta butter cream yogurt black_beans chickpeas lentils green_peas rice spaghetti bread olives peanuts
chocolate chicken ground_beef bacon pepperoni shrimp salmon soy_sauce'''.split()]
