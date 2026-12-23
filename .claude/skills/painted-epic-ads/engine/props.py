"""Jug, staff, giant hand, dust, living water and the water spirit."""
from sculpt import *; from look import *; from cast_baba import ball
from cast_meeru import hand_f
def jug(parent=None, band='#38b9c4'):
    """turned clay water jug with one glazed band; origin at its belly"""
    root = empty('jug', parent=parent); cl = paint('j_clay', '#b5653a', '#74351d', '#dd935f', stroke=3, stretch=(.4, .4, 3), bump=.4, rim_amt=.5); gz = paint('j_glaze', band, '#1f7f92', '#9ceef0', stroke=5, rough=.18, spec=.8, bump=.15)
    prof = [(.0, -.50), (.20, -.50), (.23, -.47), (.40, -.22), (.455, .02), (.40, .24), (.24, .38), (.15, .46), (.135, .56), (.20, .66), (.215, .69), (.19, .70), (.115, .57), (.12, .46), (.0, .40)]; C = cat([(r, 0, z) for r, z in prof], 90); a = np.linspace(0, 2*np.pi, 64, endpoint=False); n, m = 90, 64
    v = np.stack([C[:, None, 0]*np.cos(a)*(1+.006*np.sin(3*a)), C[:, None, 0]*np.sin(a), C[:, None, 2]*np.ones(m)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n-1), np.arange(m), indexing='ij'); j2 = (j+1) % m; f = np.stack([i*m+j, i*m+j2, (i+1)*m+j2, (i+1)*m+j], -1).reshape(-1, 4); add('j_body', v, f, cl, root)
    k = np.linspace(-.11, .13, 14); rr = np.interp(k, [-.22, .02, .24], [.40, .455, .40])+.012; rr = np.interp(k, C[8:60, 2], C[8:60, 0])+.010; wv = .022*np.sin(a*9); v = np.stack([rr[:, None]*np.cos(a), rr[:, None]*np.sin(a), k[:, None]+wv*(np.abs(k[:, None]) > .05)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(13), np.arange(m), indexing='ij'); j2 = (j+1) % m; add('j_band', v, np.stack([i*m+j, i*m+j2, (i+1)*m+j2, (i+1)*m+j], -1).reshape(-1, 4), gz, root)
    for sx in (-1, 1): add('j_ear', *tube([(sx*.15, 0, .56), (sx*.30, 0, .60), (sx*.40, 0, .46), (sx*.385, 0, .24)], (.032, .036, .036, .040), 40, 12), cl, root)
    return root
def staff(L=6.2, r=.085):
    k = np.linspace(-L/2, L/2, 9); g = np.random.default_rng(5); c = np.stack([.05*g.normal(size=9), .05*g.normal(size=9), k], -1); w = r*(1+.18*g.random(9)); w[-1] *= 1.6; return add('staff', *tube(c, w, 120, 14), paint('staff', '#8b5a36', '#4c2c1a', '#c08a57', stroke=3, stretch=(3, 3, .3), bump=.6))
class GiantHand:                                     # Baba's hand, cuff and sleeve; grip 1 closed .. 0 open in five sculpted steps
    def __init__(s, scale=2.6, sleeve=True):
        s.root = empty('gh'); s.root.scale = (scale,)*3; sk = paint('gh_skin', '#a8764f', '#6b3f28', '#d6a375', stroke=4, bump=.35, rim='#ffc27c', rim_amt=.5); s.st = []
        for i in range(6): c = i/5*1.55; v, f = mesh('gh', hand_f(c), (-.3, -.34, -.52), (.2, .14, .22), 170, key=round(c, 3)); s.st.append(add('gh_m', v, f, sk, s.root))
        a = np.linspace(0, 2*np.pi, 40); add('gh_cuff', *mesh('gh_cuff', lambda p: smax(np.abs(np.linalg.norm(p[..., :2]/V(1, .82), axis=-1)-(.105+.10*np.clip(p[..., 2], -.1, .4)))-.016, np.abs(p[..., 2]-.05)-.13, .012), (-.2, -.2, -.12), (.2, .2, .22), 100), paint('gh_silver', '#b9c0cf', '#6d7590', '#ffffff', stroke=8, rough=.35, spec=.7, bump=.5), s.root, loc=(0, 0, .16))
        if sleeve: add('gh_sl', *mesh('gh_sl', lambda p: smax(cone(p, (0, 0, .15), (.05, 0, 2.3), .19, .40)+.014*np.sin(np.arctan2(p[..., 1], p[..., 0])*7+p[..., 2]*4), -(p[..., 2]-.24), .02), (-.6, -.6, .1), (.65, .6, 2.75), 130), paint('gh_ind', '#66709e', '#3c4066', '#98a4cc', stroke=2.6, bump=.35, cloth=True), s.root)
        s.grip(1)
    def grip(s, g): i = int(round(np.clip(g, 0, 1)*5)); [setattr(o, 'hide_render', j != i) for j, o in enumerate(s.st)]
# ---------------------------------------------------------------- dust: round, sculpted puffs
class Dust:
    def __init__(s, n=26, seed=0, col=('#f0a663', '#d98246', '#ffcb94')):
        s.g = np.random.default_rng(seed); s.n = n; k = N('dust'); geo = k.n('NewGeometry'); nz = k.noise(1.1, 2, .4); lw = k.n('LayerWeight'); lw.inputs[0].default_value = .5; d = k.n('BsdfDiffuse'); c = k.ramp(nz, [(.3, rgb(col[1])), (.5, rgb(col[0])), (.7, rgb(col[2]))]); k.l(c, d.inputs[0]); em = k.n('Emission'); k.l(c, em.inputs[0]); em.inputs[1].default_value = .48; ad = k.n('AddShader'); k.l(d.outputs[0], ad.inputs[0]); k.l(em.outputs[0], ad.inputs[1]); t = k.n('BsdfTransparent'); mx = k.n('MixShader'); oi = k.n('ObjectInfo')
        al = k.math('MULTIPLY', k.ramp(lw.outputs['Facing'], [(.25, G(1)), (.80, G(0))]), oi.outputs['Alpha'], True); k.l(al, mx.inputs[0]); k.l(t.outputs[0], mx.inputs[1]); k.l(ad.outputs[0], mx.inputs[2]); k.l(mx.outputs[0], k.out.inputs[0])
        def puff(p):
            g = np.random.default_rng(9); e = ell(p, (0, 0, 0), (.62,)*3)
            for _ in range(9): q = g.normal(size=3); q /= np.linalg.norm(q); e = smin(e, np.linalg.norm(p-(q*.42).astype(np.float32), axis=-1)-g.uniform(.30, .46), .07)
            return e
        v, f = mesh('puff2', puff, (-1.05,)*3, (1.05,)*3, 60); base = add('puff', v, f, k.m); s.o = [base]+[link(bpy.data.objects.new('puff', base.data)) for _ in range(n-1)]; s.p = s.g.random((n, 8))
    def burst(s, t, at=(0, 0, 0), size=1., spread=2.5, life=1.6, line=None, delay=.12):
        """t seconds after impact. line=(x,y) half extents makes a wall of dust instead of a ring"""
        for o, q in zip(s.o, s.p):
            u = (t-q[6]*delay)/life/(.7+.6*q[7]); on = 0 < u < 1; o.hide_render = not on
            if not on: continue
            e = 1-(1-u)**3.2; a = q[0]*2*np.pi; r = spread*(.25+.85*q[1])*e; b = (np.cos(a)*r, np.sin(a)*r*.6) if line is None else ((q[0]*2-1)*line[0]*(1+.25*e), (q[1]*2-1)*line[1]*(1+.8*e)); sc = size*(.35+.75*q[2])*(.25+.95*e)
            o.location = (at[0]+b[0], at[1]+b[1], at[2]+sc*.35+size*1.5*q[3]*e*(1-.25*u)); o.scale = (sc,)*3; o.rotation_euler = (q[4]*6+u, q[5]*6+u*1.3, 0); o.color = (1, 1, 1, float(np.clip((1-u)*1.7, 0, 1)*.92))
# ---------------------------------------------------------------- water
def watermat(name='water', scale=(.42, 2.4), coord='uv', alpha=.80, glow=.30, cols=('#1d7ba3', '#43abc9', '#86d3e4', '#eefbff')):
    """painted water: teal body, long pale streaks that run with the flow, a white lip where it turns away"""
    k = N(name); tv = k.n('Value'); tv.name = 'time'; tv.outputs[0].default_value = 0
    if coord == 'uv': u = k.n('UVMap'); u.uv_map = 'flow'; src = u.outputs[0]
    else: u = k.n('TexCoord'); src = u.outputs['Object']
    m = k.n('Mapping'); k.l(src, m.inputs[0]); m.inputs['Scale'].default_value = tuple(scale) if len(scale) == 3 else (scale[0], scale[1], scale[1]); cm = k.n('CombineXYZ'); k.l(k.math('MULTIPLY', tv.outputs[0], -1.0), cm.inputs[0 if coord == 'uv' else 2]); k.l(cm.outputs[0], m.inputs['Location'])
    a = k.n('TexNoise'); k.l(m.outputs[0], a.inputs[0]); a.inputs['Scale'].default_value = 2.2; a.inputs['Detail'].default_value = 5; a.inputs['Distortion'].default_value = .9; b = k.n('TexNoise'); k.l(m.outputs[0], b.inputs[0]); b.inputs['Scale'].default_value = 6; b.inputs['Detail'].default_value = 3
    c = k.ramp(a.outputs[0], [(.28, rgb(cols[0])), (.45, rgb(cols[1])), (.60, rgb(cols[2])), (.71, rgb(cols[3]))]); c = k.mix(.55, c, k.ramp(b.outputs[0], [(.35, G(.75)), (.6, G(1.05)), (.68, G(1.7))]), 'MULTIPLY'); lw = k.n('LayerWeight'); lw.inputs[0].default_value = .35; ed = k.ramp(lw.outputs['Facing'], [(.45, G(0)), (.9, G(1))]); c = k.mix(k.math('MULTIPLY', ed, .75), c, rgb('#d9fbff'))
    p = k.n('BsdfPrincipled'); k.l(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .18; p.inputs['Specular IOR Level'].default_value = .6; k.l(c, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow; bu = k.n('Bump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .08; k.l(a.outputs[0], bu.inputs['Height']); k.l(bu.outputs[0], p.inputs['Normal'])
    t = k.n('BsdfTransparent'); t.inputs[0].default_value = rgb('#c9f3fa'); mx = k.n('MixShader'); oi = k.n('ObjectInfo'); al = k.math('ADD', alpha-.25, k.math('MULTIPLY', k.ramp(a.outputs[0], [(.35, G(0)), (.65, G(1))]), .3)); al = k.math('MAXIMUM', al, ed); k.l(k.math('MULTIPLY', al, oi.outputs['Alpha'], True), mx.inputs[0]); k.l(t.outputs[0], mx.inputs[1]); k.l(p.outputs[0], mx.inputs[2]); k.l(mx.outputs[0], k.out.inputs[0]); return k.m
def wtime(m, t): m.node_tree.nodes['time'].outputs[0].default_value = t
class Ribbon:                                        # a rope of water along a guide, grown and rippled per frame
    def __init__(s, mat, n=150, m=30, name='ribbon'):
        s.n, s.m = n, m; v, f = tube([(0, 0, 0), (0, 0, 1)], (.1, .1), n, m); s.o = add(name, v, f, mat); uv = s.o.data.uv_layers.new(name='flow'); i, j = np.meshgrid(np.arange(n-1), np.arange(m), indexing='ij'); a = lambda x, y: np.stack([x/n*6, y/m*2.], -1); uv.data.foreach_set('uv', np.stack([a(i, j), a(i, j+1), a(i+1, j+1), a(i+1, j)], 2).reshape(-1, 2).astype(np.float32).ravel())
    def set(s, ctrl, wid, grow, t, rough=.16, flat_=1., up=(.2, 1, .1), tip=.14):
        C = cat(ctrl, 260); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; q = np.linspace(0, max(.001, min(1, grow)), s.n); x = np.stack([np.interp(q*L[-1], L, C[:, i]) for i in range(3)], -1); w = np.interp(q, np.linspace(0, 1, len(wid)), wid); w = w*np.clip((q[-1]-q)/tip/max(grow, .2)+.02, 0, 1)**.6
        T = np.gradient(x, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; A, B = rmf(T, up) if flat_ == 1. else (np.cross(T, np.array(up)), None)
        if B is None: A /= np.linalg.norm(A, axis=1)[:, None]+1e-6; B = np.cross(A, T)
        th = np.linspace(0, 2*np.pi, s.m, endpoint=False); k = q[:, None]*L[-1]
        r = 1+rough*(np.sin(k*2.3-t*9+th*2)*.5+np.sin(k*4.1-t*13-th*3+1)*.35+np.sin(k*7.3-t*17+th*5)*.25); v = x[:, None]+(w[:, None]*r)[..., None]*(np.cos(th)[None, :, None]*A[:, None]+flat_*np.sin(th)[None, :, None]*B[:, None]); setv(s.o, v.reshape(-1, 3)); s.o.hide_render = grow <= .005; s.x, s.w = x, w; return x
class Drops:                                         # beads and spray
    def __init__(s, n, mat, seed=0, name='drops'): bv, bf = ball(12); s.bv = bv; s.n = n; s.g = np.random.default_rng(seed); s.q = s.g.random((n, 6)); s.o = add(name, np.tile(bv, (n, 1))*0, (bf[None]+np.arange(n)[:, None, None]*len(bv)).reshape(-1, 4), mat)
    def set(s, P, R): setv(s.o, (np.asarray(P)[:, None]+s.bv[None]*np.asarray(R).reshape(-1, 1, 1)).reshape(-1, 3))
    def fountain(s, t, at, speed=5, spread=1.6, life=1.3, size=.07, g=9, start=0):
        q = s.q; u = ((t-start)/life-q[:, 0]) % 1; born = (t-start) > q[:, 0]*life; tt = u*life; a = q[:, 1]*2*np.pi; vx = np.cos(a)*spread*q[:, 2]; vy = np.sin(a)*spread*q[:, 2]; vz = speed*(.5+.6*q[:, 3]); P = np.stack([at[0]+vx*tt, at[1]+vy*tt, at[2]+vz*tt-.5*g*tt*tt], -1); s.set(P, size*(.3+q[:, 4]**2)*(1-u)**.5*born)
def f_elephant(p):
    m = mir(p); d = ell(p, (0, .5, .30), (.95, 1.10, 1.12)); d = smin(d, ell(m, (.36, .25, .95), (.55, .62, .52)), .22); d = smin(d, ell(m, (.62, -.10, -.25), (.42, .45, .50)), .22); d = smin(d, hull(m, [(-.1, -.55, .75), (.34, -.45, .75), (.40, -.70, -.35), (-.1, -.82, -.35), (.5, .2, .8), (.6, .2, -.5), (-.1, .3, -.6)], .09), .14); d = smin(d, hull(m, [(.30, -.50, .34), (.80, -.12, .30), (.74, -.05, .48), (.28, -.42, .50), (.5, .3, .4)], .04), .10)
    d = smin(d, chain(p, TRUNK, TRW, .10)+.022*np.sin(np.clip(-p[..., 2], .2, 9)*17)*(p[..., 2] < -.35), .16)
    e = np.stack([m[..., 0]-1.55, (p[..., 1]-.35)-.35*(m[..., 0]-1.)+.12*np.sin(p[..., 2]*3.1+m[..., 0]*2), p[..., 2]-.15], -1); ear = np.sqrt((e[..., 0]/1.02)**2+((e[..., 2]+.35*np.clip(e[..., 0], 0, 1))/1.25)**2)-1; d = smin(d, smax(ear*.8, np.abs(e[..., 1])-.075, .05), .10)
    d = smax(d, -ell(m, (.66, -.30, .12), (.16, .14, .11)), .05); return d
TRUNK = [(0, -.55, -.10), (0, -.95, -.65), (.02, -1.15, -1.35), (.05, -1.10, -2.10), (.10, -1.25, -2.75), (.12, -1.70, -3.10), (.12, -2.10, -3.05)]; TRW = (.50, .42, .33, .26, .21, .18, .17)
class Spirit:
    """an elephant made of water: gentle lidded eyes, tusks of light, trunk that pours. emerge 0..1"""
    def __init__(s, n=170):
        s.root = empty('spirit'); s.mat = watermat('sp_water', (1.1, 1.1, .38), 'obj', .93, .16, ('#2b8fb4', '#4fb4cf', '#83d0e2', '#d9f5fb')); v, f = mesh('elephant', f_elephant, (-2.8, -2.5, -3.5), (2.8, 1.8, 1.9), n, key=(tuple(TRUNK), TRW)); s.v = v; s.o = add('sp', v, f, s.mat, s.root); bv, bf = ball()
        tk = paint('sp_tusk', '#dff8ff', '#8fd8ea', '#ffffff', bump=.1, rim='#ffffff', rim_amt=.4); lash = flat('sp_lash', '#0d4660', 1)
        for sx in (-1, 1): add('sp_t', *tube([(sx*.40, -.62, -.45), (sx*.58, -1.05, -.95), (sx*.66, -1.65, -1.05), (sx*.60, -2.05, -.72)], (.13, .12, .085, .012), 50, 14), tk, s.root); add('sp_e', *tube([(sx*.50, -.52, .10), (sx*.62, -.50, .02), (sx*.76, -.38, .02), (sx*.86, -.22, .10)], (.008, .040, .040, .008), 40, 8), lash, s.root); add('sp_ball', bv*[.125, .10, .095], bf, lash, s.root, loc=(sx*.665, -.385, .075)); add('sp_gl', bv*.022, bf, flat('sp_gl', '#ffffff', 2), s.root, loc=(sx*.665-.03, -.485, .115))
    def pose(s, t, amp=.03): v = s.v; k = amp*(np.sin(v[:, 2]*4+t*6)+np.sin(v[:, 0]*5-t*5+v[:, 1]*3)*.7+np.sin(v[:, 2]*11-t*11+v[:, 0]*4)*.35); d = v-np.array([0, .3, 0]); d = d/(np.linalg.norm(d, axis=1)[:, None]+1e-6); setv(s.o, v+d*k[:, None]); wtime(s.mat, t*.9)
