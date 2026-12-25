"""Draws the pictures of the manual: flat colours, crisp black outlines, a red outline around what is new.
Everything is drawn from the real CAD files and from models.py.   needs: moderngl numpy pillow trimesh"""

import math, numpy as np, moderngl, trimesh
from PIL import Image

CTX = None
NEW = (228, 0, 43)


def rot(yaw, pitch, roll=0):
    y, p, r = map(math.radians, (yaw, pitch, roll))
    cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r)
    return (
        np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
        @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        @ np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]])
    )


def corner_normals(m, crease=38):
    fn, fa, F = m.face_normals, m.area_faces, m.faces
    out = np.repeat(fn[:, None], 3, 1).astype(float)
    c = math.cos(math.radians(crease))
    vf = m.vertex_faces
    deg = (vf >= 0).sum(1)
    wide = deg[F].max(1)
    for lo, hi in ((0, 12), (12, 60), (60, 400)):
        sel = np.where((wide > lo) & (wide <= hi))[0]
        for s in range(0, len(sel), 20000 if hi < 61 else 2000):
            q = sel[s : s + (20000 if hi < 61 else 2000)]
            nb = vf[F[q]][:, :, :hi]
            ok = nb >= 0
            n = fn[nb]
            d = (n * fn[q][:, None, None, :]).sum(-1)
            w = fa[nb] * ok * (d > c)
            v = (n * w[..., None]).sum(2)
            l = np.linalg.norm(v, axis=-1, keepdims=True)
            out[q] = np.where(l > 1e-12, v / np.maximum(l, 1e-12), out[q])
    return out


class Part:  # one thing in the picture: coloured pieces that belong together
    def __init__(s, pieces, name="", lines=True):
        s.name = name
        s.lines = lines
        V, N, C, K = [], [], [], []
        for k, (m, col) in enumerate(pieces):
            V.append(m.vertices[m.faces].reshape(-1, 3))
            N.append(corner_normals(m).reshape(-1, 3))
            C.append(np.tile(np.array(col) / 255, (len(m.faces) * 3, 1)))
            K.append(np.full(len(m.faces) * 3, k % 200))
        s.v, s.n, s.c, s.k = np.concatenate(V), np.concatenate(N), np.concatenate(C), np.concatenate(K)

    def move(s, d=(0, 0, 0), R=None, about=(0, 0, 0)):
        t = Part.__new__(Part)
        t.__dict__.update(s.__dict__)
        v, n = s.v, s.n
        if R is not None:
            v = (v - about) @ np.asarray(R).T + about
            n = n @ np.asarray(R).T
        t.v, t.n = v + np.asarray(d, float), n
        return t

    @property
    def box(s):
        return np.array([s.v.min(0), s.v.max(0)])


