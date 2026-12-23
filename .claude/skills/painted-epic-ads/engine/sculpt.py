"""Sculpting by distance fields: describe a form as chiselled hulls and soft masses, get a clean mesh.
Axes: x right, y away from camera, z up. A face looks toward -y."""
import numpy as np, hashlib, os
from scipy.spatial import ConvexHull
from skimage.measure import marching_cubes
CACHE = os.environ.get('SCULPT_CACHE', '/tmp/sculpt_cache'); os.makedirs(CACHE, exist_ok=True)
V = lambda *a: np.array(a, np.float32)
def smax(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return b+(a-b)*h+k*h*(1-h)
def smin(a, b, k): return -smax(-a, -b, k)
def ell(p, c, r): q = (p-V(*c))/V(*r); k = np.linalg.norm(q, axis=-1); return (k-1)*min(r)
def ellr(p, c, r, rot):                               # rotated ellipsoid, rot = euler xyz degrees
    return ell((p-V(*c))@euler(*rot).astype(np.float32), (0, 0, 0), r)
def euler(x, y, z):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def cone(p, a, b, ra, rb):                            # tapered capsule
    a, b = V(*a), V(*b); ab = b-a; t = np.clip(((p-a)@ab)/(ab@ab), 0, 1); return np.linalg.norm(p-a-t[..., None]*ab, axis=-1)-(ra+(rb-ra)*t)
def chain(p, pts, rs, k=.02):
    d = None
    for i in range(len(pts)-1): e = cone(p, pts[i], pts[i+1], rs[i], rs[i+1]); d = e if d is None else smin(d, e, k)
    return d
def hull(p, pts, bevel=.02):                          # convex chiselled mass from corner points: crisp planes, soft edges
    pts = np.array(pts, float); eq = np.unique(np.round(ConvexHull(pts).equations, 5), axis=0).astype(np.float32); d = None
    for n in eq: e = p@n[:3]+n[3]; d = e if d is None else smax(d, e, bevel)
    return d
def mir(p): return np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
def mesh(name, f, lo, hi, n=150, key=''):
    """sample f(points) on a grid whose longest side has n cells; cached by the source of f"""
    import inspect
    try: src = inspect.getsource(f)
    except OSError: src = name
    h = hashlib.md5(f'{src}{lo}{hi}{n}{key}'.encode()).hexdigest()[:16]; fn = f'{CACHE}/{name}_{h}.npz'
    if os.path.exists(fn): z = np.load(fn); return z['v'], z['f']
    lo, hi = np.array(lo, float), np.array(hi, float); s = (hi-lo).max()/n; N = np.ceil((hi-lo)/s).astype(int)+1
    ax = [np.arange(N[i], dtype=np.float32)*s+lo[i] for i in range(3)]; G = np.empty(N, np.float32)
    for i in range(0, N[0], 24): G[i:i+24] = f(np.stack(np.meshgrid(ax[0][i:i+24], ax[1], ax[2], indexing='ij'), -1).astype(np.float32))
    v, fc, *_ = marching_cubes(G, 0, spacing=(s,)*3); v = v+lo; fc = fc[:, ::-1]; np.savez(fn, v=v.astype(np.float32), f=fc.astype(np.int32)); return v, fc
