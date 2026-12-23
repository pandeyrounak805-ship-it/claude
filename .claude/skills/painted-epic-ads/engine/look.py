"""Scene, painted materials, light, strands and the painterly finish. Everything is posed per frame by plain python."""
import bpy, numpy as np, os, math
from mathutils import Vector, Matrix, Euler
S = lambda: bpy.context.scene
def rgb(h, a=1): h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple([x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c]+[a])
def reset(w=1280, h=720, samples=12, preview=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = S(); r = s.render; r.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.use_adaptive_sampling = False; c.use_light_tree = False; c.denoising_quality = 'FAST'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transparent_max_bounces = 12; c.transmission_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3
    r.resolution_x, r.resolution_y = w, h; r.use_persistent_data = True; r.film_transparent = False; r.threads_mode = 'AUTO'
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; r.image_settings.file_format = 'PNG'; return s
def link(o): S().collection.objects.link(o); return o
def empty(name, loc=(0, 0, 0), parent=None): o = link(bpy.data.objects.new(name, None)); o.location = loc; o.parent = parent; return o
def add(name, v, f, mat=None, parent=None, smooth=True, loc=(0, 0, 0)):
    m = bpy.data.meshes.new(name); v = np.asarray(v, np.float32); f = np.asarray(f, np.int32); k = f.shape[1]
    m.vertices.add(len(v)); m.vertices.foreach_set('co', v.ravel()); m.loops.add(f.size); m.loops.foreach_set('vertex_index', f.ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); m.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); m.update(calc_edges=True)
    o = link(bpy.data.objects.new(name, m)); o.parent = parent; o.location = loc
    if mat: m.materials.append(mat)
    return o
def setv(o, v): o.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); o.data.update()
def show(o, on):
    o.hide_render = not on
    for c in o.children: show(c, on)