VS = """#version 330
in vec3 p; in vec3 n; in vec3 c; in float k; in float id; uniform vec4 fit; uniform vec2 zr; uniform mat3 R; out vec3 N; out vec3 Cc; flat out vec2 I; out float Z;
void main(){ vec3 q=R*p; N=R*n; Cc=c; I=vec2(id,k); Z=q.z; gl_Position=vec4((q.xy-fit.xy)*fit.zw, -((q.z-zr.x)/(zr.y-zr.x)*2.-1.), 1.); }"""
FS = """#version 330
in vec3 N; in vec3 Cc; flat in vec2 I; in float Z; layout(location=0) out vec4 o; layout(location=1) out vec4 g;
void main(){ vec3 n=normalize(N); if(n.z<0.) n=-n; float d=max(dot(n,normalize(vec3(-.45,.75,.62))),0.); float f=.60+.44*d+.05*n.z; vec3 q=Cc*f; if(f>1.) q=mix(Cc,vec3(1.),(f-1.)*1.6); if(min(Cc.r,min(Cc.g,Cc.b))>.995||(Cc.r<.11&&Cc.b>.9)) q=Cc; o=vec4(q,1.); g=vec4(n.xy, Z, I.x*256.+I.y+1.); }"""
QV = "#version 330\nin vec2 p; out vec2 u; void main(){ u=p*.5+.5; gl_Position=vec4(p,0.,1.); }"
QF = """#version 330
in vec2 u; out vec4 o; uniform sampler2D col; uniform sampler2D geo; uniform vec2 px; uniform float w; uniform float dz; uniform float isnew[256]; uniform float nolines[256]; uniform vec3 red; uniform float neww;
float idof(vec4 g){ return floor((g.w-1.)/256.); }
vec3 nn(vec4 g){ return vec3(g.xy, sqrt(max(0.,1.-dot(g.xy,g.xy)))); }
void main(){ vec4 c=texture(col,u), g=texture(geo,u); float e=0., big=0.;
 for(int i=0;i<16;i++){ float a=float(i)*.392699; vec2 d=vec2(cos(a),sin(a))*px; vec4 h=texture(geo,u+d*w*.5), t=texture(geo,u+d*w);
  if((h.w<.5)!=(g.w<.5)) e=1.; else if(g.w>.5){ bool q=(nolines[int(idof(g))]>.5); if(h.w!=g.w && (abs(h.z-g.z)>dz*.15||dot(nn(h),nn(g))<.97||idof(h)!=idof(g)) && !(q&&idof(h)==idof(g))) e=max(e,1.); else if(!q && dot(nn(h),nn(g))<.80) e=max(e,.85); else if(!q&&abs(h.z-g.z)>dz) e=max(e,1.); }
  if((t.w<.5)!=(g.w<.5)) e=1.; }
 float m=(g.w>.5)?isnew[int(idof(g))]:0.; float r=0.;
 for(int i=0;i<24;i++){ float a=float(i)*.2618; for(int j=1;j<=3;j++){ vec4 t=texture(geo,u+vec2(cos(a),sin(a))*px*neww*float(j)/3.); float mt=(t.w>.5)?isnew[int(idof(t))]:0.; if(mt>m) r=1.; }}
 vec3 q=mix(c.rgb,vec3(.07,.07,.08),e*.93); float al=max(c.a,e); if(r>.5){ q=red; al=1.; } o=vec4(q,al); }"""


class View:  # remembers how the picture was taken, so arrows can be put on it later
    def __init__(s, R, fit, size):
        s.R, s.fit, s.size = R, fit, size

    def at(s, p):
        q = s.R @ np.asarray(p, float)
        return ((q[0] - s.fit[0]) * s.fit[2] * 0.5 + 0.5) * s.size[0], (
            0.5 - (q[1] - s.fit[1]) * s.fit[3] * 0.5
        ) * s.size[1]

    @property
    def mm(s):
        return s.fit[2] * s.size[0] / 2  # picture dots per mm


def ctx():
    global CTX
    if CTX is None:
        c = moderngl.create_standalone_context()
        CTX = (c, c.program(vertex_shader=VS, fragment_shader=FS), c.program(vertex_shader=QV, fragment_shader=QF))
    return CTX


