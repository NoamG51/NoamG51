"""The cooking styles a dish can have as clues: one short loop each, with no food in it, so a style never gives an ingredient away."""
from scenes import *

SHAPE = (8, 5)
POSTER = {}
FRAMES = {'style_blend': 12, 'style_mix': 16, 'style_roll': 24, 'style_poach': 28, 'style_simmer': 28, 'style_roast': 32}  # the rest loop in 20
RED, STEEL = '#d8321c', '#dfe3e8'
SPOON = ('#d8a468', '#ad7238')


# ---------- shared parts ----------
def held(o, tip, hand):
    """Stand a tool, modelled upright with its tip at the origin, between its work and the hand that holds it."""
    o.location = tip
    o.rotation_euler = (Vector(hand) - Vector(tip)).to_track_quat('Z', 'Y').to_euler()


def slab(hx=3.35, hy=2.05):
    """White marble."""
    def c(P):
        Q = np.stack([.35 * (P[:, 0] + .8 * P[:, 1]), 1.5 * (P[:, 1] - .55 * P[:, 0]), P[:, 2]], -1)  # streaks run one way
        n = noise(Q, .7, 12, 4)
        return mix(mix('#f8f7f3', '#d5dbe5', step(-.1, .9, n)), '#a9b3c4', .55 * np.exp(-((n - .12) / .035) ** 2) * step(-.4, .5, noise(P, .5, 2)))
    return put(box(hx, hy, .16, c, mat(rough=.18, coat=.5), .1, n=220), (0, 0, .16))


def water(R, z, c=('#9ed5e8', '#e2f5fa'), amp=.03, f=.42, alpha=.62):
    """A round of water, or oil, with small waves that join up at the end of the loop."""
    o = disk(R, lambda s, t, P: mix(*c, .5 + .5 * noise(P, 1.2, 5)), mat(rough=.05, coat=1., alpha=alpha), nr=60, nt=120)
    o.location = (0, 0, z)
    v = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)
    waves = [(a, n, rng.uniform(0, tau)) for a, n in ((.3, 1), (1.7, 1), (2.9, 2), (4.4, 1), (5.5, 2))]
    def go(t):
        v[:, 2] = amp * sum(np.sin(tau * (f * n ** .5 * (v[:, 0] * math.cos(a) + v[:, 1] * math.sin(a)) - n * t) + p) for a, n, p in waves) / 3
        o.data.vertices.foreach_set('co', v.ravel())
        o.data.update()
    return go


def pot(R=2.2, H=1.75, col=WHITE, rim=COBALT, inside=WHITE, m=None, ears=True):
    band = lambda t, s, P: mix(mix(col, inside, step(.63, .64, s)), rim, step(.955 * H, .965 * H, P[..., 2]))
    g = Group([lathe([(0, 0), (.93 * R, 0), (R, .12), (R, H), (1.05 * R, 1.03 * H), (1.03 * R, 1.07 * H), (.95 * R, H), (.94 * R, .2), (0, .14)], band, m or ENAMEL(), nu=140, nv=240)])
    for s in (-1, 1) if ears else ():
        g.append(tube([(s * R * .98, -.5, H * .72), (s * (R + .5), -.42, H * .76), (s * (R + .5), .42, H * .76), (s * R * .98, .5, H * .72)], .1, rim, m or ENAMEL()))
    return g


def wooden_spoon(L=3.6):
    return I.spoon(lambda a, b, P: wood(P, *SPOON), mat(rough=.55), L)


# ---------- on the board ----------
def style_chop():
    set_((-.05, -.02, .4), 8.3, 44, -14)
    board(3.35, 2.05)
    return chopping(knife(3.7), loc=(1.85, .8), ang=20, lift=20)


def style_slice():
    """Long strokes with a narrow knife."""
    set_((.12, -.02, .4), 8.3, 44, 14)
    slab()
    k = knife(4.5, .62, RED).rig()
    def go(t):
        a = tau * 2 * t
        d, up = .6 * math.cos(a), max(0., -math.sin(a)) ** 1.5  # drawn back along the marble, lifted on the way forward
        k.location = (-2.15 - .9 * d, 1.3 + .42 * d, BZ + .5 * up)
        k.rotation_euler = (0, math.radians(4 * d), math.radians(155))
    return go