# ---------------------------------------------------------------- materials
class N:                                             # tiny node helper
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n('OutputMaterial')
    def n(s, k, **kw):
        x = s.t.nodes.new('ShaderNode'+k)
        for a, b in kw.items(): setattr(x, a, b)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=None, clamp=False):
        x = s.n('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if hasattr(v, 'links'): s.l(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=mode)
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'links'): s.l(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[2]
    def ramp(s, f, stops, ease='EASE'):
        x = s.n('ValToRGB'); s.l(f, x.inputs[0]); r = x.color_ramp; r.interpolation = ease
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = c if len(c) == 4 else (*c, 1)
        return x.outputs[0]
    def noise(s, scale, detail=3, rough=.5, coord='Object', stretch=(1, 1, 1), dist=0, rot=(0, 0, 0)):
        c = s.n('TexCoord'); m = s.n('Mapping'); m.inputs['Scale'].default_value = stretch; m.inputs['Rotation'].default_value = rot; s.l(c.outputs[coord], m.inputs[0])
        x = s.n('TexNoise'); s.l(m.outputs[0], x.inputs['Vector']); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist; return x.outputs[0]
G = lambda v: (v, v, v, 1)
def paint(name, base, shade=None, light=None, stroke=5, stretch=(1, 1, .35), rough=.75, bump=.25, rim='#ffd08a', rim_amt=.55, var=1., spec=.25, sss=0, cloth=False, dirt=None, tints=()):
    """gouache: three tones of one colour broken up by stretched brush noise, edge wear, warm rim toward the light"""
    k = N(name); b = rgb(base); sh = rgb(shade) if shade else tuple(x*.55 for x in b[:3])+(1,); li = rgb(light) if light else tuple(min(1, x*1.45+.02) for x in b[:3])+(1,)
    big = k.noise(stroke*.35, 3, .55, stretch=stretch, dist=.6); fine = k.noise(stroke*2.2, 4, .65, stretch=stretch, dist=1.2, rot=(.3, .5, .2))
    c = k.ramp(big, [(.30, sh), (.5, b), (.72, li)]); c = k.mix(.5*var, c, k.ramp(fine, [(.32, G(.52)), (.52, G(.98)), (.70, G(1.3))]), 'MULTIPLY')
    geo = k.n('NewGeometry'); edge = k.ramp(geo.outputs['Pointiness'], [(.46, G(.55)), (.5, G(1)), (.56, G(1.5))]); c = k.mix(.55, c, edge, 'MULTIPLY')
    for ctr, rad, tcol, amt in tints:                 # soft local colour in object space: blush, lips, stubble
        tc = k.n('TexCoord'); vm = k.n('VectorMath', operation='SUBTRACT'); k.l(tc.outputs['Object'], vm.inputs[0]); vm.inputs[1].default_value = ctr; vd = k.n('VectorMath', operation='DIVIDE'); k.l(vm.outputs[0], vd.inputs[0]); vd.inputs[1].default_value = rad; ln = k.n('VectorMath', operation='LENGTH'); k.l(vd.outputs[0], ln.inputs[0]); c = k.mix(k.math('MULTIPLY', k.ramp(ln.outputs['Value'], [(.45, G(1)), (1, G(0))]), amt), c, rgb(tcol), 'MIX')
    if dirt:
        sp = k.n('SeparateXYZ'); k.l(geo.outputs['Position'], sp.inputs[0]); g = k.math('MULTIPLY_ADD', sp.outputs[2], -1/dirt[1]); g.node.inputs[2].default_value = 1; c = k.mix(k.math('MULTIPLY', k.math('MAXIMUM', g, 0), .8, True), c, rgb(dirt[0]))
    if cloth:
        w = k.n('TexWave', wave_type='BANDS', bands_direction='Z'); w.inputs['Scale'].default_value = 40; w.inputs['Distortion'].default_value = 2; tc = k.n('TexCoord'); k.l(tc.outputs['Object'], w.inputs[0]); c = k.mix(.12, c, k.ramp(w.outputs[0], [(.2, G(.6)), (.8, G(1.3))]), 'MULTIPLY')
    p = k.n('BsdfPrincipled'); k.l(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = spec
    if sss: p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.12, .04, .02); p.inputs['Subsurface Scale'].default_value = .3
    if bump: u = k.n('Bump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .03; k.l(fine, u.inputs['Height']); k.l(u.outputs[0], p.inputs['Normal'])
    # rim: grazing angle, strongest where the surface turns up and away toward the low sun
    lw = k.n('LayerWeight'); lw.inputs[0].default_value = .28; r = k.ramp(lw.outputs['Facing'], [(.55, G(0)), (.95, G(1))]); em = k.n('Emission'); em.inputs[0].default_value = rgb(rim); k.l(k.math('MULTIPLY', r, rim_amt), em.inputs[1])
    a = k.n('AddShader'); k.l(p.outputs[0], a.inputs[0]); k.l(em.outputs[0], a.inputs[1]); k.l(a.outputs[0], k.out.inputs[0]); k.m['rim'] = rim_amt; return k.m
def flat(name, col, e=1.0, alpha=None):
    k = N(name); em = k.n('Emission'); em.inputs[0].default_value = rgb(col); em.inputs[1].default_value = e
    if alpha is None: k.l(em.outputs[0], k.out.inputs[0])
    else: t = k.n('BsdfTransparent'); x = k.n('MixShader'); x.inputs[0].default_value = alpha; k.l(t.outputs[0], x.inputs[1]); k.l(em.outputs[0], x.inputs[2]); k.l(x.outputs[0], k.out.inputs[0])
    return k.m
def hairmat(name, dark, mid, light, rim='#ffe2ae', rim_amt=.6, rough=.55):
    k = N(name); i = k.n('HairInfo'); c = k.ramp(i.outputs['Random'], [(0, rgb(dark)), (.45, rgb(mid)), (1, rgb(light))]); al = k.ramp(i.outputs['Intercept'], [(0, G(.72)), (.35, G(1)), (1, G(1.08))]); c = k.mix(1, c, al, 'MULTIPLY')
    p = k.n('BsdfPrincipled'); k.l(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = .3
    lw = k.n('LayerWeight'); lw.inputs[0].default_value = .3; em = k.n('Emission'); em.inputs[0].default_value = rgb(rim); k.l(k.math('MULTIPLY', k.ramp(lw.outputs['Facing'], [(.6, G(0)), (1, G(1))]), rim_amt*.35), em.inputs[1])
    a = k.n('AddShader'); k.l(p.outputs[0], a.inputs[0]); k.l(em.outputs[0], a.inputs[1]); k.l(a.outputs[0], k.out.inputs[0]); return k.m
# ---------------------------------------------------------------- strands
def strands(name, P, R, mat, parent=None):
    """P: (count, points, 3) positions, R: (count, points) radii. True render curves, cheap by the thousand."""
    c = bpy.data.hair_curves.new(name); n, k, _ = P.shape; c.add_curves([k]*n); c.points.foreach_set('position', P.astype(np.float32).ravel()); c.points.foreach_set('radius', R.astype(np.float32).ravel())
    c.materials.append(mat); o = link(bpy.data.objects.new(name, c)); o.parent = parent; return o
def restrand(o, P): o.data.points.foreach_set('position', P.astype(np.float32).ravel()); o.data.update_tag()
def cat(pts, n):                                     # Catmull-Rom through control points -> n samples
    pts = np.asarray(pts, float); q = np.vstack([2*pts[0]-pts[1], pts, 2*pts[-1]-pts[-2]]); u = np.linspace(0, len(pts)-1, n); i = np.minimum(u.astype(int), len(pts)-2); t = (u-i)[:, None]
    a, b, c, d = q[i], q[i+1], q[i+2], q[i+3]; return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3)
def lock(ctrl, wid, count, n=14, r=.006, seed=0, tip=.12, messy=.06, clump=.6, flat_=1., up=(0, 0, 1)):
    """a lock of hair: strands filling a tapering tube round a guide curve. wid = radius at each control point"""
    g = np.random.default_rng(seed); C = cat(ctrl, n); W = cat(np.array(wid)[:, None], n)[:, 0]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9
    A = np.cross(T, np.array(up)); A /= np.linalg.norm(A, axis=1)[:, None]+1e-6; B = np.cross(A, T); rad = np.sqrt(g.random(count)); th = g.random(count)*2*np.pi
    sub = g.integers(0, max(3, count//40), count); ca = np.cos(th)*rad; sa = np.sin(th)*rad; gc = np.array([ca[sub == s].mean() if (sub == s).any() else 0 for s in range(sub.max()+1)]); gs = np.array([sa[sub == s].mean() if (sub == s).any() else 0 for s in range(sub.max()+1)])
    s = np.linspace(0, 1, n)[None]; pull = clump*s**1.5; a = ca[:, None]*(1-pull)+gc[sub][:, None]*pull; b = sa[:, None]*(1-pull)+gs[sub][:, None]*pull; ph = g.random((count, 2))*6.28
    a = a+messy*np.sin(s*5+ph[:, :1])*s; b = b+messy*np.sin(s*4+ph[:, 1:])*s; P = C[None]+(a*W[None])[..., None]*A[None]+(b*W[None]*flat_)[..., None]*B[None]
    L = 1-.42*g.random(count)**2.2; idx = s*L[:, None]*(n-1); i0 = np.clip(idx.astype(int), 0, n-2); fr = idx-i0; r_ = np.arange(count)[:, None]; P = P[r_, i0]*(1-fr[..., None])+P[r_, i0+1]*fr[..., None]
    R = r*(.7+.6*g.random((count, 1)))*np.clip((1-s)/(1-tip), 0, 1)**.55*(1-.15*(s < .05)); return P, R+.0006
def rmf(T, up):                                      # frames that never flip along a curve
    a = np.cross(T[0], np.array(up, float)); a = a if np.linalg.norm(a) > .05 else np.cross(T[0], [.3, 1, .2]); A = np.zeros_like(T)
    for i, t in enumerate(T): a = a-t*np.dot(a, t); a = a/(np.linalg.norm(a)+1e-9); A[i] = a
    return A, np.cross(A, T)
def tube(ctrl, wid, n=60, m=20, flat_=1., up=(0, 0, 1)):
    C = cat(ctrl, n); W = cat(np.array(wid, float)[:, None], n)[:, 0]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; A, B = rmf(T, up) if flat_ == 1. else (np.cross(T, np.array(up)), None)
    if B is None: A /= np.linalg.norm(A, axis=1)[:, None]+1e-6; B = np.cross(A, T)
    th = np.linspace(0, 2*np.pi, m, endpoint=False); v = C[:, None]+W[:, None, None]*(np.cos(th)[None, :, None]*A[:, None]+flat_*np.sin(th)[None, :, None]*B[:, None]); i, j = np.meshgrid(np.arange(n-1), np.arange(m), indexing='ij'); j2 = (j+1) % m
    return v.reshape(-1, 3), np.stack([i*m+j, i*m+j2, (i+1)*m+j2, (i+1)*m+j], -1).reshape(-1, 4)
# ---------------------------------------------------------------- world
def camera(loc, look, lens=50, roll=0, cam=None, dof=None):
    if cam is None: cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); S().camera = cam; cam.data.clip_end = 5000
    d = Vector(look)-Vector(loc); cam.location = loc; cam.rotation_euler = (d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()@Matrix.Rotation(roll, 4, 'Z')).to_euler(); cam.data.lens = lens
    if dof: cam.data.dof.use_dof = True; cam.data.dof.focus_distance = dof[0]; cam.data.dof.aperture_fstop = dof[1]
    return cam
def light(kind, loc, look, energy, col, size=1, name='L'):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = rgb(col)[:3]; o = link(bpy.data.objects.new(name, d)); o.location = loc; o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'SUN': d.angle = size
    elif kind == 'AREA': d.size = size
    return o
def ambient(col='#8d86a8', e=.55):
    w = bpy.data.worlds.new('w'); S().world = w; w.use_nodes = True; b = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0] if w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = rgb(col); b.inputs[1].default_value = e
    if not any(n.type == 'OUTPUT_WORLD' for n in w.node_tree.nodes): o = w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0], o.inputs[0])