def _pass(parts, new, R, fit, zr, W, H, ss, line, red):
    c, pg, pq = ctx()
    w, h = W * ss, H * ss
    data = np.concatenate(
        [np.hstack([q.v, q.n, q.c, q.k[:, None], np.full((len(q.v), 1), i)]) for i, q in enumerate(parts)]
    ).astype("f4")
    buf = c.buffer(data.tobytes())
    vao = c.vertex_array(pg, [(buf, "3f 3f 3f 1f 1f", "p", "n", "c", "k", "id")])
    t0, t1, dp = c.texture((w, h), 4), c.texture((w, h), 4, dtype="f4"), c.depth_renderbuffer((w, h))
    t1.filter = t0.filter = (moderngl.NEAREST, moderngl.NEAREST)
    t0.repeat_x = t0.repeat_y = t1.repeat_x = t1.repeat_y = False
    fb = c.framebuffer([t0, t1], dp)
    fb.use()
    fb.clear(0, 0, 0, 0)
    c.enable(moderngl.DEPTH_TEST)
    pg["fit"].value = tuple(fit)
    pg["zr"].value = zr
    pg["R"].write(R.T.astype("f4").tobytes())
    vao.render()
    out = c.texture((w, h), 4)
    f2 = c.framebuffer([out])
    f2.use()
    f2.clear(0, 0, 0, 0)
    c.disable(moderngl.DEPTH_TEST)
    t0.use(0)
    t1.use(1)
    pq["col"].value = 0
    pq["geo"].value = 1
    pq["px"].value = (1 / w, 1 / h)
    pq["w"].value = line * ss
    pq["dz"].value = 1.2
    pq["red"].value = tuple(v / 255 for v in red)
    pq["neww"].value = line * 2.0 * ss
    a = np.zeros(256, "f4")
    b = np.zeros(256, "f4")
    for i, q in enumerate(parts):
        a[i] = i in new
        b[i] = not q.lines
    pq["isnew"].write(a.tobytes())
    pq["nolines"].write(b.tobytes())
    qb = c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
    c.vertex_array(pq, [(qb, "2f", "p")]).render()
    im = np.frombuffer(out.read(), "u1").reshape(h, w, 4)[::-1].astype(float)
    for o in (buf, vao, t0, t1, dp, fb, out, f2, qb):
        o.release()
    al = im[..., 3:] / 255
    pm = np.concatenate([im[..., :3] * al, al], -1)
    pm = pm.reshape(H, ss, W, ss, 4).mean((1, 3))
    return pm


def picture(
    parts,
    new=(),
    yaw=-35,
    pitch=28,
    roll=0,
    size=(900, 700),
    pad=0.06,
    ghost=(),
    line=1.5,
    ss=3,
    box=None,
    red=NEW,
    R=None,
):
    """parts: list of Part; new, ghost: names (or parts) to outline in red or to show see-through. box: what must be in view (default everything). -> image, View"""
    R = rot(yaw, pitch, roll) if R is None else R
    W, H = size
    assert len(parts) < 250
    isin = lambda q, l: any(q is o or (isinstance(o, str) and q.name == o) for o in l)
    solid = [q for q in parts if not isin(q, ghost)]
    gh = [q for q in parts if isin(q, ghost)]
    pts = np.concatenate(
        [(q.v if box is None else np.asarray(box, float)) @ R.T for q in (parts if box is None else parts[:1])]
    )
    lo, hi = pts.min(0), pts.max(0)
    allz = np.concatenate([q.v[::7] @ R[2] for q in parts])
    zr = (allz.min() - 30, allz.max() + 30)
    s = min(W * (1 - 2 * pad) / (hi[0] - lo[0]), H * (1 - 2 * pad) / (hi[1] - lo[1]))
    fit = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 2 * s / W, 2 * s / H)
    out = (
        np.zeros((H, W, 4))
        if not solid
        else _pass(solid, {i for i, q in enumerate(solid) if isin(q, new)}, R, fit, zr, W, H, ss, line, red)
    )
    if gh:
        g = _pass(gh, {i for i, q in enumerate(gh) if isin(q, new)}, R, fit, zr, W, H, ss, line, red) * 0.20
        out = g + out * (1 - g[..., 3:])
    a = out[..., 3:]
    rgb = np.where(a > 0, out[..., :3] / np.maximum(a, 1e-6), 255)
    return Image.fromarray(np.concatenate([rgb, a * 255], -1).clip(0, 255).round().astype("u1"), "RGBA"), View(
        R, fit, (W, H)
    )


def boxpts(parts):
    b = np.array([q.box for q in parts])
    lo, hi = b[:, 0].min(0), b[:, 1].max(0)
    return np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