def style_roll():
    set_((0, 0, .45), 8.3, 46, -12)
    slab()
    grain = lambda t, s, P: wood(P[..., [2, 0, 1]] * [1, 1.6, 1.6], '#dcaa6c', '#a96e38')
    p = Group([lathe([(0, -1.75), (.44, -1.75), (.5, -1.66), (.5, 1.66), (.44, 1.75), (0, 1.75)], grain, mat(rough=.4, coat=.25), nv=160)])
    for s in (-1, 1):
        p.append(lathe([(.1, s * 1.7), (.1, s * 1.85), (.17, s * 1.98), (.2, s * 2.3), (.17, s * 2.7), (0, s * 2.76)], RED, mat(rough=.25, coat=.6), nv=60))
    p = p.put(rot=(0, 90, 0)).rig()
    def go(t):
        y = 1.0 * math.sin(tau * t)
        p.location = (0, y, BZ + .5)
        p.rotation_euler = (-y / .5, 0, 0)
    return go


# ---------- in a bowl ----------
def whisk(H=2.1, W=.62):
    u = np.linspace(-1, 1, 41)
    a = np.abs(u)
    r, z = W * np.sin(pi * a ** .62) ** .9 * np.sign(u), H * a ** 1.3
    g = Group([tube(np.stack([r * math.cos(q), r * math.sin(q), z], -1), .032, STEEL, steel(), nv=8, n=90) for q in pi * np.arange(6) / 6])
    g.append(tube([(0, 0, H - .25), (0, 0, H + .1), (0, 0, H + 2.4)], [.1, .13, .16], COBALT, mat(rough=.25, coat=.6)))
    g.append(tube([(0, 0, H - .3), (0, 0, H + .05)], .14, STEEL, steel()))
    return g


def style_mix():
    set_((.1, .2, 1.0), 7.8, 45)
    bowl(2.3, 1.4)
    w = whisk().rig()
    def go(t):
        a = -tau * t
        held(w, (.95 * math.cos(a) - .1, .8 * math.sin(a), .2), (1.7, 1.2, 4.2))
    return go


def masher():
    m, p = steel(), []
    for i in range(5):  # a wire bent to and fro
        x, s = -.92 + .46 * i, 1 - 2 * (i % 2)
        p += [(x, -.5 * s, 0), (x, .5 * s, 0)] + ([(x + .23, .72 * s, 0)] if i < 4 else [])
    g = Group([tube(p, .075, STEEL, m, nv=12, n=220)])
    for s in (-1, 1):
        g.append(tube([(s * .92, s * .5, 0), (s * .95, s * .5, .35), (s * .55, s * .25, 1.15), (0, 0, 1.6)], .075, STEEL, m, n=60))
    g.append(tube([(0, 0, 1.45), (0, 0, 1.7), (0, 0, 2.6), (0, 0, 3.6)], [.12, .19, .17, .21], RED, mat(rough=.25, coat=.6)))
    return g


def style_mash():
    set_((.1, .2, 1.0), 7.8, 45)
    bowl(2.3, 1.4)
    k = masher().put(rot=(0, 0, 25)).rig()
    def go(t):
        h, a = wave(t, 2), tau * t
        b = (.35 * math.cos(a) - .2, .3 * math.sin(a), .22 + .75 * h)
        held(k, b, (b[0] + .9, b[1] + .9, b[2] + 4))
    return go


# ---------- machines ----------
MIX = -1.0


