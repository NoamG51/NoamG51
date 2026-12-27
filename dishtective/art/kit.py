"""Modelling kit: everything in the game's pictures is built from these few shapes.

Meshes are numpy grids with a colour per vertex, so gradients, seeds, veins and
citrus segments are plain functions rather than image textures.
"""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector

pi, tau = math.pi, math.tau
rng = _first = np.random.default_rng(7)


def reset(seed=7):
    global rng
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rng = np.random.default_rng(seed)
    # the other files hold the first one: rewind it, or a scene would depend on what was drawn before it
    _first.bit_generator.state = rng.bit_generator.state
    _mats.clear()


# ---------- colour ----------
def C(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def mix(a, b, t):
    a = C(a) if isinstance(a, str) else np.asarray(a)
    b = C(b) if isinstance(b, str) else np.asarray(b)
    t = np.clip(np.asarray(t, float), 0, 1)[..., None]
    return a * (1 - t) + b * t


def step(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(P, f=1., seed=0, octv=3):
    """Smooth pseudo-noise, about -1..1."""
    r = np.random.default_rng(seed)
    P = np.asarray(P, float)
    out = np.zeros(P.shape[:-1])
    amp = 1.
    tot = 0
    for _ in range(octv):
        s = np.zeros_like(out)
        for _ in range(7):
            d = r.normal(size=3)
            d /= np.linalg.norm(d)
            s += np.sin(P @ d * f * r.uniform(.7, 1.4) * 2 + r.uniform(0, tau))
        out += amp * s / 3.2
        tot += amp
        amp *= .5
        f *= 2.1
    return out / tot


# ---------- materials ----------
_mats = {}


def mat(rough=.5, sss=0., rad=(1, .35, .2), sscale=.15, coat=0., bump=0., bscale=20., trans=0., ior=1.45,
        metal=0., sheen=0., emit=0., spec=.5, alpha=1.):
    key = (rough, sss, rad, sscale, coat, bump, bscale, trans, ior, metal, sheen, emit, spec, alpha)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    n = m.node_tree
    b = n.nodes['Principled BSDF']
    a = n.nodes.new('ShaderNodeAttribute')
    a.attribute_name = 'Col'
    n.links.new(a.outputs['Color'], b.inputs['Base Color'])
    for k, v in {'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Radius': rad, 'Subsurface Scale': sscale,
                 'Coat Weight': coat, 'Coat Roughness': .08, 'Transmission Weight': trans, 'IOR': ior,
                 'Metallic': metal, 'Sheen Weight': sheen, 'Specular IOR Level': spec, 'Alpha': alpha}.items():
        b.inputs[k].default_value = v
    if emit:
        n.links.remove(b.inputs['Base Color'].links[0])
        b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        n.links.new(a.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    if bump:
        co = n.nodes.new('ShaderNodeTexCoord')
        t = n.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = bscale
        t.inputs['Detail'].default_value = 4
        bm = n.nodes.new('ShaderNodeBump')
        bm.inputs['Strength'].default_value = bump
        bm.inputs['Distance'].default_value = .05
        n.links.new(co.outputs['Object'], t.inputs['Vector'])
        n.links.new(t.outputs[0], bm.inputs['Height'])
        n.links.new(bm.outputs['Normal'], b.inputs['Normal'])
    _mats[key] = m
    return m


# ---------- meshes ----------
def mesh(V, F, col='#ffffff', m=None, smooth=True):
    V = np.asarray(V, float).reshape(-1, 3)
    me = bpy.data.meshes.new('o')
    me.from_pydata(V.tolist(), [], [tuple(map(int, f)) for f in F])
    c = np.ones((len(V), 4))
    c[:, :3] = C(col) if isinstance(col, str) else np.asarray(col).reshape(-1, 3)
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', c.ravel())
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(m or mat())
    me.update()
    o = bpy.data.objects.new('o', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def grid(P, col, m, cu=False, cv=False):
    nu, nv = P.shape[:2]
    F = []
    for i in range(nu if cu else nu - 1):
        for j in range(nv if cv else nv - 1):
            i2, j2 = (i + 1) % nu, (j + 1) % nv
            F.append((i * nv + j, i2 * nv + j, i2 * nv + j2, i * nv + j2))
    return mesh(P, F, col, m)


def smooth_path(pts, n):
    p = np.asarray(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    k = len(p) - 3
    for s in np.linspace(0, k, n):
        i = min(int(s), k - 1)
        t = s - i
        a, b, c, d = p[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def lathe(prof, col, m, mod=None, nu=96, nv=64, raw=False):
    """Spin a (radius, height) profile. mod(th, t, r, z) -> r, z. col: hex or f(th, t, P)."""
    pr = np.asarray(prof, float) if raw else smooth_path(prof, nv)
    nv = len(pr)
    th = np.linspace(0, tau, nu, endpoint=False)
    T, S = np.meshgrid(th, np.linspace(0, 1, nv), indexing='ij')
    r = np.broadcast_to(np.maximum(pr[:, 0], 0), T.shape).copy()
    z = np.broadcast_to(pr[:, 1], T.shape).copy()
    if mod:
        r, z = mod(T, S, r, z)
    P = np.stack([r * np.cos(T), r * np.sin(T), z], -1)
    c = col(T, S, P) if callable(col) else col
    return grid(P, c, m, cu=True)


def ball(col, m, scale=(1, 1, 1), wob=0., f=2., seed=0, nu=64, nv=40):
    a = np.linspace(0, pi, nv)
    o = np.stack(np.meshgrid(np.linspace(0, tau, nu, endpoint=False), a, indexing='ij'), -1)
    P = np.stack([np.sin(o[..., 1]) * np.cos(o[..., 0]), np.sin(o[..., 1]) * np.sin(o[..., 0]), -np.cos(o[..., 1])], -1)
    N = P.copy()
    P = P * np.array(scale)
    if wob:
        P = P + N * (wob * noise(P, f, seed))[..., None]
    c = col(P) if callable(col) else col
    return grid(P, c, m, cu=True)


def tube(pts, rad, col, m, nv=16, n=40, flat=1.):
    """Sweep a circle along a path. rad: number, list, or f(t). flat squashes it."""
    p = smooth_path(pts, n) if len(pts) > 2 else np.linspace(pts[0], pts[1], n)
    t = np.linspace(0, 1, n)
    r = rad(t) if callable(rad) else np.interp(t, np.linspace(0, 1, len(rad)), rad) if np.ndim(rad) else np.full(n, rad)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    up = np.array([0, 0, 1.]) if abs(d[0][2]) < .9 else np.array([1., 0, 0])
    P = np.zeros((n, nv, 3))
    a = np.linspace(0, tau, nv, endpoint=False)
    for i in range(n):
        s = np.cross(d[i], up)
        s /= np.linalg.norm(s) + 1e-9
        up = np.cross(s, d[i])
        P[i] = p[i] + r[i] * (np.cos(a)[:, None] * s + flat * np.sin(a)[:, None] * up)
    # closed caps
    P = np.concatenate([np.repeat(p[:1], nv, 0)[None], P, np.repeat(p[-1:], nv, 0)[None]])
    if callable(col):
        TT = np.concatenate([[0], t, [1]])[:, None] * np.ones((1, nv))
        c = col(TT, np.broadcast_to(a, TT.shape), P)
    else:
        c = col
    return grid(P, c, m, cv=True)


def disk(R, col, m, z=0., nr=70, nt=160):
    """Filled outline. R: number or f(th); col: hex or f(s, th, P); z: number or f(s, th, P)."""
    s = np.linspace(0, 1, nr)
    S, T = np.meshgrid(s, np.linspace(0, tau, nt, endpoint=False), indexing='ij')
    r = S * (R(T) if callable(R) else R)
    P = np.stack([r * np.cos(T), r * np.sin(T), np.zeros_like(r)], -1)
    P[..., 2] = z(S, T, P) if callable(z) else z
    return grid(P, col(S, T, P) if callable(col) else col, m, cv=True)


def half(R, depth, skin, face, mskin, mface, zf=None):
    """Half of a fruit, cut side up at z=0."""
    b = disk(R, skin, mskin, z=lambda s, t, P: -depth * np.sqrt(np.clip(1 - s ** 2.2, 0, 1)))
    f = disk(R, face, mface, z=zf or (lambda s, t, P: .012 * depth * (1 - s ** 12)))
    return join([b, f])


def box(hx, hy, hz, col, m, b=.1, wob=0., f=2., seed=0, n=22, warp=None):
    """Rounded box from half sizes. warp(P) bends it afterwards."""
    V, F = [], []
    h = np.array([hx, hy, hz])
    g = np.linspace(-1, 1, n)
    g = np.sign(g) * (1 - (1 - np.abs(g)) ** 1.6)
    for ax in range(3):
        for s in (-1, 1):
            A, B = np.meshgrid(g, g, indexing='ij')
            P = np.zeros((n, n, 3))
            P[..., ax] = s
            P[..., (ax + 1) % 3] = A
            P[..., (ax + 2) % 3] = B
            k = len(V) * n * n
            V.append(P * h)
            for i in range(n - 1):
                for j in range(n - 1):
                    q = (k + i * n + j, k + (i + 1) * n + j, k + (i + 1) * n + j + 1, k + i * n + j + 1)
                    F.append(q if s > 0 else q[::-1])
    P = np.concatenate([v.reshape(-1, 3) for v in V])
    b = min(b, hx, hy, hz)
    inner = np.clip(P, -(h - b), h - b)
    d = P - inner
    L = np.linalg.norm(d, axis=1)[:, None]
    nrm = d / np.maximum(L, 1e-9)
    P = inner + nrm * np.minimum(b, L if b == 0 else b)
    if wob:
        P = P + nrm * (wob * noise(P, f, seed))[:, None]
    c = col(P) if callable(col) else col
    if warp:
        P = warp(P)
    o = mesh(P, F, c, m)
    w = o.modifiers.new('w', 'WELD')
    w.merge_threshold = 1e-4
    return o


def leaf(L=1., W=.4, col='#3f8f35', vein='#9cc56a', cup=.15, bend=.3, ruffle=0., serr=0., tip=1.6, m=None, seed=0, nveins=6, broad=0.,
         teeth=13, quilt=.05, nu=60):
    """Leaf from the origin along +x. broad: an egg-shaped outline this full (try .6) in place of the pointed one."""
    nv = 25
    U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
    w = W * (np.sin(pi * U ** .75) ** .8 * (1 - U ** (3 * tip)) + .015)
    if broad:
        w = W * (np.sin(pi * U ** .66) ** broad * (1 - .55 * step(.8, 1, U)) * step(0, .05, U) + .02)
    if serr:
        w = w * (1 + serr * ((U * teeth) % 1 - .5))
    x = L * U + 0.
    y = V * w
    side = np.abs(np.sin(pi * nveins * (U - .28 * np.abs(V))))
    Q = V * w / W  # cupping fades towards the narrow tip
    z = cup * W * Q ** 2 * 1.4 - bend * L * U ** 2 - .035 * W * (1 - side) ** 2 * (np.abs(V) < .95) * (not broad)
    z += quilt * W * side * (1 - np.abs(V) ** 5 if broad and not serr else 1)  # a smooth edge, unless it has teeth
    if ruffle:
        z += ruffle * W * np.abs(Q) ** 1.5 * np.sin(U * 26 + 3 * np.sign(V) + seed)
    P = np.stack([x, y, z], -1)
    mid = np.exp(-(V * w / (.045 * W + .001)) ** 2)
    c = mix(col, vein, .75 * mid + .32 * (1 - side) ** 5)
    c = c * (1 + .12 * noise(P, 3, seed))[..., None]
    o = grid(P, np.clip(c, 0, 1), m or LEAF())
    s = o.modifiers.new('s', 'SOLIDIFY')
    s.thickness = .012 * L
    return o


def LEAF(): return mat(rough=.38, sss=.25, rad=(.4, 1, .2), sscale=.06, coat=.15)


# ---------- arranging ----------
def put(o, loc=(0, 0, 0), rot=(0, 0, 0), s=1.):
    """Place an object (rotation in degrees), on top of any transform it already has."""
    S = Matrix.Diagonal((*((s,) * 3 if np.isscalar(s) else s), 1))
    R = Matrix.Rotation(math.radians(rot[2]), 4, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 4, 'Y') @ Matrix.Rotation(
        math.radians(rot[0]), 4, 'X')
    o.matrix_basis = Matrix.Translation(Vector(loc)) @ R @ S @ o.matrix_basis
    return o


def dup(o):
    c = o.copy()
    bpy.context.scene.collection.objects.link(c)
    return c


class Group(list):
    """Several objects moved as one."""

    def put(self, *a, **k):
        for o in self:
            o.put(*a, **k) if isinstance(o, Group) else put(o, *a, **k)
        return self

    def flat(self):
        out = []
        for o in self:
            out += o.flat() if isinstance(o, Group) else [o]
        return out

    def dup(self): return Group([dup(o) for o in self.flat()])

    def rig(self):
        """Parent to one empty so it can be animated."""
        e = bpy.data.objects.new('rig', None)
        bpy.context.scene.collection.objects.link(e)
        for o in self.flat():
            o.parent = e
        return e


def join(objs): return Group(objs)


def verts(objs):
    bpy.context.view_layer.update()
    out = []
    for o in objs:
        if o.type != 'MESH':
            continue
        n = len(o.data.vertices)
        a = np.empty(n * 3)
        o.data.vertices.foreach_get('co', a)
        a = a.reshape(-1, 3)[::max(1, n // 1500)]
        M = np.array(o.matrix_world)
        out.append(a @ M[:3, :3].T + M[:3, 3])
    return np.vstack(out)


def ground(g, z=0.):
    """Rest it on the table."""
    g = g if isinstance(g, Group) else Group([g])
    return g.put((0, 0, z - verts(g.flat())[:, 2].min()))


def pile(objs, R, n, h=.5, z0=0., size=.1, tilt=180, keep=.93, floor=None):
    """Heap copies of small things into a dome of radius R. objs are templates, hidden after."""
    out = Group()
    layers = max(2, int(h / size) + 1)
    for l in range(layers):
        k = 1 - l / layers * .97
        cnt = int(n * k)
        for i in range(cnt):
            r = R * math.sqrt((i + .5) / cnt) * k ** .5 * keep
            a = i * 2.39996 + l
            x, y = r * math.cos(a) + rng.normal() * size * .2, r * math.sin(a) + rng.normal() * size * .2
            z = z0 + (floor(r) if floor else 0) + l / (layers - 1) * h * (1 - (r / R) ** 2) + rng.uniform(-.25, .25) * size
            o = dup(objs[rng.integers(len(objs))])
            put(o, (x, y, z), (rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), rng.uniform(0, 360)), rng.uniform(.88, 1.1))
            out.append(o)
    for o in objs:
        bpy.data.objects.remove(o)
    return out


# ---------- kitchenware ----------
WHITE, COBALT = '#f7f6f0', '#1c3fae'


def ENAMEL(): return mat(rough=.16, coat=.6, spec=.6)


def bowl(R=1., H=.55, col=WHITE, rim=COBALT, m=None):
    """Enamel bowl with a blue rim, base at z=0."""
    pr = [(0, 0), (.5 * R, 0), (.78 * R, .3 * H), (.96 * R, .8 * H), (1.03 * R, H), (1.05 * R, 1.03 * H), (1.0 * R, 1.03 * H),
          (.92 * R, .8 * H), (.74 * R, .34 * H), (.46 * R, .08 * H), (0, .08 * H)]
    band = lambda t, s, P: mix(col, rim, step(.955 * H, .965 * H, P[..., 2]))
    return lathe(pr, band, m or ENAMEL(), nu=128, nv=220)


def steel(): return mat(rough=.2, metal=1.)


def wood(P, a='#c98e52', b='#9a5f2c', f=1., seed=3):
    g = noise(P * np.array([.35, 5., 5.]) * f, 1.6, seed, 4)
    return mix(a, b, .5 + .5 * g)


# ---------- light, camera, render ----------
def light(loc, size, power, col=(1, 1, 1), at=(0, 0, 0)):
    d = bpy.data.lights.new('l', 'AREA')
    d.size = size
    d.energy = power
    d.color = col
    o = bpy.data.objects.new('l', d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def studio(k=1., amb=.55):
    """Window light from back left, soft fill from the right."""
    light((-4 * k, 4.5 * k, 6.5 * k), 4 * k, 560 * k * k, (1, .95, .87))
    light((5 * k, -3 * k, 4 * k), 6 * k, 170 * k * k, (.86, .93, 1))
    light((-2 * k, -5 * k, 5 * k), 5 * k, 120 * k * k)
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.95, .97, 1, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = amb


def camera(at, elev=35, dist=20, azim=0, lens=85):
    d = bpy.data.cameras.new('c')
    d.lens = lens
    o = bpy.data.objects.new('c', d)
    bpy.context.scene.collection.objects.link(o)
    e, a = math.radians(elev), math.radians(azim)
    v = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    o.location = Vector(at) + v * dist
    o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o


def frame(objs, elev=35, fill=.86, azim=0):
    """Point the camera so the objects fill the picture."""
    V = verts(objs)
    cam = camera((V.min(0) + V.max(0)) / 2, elev, 14, azim)
    for _ in range(3):
        bpy.context.view_layer.update()
        M = np.array(cam.matrix_world.inverted())
        p = V @ M[:3, :3].T + M[:3, 3]
        q = p[:, :2] / -p[:, 2:3]
        lo, hi = q.min(0), q.max(0)
        c = (lo + hi) / 2
        cam.location += cam.matrix_world.to_3x3() @ Vector((c[0] * 14, c[1] * 14, 0))
        cam.data.angle = 2 * math.atan(max(hi - lo) / 2 / fill)
    return cam


def setup(px, samples, transparent):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.max_bounces = 8
    s.render.film_transparent = transparent
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.render.resolution_x, s.render.resolution_y = px if isinstance(px, tuple) else (px, px)
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    s.render.use_persistent_data = True


def catcher():
    o = mesh([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], '#c8d6e4', mat(rough=.8))
    o.is_shadow_catcher = True
    return o


def shoot(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