def mixer():
    """A stand mixer. Its bowl stands at (MIX, 0, .38)."""
    m, x = mat(rough=.2, coat=.8), MIX
    put(box(2.25, 1.2, .2, COBALT, m, .18, n=40), (.05, 0, .2))
    put(box(.6, .62, 1.5, COBALT, m, .42, n=40, warp=lambda P: P * np.stack([1.12 - .1 * P[:, 2], 1.05 - .06 * P[:, 2], np.ones(len(P))], -1)), (1.55, 0, 1.75))
    put(box(2.15, .78, .68, COBALT, m, .66, n=60), (.1, 0, 3.4))
    put(box(1.75, .79, .06, STEEL, steel(), .05, n=30), (.1, 0, 3.3))
    put(lathe([(0, .1), (.3, .1), (.36, .04), (.36, -.1)], STEEL, steel()), (-2.02, 0, 3.4), (0, -90, 0))
    put(lathe([(0, .12), (.13, .12), (.16, .06), (.16, -.1)], STEEL, steel()), (1.35, -.74, 3.62), (90, 0, 0))
    put(bowl(1.38, 1.4), (x, 0, .38))
    put(tube([(0, 0, 0), (0, 0, .5)], .26, STEEL, steel()), (x, 0, 2.45))


def style_knead():
    """A stand mixer with its dough hook."""
    set_((-.1, 0, 1.82), 8.7, 26, -24)
    mixer()
    x = MIX
    h = Group([tube([(0, 0, 1.75), (0, 0, 1.45), (.3, 0, 1.2), (.52, .1, .8), (.3, .4, .4), (-.15, .35, .1), (-.4, 0, 0)], [.15, .15, .16, .16, .15, .13, .08], '#b9c0cb', mat(rough=.28, metal=1.), n=90)]).rig()
    def go(t):
        a = tau * t
        h.location = (x + .28 * math.cos(a), .28 * math.sin(a), .72)
        h.rotation_euler = (0, 0, -2 * a)
    return go


def glass():
    """Clear in the middle and bright at the edges, without the noise of real refraction."""
    m = bpy.data.materials.new('glass')
    m.use_nodes = True
    n = m.node_tree
    n.nodes.clear()
    out, both_, clear, shine, face = (n.nodes.new('ShaderNode' + x) for x in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'BsdfAnisotropic', 'LayerWeight'))
    clear.inputs['Color'].default_value = (.97, .99, 1, 1)
    shine.inputs['Roughness'].default_value = .05
    face.inputs['Blend'].default_value = .3
    n.links.new(face.outputs['Fresnel'], both_.inputs[0])
    n.links.new(clear.outputs[0], both_.inputs[1])
    n.links.new(shine.outputs[0], both_.inputs[2])
    n.links.new(both_.outputs[0], out.inputs[0])
    return m


def jar(z):
    """The radius of the blender's jar at a height."""
    return .84 + .32 * np.clip((z - 1.4) / 2.5, 0, 1)


def blender():
    m = mat(rough=.2, coat=.8)
    lathe([(0, 0), (1.3, 0), (1.35, .1), (1.2, .7), (1.0, 1.15), (.9, 1.25), (0, 1.25)], COBALT, m)
    put(lathe([(0, .1), (.3, .1), (.36, .02), (.36, -.2)], STEEL, steel()), (0, -1.22, .55), (82, 0, 0))
    put(box(.035, .02, .15, COBALT, m, .02, n=8), (.04, -1.35, .62), (0, 20, 0))
    lathe([(.86, 1.25), (.86, 1.45), (.8, 1.45)], STEEL, steel())
    z = np.linspace(1.42, 3.95, 40)
    lathe(np.stack([jar(z), z], -1), '#ffffff', glass(), raw=True, nu=120)
    tube([(1.05, 0, 3.65), (1.6, 0, 3.6), (1.72, 0, 3.0), (1.5, 0, 2.2), (.92, 0, 1.95)], .13, COBALT, m, n=70)
    lathe([(0, 4.32), (.35, 4.32), (.42, 4.2), (1.1, 4.16), (1.22, 4.08), (1.22, 3.92), (1.1, 3.88), (0, 3.88)], COBALT, m)


def style_blend():
    """A blender, with water whirling in the jar."""
    set_((.12, 0, 2.08), 8.4, 20, -10)
    blender()
    # the water: a funnel inside a wall, with streaks that turn
    s = np.linspace(0, 1, 60)
    r = np.concatenate([jar(1.45 + 1.75 * s[:40] / s[39]) * .97, jar(3.2) * .97 * (1 - s[1:])])
    h = np.concatenate([1.45 + 1.75 * s[:40] / s[39], 3.2 - 1.2 * (1 - (1 - s[1:]) ** .8) ** 1.6])
    def c(t, u, P):
        q = np.sin(3 * t + 5.5 * P[..., 2] + 2.5 * np.hypot(P[..., 0], P[..., 1])) * .6 + .5 * noise(P, 1.6, 3)
        return mix('#93cfe3', '#ffffff', step(-.45, .8, q))
    w = Group([lathe(np.stack([r, h], -1), c, mat(rough=.1, coat=.8, sss=.2, rad=(.6, .9, 1)), raw=True, nu=120)]).rig()
    def go(t):
        w.rotation_euler = (0, 0, tau * t)
    return go


# ---------- on the stove ----------
def style_saute():
    """A thin film of hot oil, and a pan that never sits still."""
    set_((.3, -.05, .3), 8.6, 50)
    p = pan()
    p.append(disk(2.4, lambda s, t, P: mix('#c08a1e', '#ecc565', .5 + .6 * noise(P, 1.2, 3)), mat(rough=.05, coat=1.), z=.15))
    p = p.rig()
    s = spatula().put(rot=(0, 6, 0)).rig()
    fizz = bubbles(R=2.1, z=.16, n=46, c='#f3dc98')
    def go(t):
        a, q = tau * t, .16 * math.sin(tau * 2 * t)
        p.location = (q * .85, -q * .53, 0)
        s.location = (.8 * math.cos(a) - .2, .75 * math.sin(a), .3)
        s.rotation_euler = (0, 0, math.radians(40 + 14 * math.sin(a)))
        fizz(t)
    return go


def basket(R=1.4, H=.95):
    """A wire basket for frying."""
    m, g = steel(), Group()
    r = lambda z: R * (.84 + .16 * z / H)
    ring = lambda q, z, w: tube([(q * math.cos(a), q * math.sin(a), z) for a in np.linspace(0, tau, 25)], w, STEEL, m, nv=8, n=90)
    for z in np.linspace(0, H, 6):
        g.append(ring(r(z), z, .07 if z == H else .026))
    for a in np.linspace(0, tau, 30, endpoint=False):
        g.append(tube([(r(0) * math.cos(a), r(0) * math.sin(a), 0), (R * math.cos(a), R * math.sin(a), H)], .026, STEEL, m, nv=8, n=4))
    for x in np.linspace(-.85, .85, 9) * r(0):
        y = math.sqrt(r(0) ** 2 - x * x)
        g.append(tube([(x, -y, 0), (x, y, 0)], .022, STEEL, m, nv=6, n=3))
        g.append(tube([(-y, x, 0), (y, x, 0)], .022, STEEL, m, nv=6, n=3))
    g.append(tube([(R * .98, 0, H), (R + .45, 0, H + .3), (R + 1.5, 0, H + .72)], .08, STEEL, m))
    g.append(tube([(R + 1.35, 0, H + .66), (R + 3.4, 0, H + 1.5)], [.17, .2], COBALT, mat(rough=.25, coat=.6)))
    return g


def fryer():
    """A basket in hot, bubbling oil. The oil comes up to z = 1.1."""
    iron = mat(rough=.38, coat=.15, bump=.12, bscale=30)
    pot(2.45, 1.5, '#23262b', '#2c3036', '#23262b', iron)
    oil = water(2.31, 1.1, ('#d08d12', '#f1bb3c'), .05, .5, 1.)
    b = basket().put(rot=(0, 0, 28)).rig()
    f1, f2 = bubbles(R=2.15, z=1.12, n=170, c='#f6cf63'), bubbles(R=2.1, z=1.13, n=70, c='#fbe39a')
    def go(t):
        b.location = (-.1, -.1, .55 + .16 * math.sin(tau * t))
        both(oil, f1, f2)(t)
    return go


def style_fry():
    set_((.35, .1, .95), 8.4, 48)
    return fryer()


def style_simmer():
    set_((.1, .15, 1.1), 8.2, 44)
    pot()
    w = water(2.07, 1.35, ('#79c3dd', '#c4e8f2'), .025, alpha=.42)
    s = wooden_spoon().put(s=1.35).put(rot=(0, -33, 0)).rig()
    b = bubbles(R=1.85, z=1.36, n=30, c='#eef9fb')
    def go(t):
        a = tau * t
        s.location = (.5 * math.cos(a) - .55, .4 * math.sin(a) - .35, .95)
        s.rotation_euler = (0, 0, math.radians(38 + 8 * math.cos(a)))
        both(w, b)(t)
    return go


def slotted(L=3.4):
    """A spoon with slots, to lift things out of water."""
    nr, nt = 70, 200
    s, a = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, tau, nt, endpoint=False), indexing='ij')
    r = s * .72 * (1 + .2 * np.cos(a) ** 2)
    P = np.stack([r * np.cos(a), r * np.sin(a), -.24 * (1 - s ** 2)], -1)
    F = []
    for i in range(nr - 1):
        for j in range(nt):
            q = [(i, j), (i + 1, j), (i + 1, (j + 1) % nt), (i, (j + 1) % nt)]
            x, y = np.mean([P[k][:2] for k in q], 0)
            if min(abs(y - .19 * k) for k in range(-2, 3)) > .05 or abs(x) > .58 * math.sqrt(1 - (y / .72) ** 2):
                F.append([u * nt + v for u, v in q])
    b = mesh(P, F, STEEL, steel())
    b.modifiers.new('s', 'SOLIDIFY').thickness = .04
    return Group([b, tube([(.82, 0, 0), (1.2, 0, .2), (L * .7, 0, .5), (L + .8, 0, .7)], [.11, .08, .09, .15], STEEL, steel(), flat=.45)])


def wide_pan(R=2.6):
    """A shallow enamel pan."""
    band = lambda t, s, P: mix(mix(COBALT, WHITE, step(.5, .51, s)), COBALT, step(.93, .95, P[..., 2]))
    lathe([(0, 0), (.88 * R, 0), (.97 * R, .1), (1.03 * R, .95), (1.06 * R, 1.0), (1.0 * R, 1.02), (.93 * R, .2), (.85 * R, .1), (0, .1)], band, ENAMEL(), nu=160, nv=200)
    put(box(1.3, .24, .1, COBALT, ENAMEL(), .09, n=40), (R + 1.2, 0, .9), (0, -6, 0)).matrix_basis = Matrix.Rotation(math.radians(-32), 4, 'Z') @ Matrix.Translation((R + 1.2, 0, .9)) @ Matrix.Rotation(math.radians(-6), 4, 'Y')


def style_poach():
    """Water that barely moves, in a wide shallow pan."""
    set_((.35, 0, .4), 8.6, 50)
    wide_pan()
    w = water(2.5, .68, amp=.035, f=.3)
    b = bubbles(R=2.2, z=.69, n=12, c='#eef9fb')
    s = slotted().put(rot=(0, -22, 0)).rig()
    def go(t):
        h = wave(t)
        s.location = (-.35, -.2, .62 + .75 * h)
        s.rotation_euler = (math.radians(6 * math.sin(tau * t)), 0, math.radians(38))
        both(w, b)(t)
    return go


def lid_(R):
    return Group([lathe([(0, .62), (.4 * R, .6), (.8 * R, .36), (1.02 * R, .1), (1.06 * R, .02), (1.02 * R, -.02), (.8 * R, .28), (0, .54)], lambda t, s, P: mix(WHITE, COBALT, 1 - step(.1, .12, P[..., 2])), ENAMEL(), nu=140, nv=160),
                  put(ball(COBALT, ENAMEL(), (.3, .3, .2)), (0, 0, .8)), tube([(0, 0, .55), (0, 0, .75)], .12, COBALT, ENAMEL())])


def style_steam():
    """Two tiers, with a lid that rattles."""
    set_((.05, 0, 2.05), 8.8, 27)
    R = 2.05
    pot(R, 1.15)
    def tier(t, s, P):
        q = R * 1.02 * t
        d = 1e9
        for k, z in enumerate((1.62, 1.9, 2.18)):
            u = (q / .36 + .5 * k) % 1 - .5
            d = np.minimum(d, np.hypot(u * .36, P[..., 2] - z))
        return mix('#20262f', STEEL, np.where((s < .5) & (d < .085), 0., 1.))
    lathe([(.9 * R, 1.2), (1.0 * R, 1.26), (1.02 * R, 1.35), (1.02 * R, 2.4), (1.06 * R, 2.44), (1.04 * R, 2.5), (.97 * R, 2.44), (.96 * R, 1.4), (0, 1.4)], tier, mat(rough=.24, metal=1.), nu=900, nv=260)
    lid = lid_(R).rig()
    def go(t):
        lid.location = (.55, .1, 2.78 + .04 * math.sin(tau * 3 * t))
        lid.rotation_euler = (math.radians(4 + 1.5 * math.sin(tau * 2 * t + 1)), math.radians(13 + 2 * math.sin(tau * 3 * t)), 0)
    return go


# ---------- fire ----------
def dim(k, amb):
    """Turn the window light down, so that things can glow."""
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        o.data.energy *= k
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = amb


def coals():
    """A grill: bars at z = 1.44 over glowing coals."""
    dim(.55, .28)
    bpy.context.scene.cycles.transparent_max_bounces = 64
    R = 3.0
    lathe([(0, 0), (.6 * R, .02), (.95 * R, .7), (1.0 * R, 1.35), (1.05 * R, 1.4), (1.03 * R, 1.48), (.97 * R, 1.42), (.92 * R, .75), (.55 * R, .12), (0, .12)],
          lambda t, s, P: mix(COBALT, '#17191d', step(.52, .53, s)), ENAMEL(), nu=140, nv=160)
    hot = lambda k: (lambda P: mix('#1a1412', mix('#ff5a0c', '#ffc23c', step(.4, 1., noise(P, 2.2, k + 5, 4))), step(-.05, .5, noise(P, 2.2, k + 5, 4))))
    pile([ball(hot(i), mat(rough=.95, emit=1.), (.36, .3, .27), .08, 2.5, i, 26, 18) for i in range(5)], 2.45, 56, .3, .72, .2)
    m = mat(rough=.4, metal=.9)
    for y in np.linspace(-.92, .92, 15) * R * .97:
        x = math.sqrt((R * .97) ** 2 - y * y)
        tube([(y, -x, 1.44), (y, x, 1.44)], .062, '#2a2d33', m, nv=10, n=4)
    for y in (-1.1, 1.1):
        x = math.sqrt((R * .97) ** 2 - y * y)
        tube([(-x, y, 1.36), (x, y, 1.36)], .062, '#2a2d33', m, nv=10, n=4)
    old = set(bpy.data.objects)
    f = flames([(r * math.cos(a), r * math.sin(a), rng.uniform(.8, 1.35), rng.uniform(.16, .26)) for r, a in zip(2.3 * np.sqrt(rng.uniform(size=20)), rng.uniform(0, tau, 20))])
    for o in set(bpy.data.objects) - old:
        o.location.z = .75
    gl = [light((sx, sy, 1.2), 1.2, 60, (1, .5, .2), (sx, sy, 5)) for sx, sy in ((-1.2, 0), (1.2, .3))]
    def go(t):
        f(t)
        for i, l in enumerate(gl):
            l.data.energy = 60 * (1 + .25 * math.sin(tau * 2 * t + 2 * i) + .12 * math.sin(tau * 5 * t))
    return go


def style_grill():
    set_((0, 0, .9), 8.4, 48)
    return coals()


def style_bake():
    """The brick oven from the pizza, with an empty tray."""
    def tray():
        put(lathe([(0, 0), (2.0, 0), (2.15, .16), (2.22, .17), (2.18, .1), (2.05, -.03), (0, -.03)], '#3a3f47', mat(rough=.35, metal=.8), nu=140, nv=120), (0, 0, .27))
    return oven(tray, (0, .5, 1.3), 8.2, 21)


def stove(fill, *view, rack=.95):
    """A kitchen oven with a glowing bar. fill() puts something on its rack, at z = rack + .03."""
    bpy.data.objects.remove(set_(*view))
    dim(1., .55)
    X, Z, D = 2.75, 3.0, 3.6
    speck = lambda P: mix('#262b38', '#8f99ad', step(.52, .6, noise(P, 9, 3, 3)))
    wall = mat(rough=.35, coat=.4)
    for h, at in (((X, D / 2, .1), (0, D / 2, -.1)), ((X, D / 2, .1), (0, D / 2, Z + .1)), ((X, .1, Z / 2), (0, D, Z / 2)), ((.1, D / 2, Z / 2), (-X - .1, D / 2, Z / 2)), ((.1, D / 2, Z / 2), (X + .1, D / 2, Z / 2))):
        put(box(*h, speck, wall, .02, n=120), at)
    # the front, with its knobs
    for h, at in (((5, .2, .75), (0, -.2, Z + .75)), ((5, .2, .75), (0, -.2, -.75)), ((1.1, .2, Z / 2), (-X - 1.1, -.2, Z / 2)), ((1.1, .2, Z / 2), (X + 1.1, -.2, Z / 2))):
        put(box(*h, WHITE, ENAMEL(), .08, n=30), at)
    for h, at in (((X + .1, .06, .06), (0, -.42, Z)), ((X + .1, .06, .06), (0, -.42, 0)), ((.06, .06, Z / 2 + .06), (-X, -.42, Z / 2)), ((.06, .06, Z / 2 + .06), (X, -.42, Z / 2))):
        put(box(*h, COBALT, ENAMEL(), .05, n=14), at)
    for x in (-2.4, -1.2, 0, 1.2, 2.4):
        put(lathe([(0, .3), (.22, .3), (.27, .22), (.27, 0)], COBALT, ENAMEL()), (x, -.4, Z + .62), (90, 0, 0))
    m = steel()
    for x in np.linspace(-X + .1, X - .1, 19):
        tube([(x, .1, rack), (x, D - .1, rack)], .028, STEEL, m, nv=8, n=3)
    for y in (.12, 1.9, D - .15):
        tube([(-X, y, rack - .03), (X, y, rack - .03)], .045, STEEL, m, nv=8, n=3)
    fill()
    # the bar that glows
    p = []
    for i in range(7):
        x, s = -2.25 + .75 * i, 1 - 2 * (i % 2)
        p += [(x, 1.8 - 1.1 * s, .3), (x, 1.8 + 1.1 * s, .3)] + ([(x + .375, 1.8 + 1.45 * s, .3)] if i < 6 else [])
    bar = tube(p, .085, '#ff7a1a', mat(rough=.6, emit=5.), nv=12, n=320)
    gl = light((0, 1.7, .45), 3.6, 150, (1, .42, .15), (0, 1.7, 3))
    light((0, 2.2, 2.9), 2.4, 70, (1, .8, .55), (0, 1.6, 0))  # the oven's lamp
    glow = bar.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    def go(t):
        q = wave(t)
        glow.default_value = .72 + .33 * q
        gl.data.energy = 50 + 70 * q
    return go


def tin():
    m = steel()
    sq = lambda T, S, r, z: (r / (np.abs(np.cos(T)) ** 6 + np.abs(np.sin(T)) ** 6) ** (1 / 6), z)
    put(lathe([(0, 0), (.9, 0), (.97, .06), (1.0, .72), (1.05, .76), (1.03, .82), (.97, .76), (.93, .12), (0, .1)], '#aeb6c2', mat(rough=.34, metal=.9), sq, nu=200, nv=200), (0, 1.75, .99), s=(2.0, 1.3, 1.15))
    for x in np.linspace(-1.7, 1.7, 15):
        tube([(x, .62, 1.72), (x, 1.75, 1.6), (x, 2.88, 1.72)], .03, '#f3f5f8', m, nv=8, n=16)
    for y in (.75, 2.75):
        tube([(-1.8, y, 1.7), (1.8, y, 1.7)], .036, '#f3f5f8', m, nv=8, n=3)
    for s in (-1, 1):
        tube([(s * 2.0, 1.3, 1.75), (s * 2.42, 1.35, 1.83), (s * 2.42, 2.15, 1.83), (s * 2.0, 2.2, 1.75)], .07, STEEL, m)


def style_roast():
    """A roasting tin over the glowing bar."""
    return stove(tin, (0, 0, 1.62), 7.6, 17, -8)


NAMES = ['style_' + n for n in 'chop slice roll mix mash knead blend saute fry simmer poach steam grill roast bake'.split()]
