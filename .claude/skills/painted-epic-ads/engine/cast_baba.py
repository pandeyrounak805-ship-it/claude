"""BABA: an old giant. Bell body of faceted cloth, tiny head, wedge nose, a moustache like two waterfalls."""
from sculpt import *; from look import *
def f_head(p):
    m = mir(p); d = ell(p, (0, .1, .16), (.43, .46, .5))
    face = hull(m, [(-.1, -.36, .42), (.30, -.28, .44), (.45, -.18, .02), (.40, -.24, -.22), (.27, -.30, -.52), (-.1, -.36, -.56), (-.1, .25, .5), (.42, .25, .1), (.30, .2, -.5), (-.1, .2, -.5)], .035); d = smin(d, face, .05)
    d = smin(d, hull(m, [(-.1, -.46, .30), (.13, -.50, .27), (.40, -.38, .23), (.41, -.30, .36), (-.1, -.38, .44), (.3, -.1, .3), (-.1, -.1, .3)], .02), .035)     # brow shelf
    d = smax(d, -ell(m, (.215, -.47, .085), (.165, .13, .125)), .03)                                                       # sockets
    d = smin(d, ellr(m, (.235, -.40, -.085), (.165, .085, .075), (18, 0, -14)), .03); d = smin(d, ellr(m, (.25, -.385, -.17), (.15, .07, .05), (18, 0, -20)), .025)  # two eye bags
    d = smin(d, hull(m, [(.30, -.40, -.13), (.45, -.2, -.05), (.42, -.22, -.24), (.20, -.42, -.38), (.24, -.2, -.3)], .02), .03)      # cheek plane
    nose = hull(m, [(-.06, -.44, .33), (.055, -.44, .33), (-.06, -.60, .12), (.06, -.58, .12), (.085, -.92, -.20), (-.06, -.94, -.19), (.10, -.86, -.31), (-.06, -.88, -.33), (.215, -.60, -.27), (.20, -.55, -.33), (.18, -.36, -.24), (.12, -.38, .1), (-.06, -.3, -.3)], .016)
    d = smin(d, nose, .022); d = smax(d, -ell(m, (.115, -.66, -.335), (.05, .085, .035)), .015)
    for i, z in enumerate((.40, .47)): d = smax(d, -cone(m, (-.02, -.40+.02*i, z), (.24, -.33+.03*i, z-.02), .012, .006), .02)
    d = smax(d, -cone(m, (.045, -.52, .24), (.05, -.46, .36), .012, .006), .015)
    ear = smax(ellr(m, (.50, .06, .0), (.055, .13, .21), (0, 12, 22)), -ellr(m, (.545, .03, .02), (.035, .07, .13), (0, 12, 22)), .02); d = smin(d, ear, .03)
    return smin(d, cone(p, (0, .12, -.3), (0, .2, -1.1), .30, .42), .08)
def f_turban(p):
    d = ell(p, (0, .1, .66), (.50, .52, .46))
    for i in range(7):
        q = i/6; tilt = (-1)**i*(17-7*q); R_ = .50-.34*q**1.7; c = (p-V(0, .1, .50+.60*q))@euler(-6+8*q, tilt, 0).astype(np.float32); rad = np.linalg.norm(c[..., :2]*V(1.04, 1), axis=-1)-R_
        w = .20-.05*q; an = np.arctan2(c[..., 1], c[..., 0]); w = w*(1+.10*np.sin(an*2+i*1.7)); e = np.sqrt((rad/(.62*w))**2+(c[..., 2]/w)**2); e = (e-1)*w*.62; e = e+.010*np.sin(c[..., 2]*46+np.sin(an*3+i)*1.4); d = smin(d, e, .022)
    return d
def lid(r=1., thick=.07, a0=-100, a1=0, n=26, m=36):   # part of a sphere shell, hinge along x; rotate x to open and close
    th = np.radians(np.linspace(a0, a1, n)); ph = np.radians(np.linspace(4, 176, m)); Vv = []
    for R_ in (r*(1+thick), r): x = R_*np.cos(ph)[None]*np.ones((n, 1)); s = R_*np.sin(ph)[None]; Vv.append(np.stack([x, -s*np.cos(th)[:, None], -s*np.sin(th)[:, None]], -1).reshape(-1, 3))
    i, j = np.meshgrid(np.arange(n-1), np.arange(m-1), indexing='ij'); q = np.stack([i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j], -1).reshape(-1, 4); o = n*m; F = [q, q[:, ::-1]+o]
    e = lambda a, b: np.stack([a, b, b+o, a+o], -1); j = np.arange(m-1); F += [e(j+1, j), e((n-1)*m+j, (n-1)*m+j+1)]; return np.concatenate(Vv), np.concatenate(F)
def ball(n=48): i = np.linspace(0, np.pi, n//2); j = np.linspace(0, 2*np.pi, n, endpoint=False); v = np.stack([np.sin(i)[:, None]*np.cos(j), np.sin(i)[:, None]*np.sin(j), np.cos(i)[:, None]*np.ones(n)], -1).reshape(-1, 3); a, b = np.meshgrid(np.arange(n//2-1), np.arange(n), indexing='ij'); c = (b+1) % n; return v, np.stack([a*n+b, (a+1)*n+b, (a+1)*n+c, a*n+c], -1).reshape(-1, 4)
def eyemat(name, iris='#5a3216', dark='#1c0d06', pupil=.42, size=.55, white='#e9dccb', cy=False):
    """painted eye: looks down local -y; pupil and iris are rings around that axis"""
    k = N(name); tc = k.n('TexCoord'); sp = k.n('SeparateXYZ'); k.l(tc.outputs['Object'], sp.inputs[0]); r = k.math('SQRT', k.math('ADD', k.math('POWER', sp.outputs[0], 2.0), k.math('POWER', sp.outputs[2], 2.0))); back = k.math('GREATER_THAN', sp.outputs[1], 0.0); r = k.math('ADD', r, k.math('MULTIPLY', back, 5.0)); s = size
    c = k.ramp(r, [(0, G(.004)), (s*pupil, G(.004)), (s*pupil+.02, rgb(iris)), (s*.86, rgb(iris)), (s*.97, rgb(dark)), (min(.99, s*1.03), rgb(white))], 'LINEAR'); li = k.ramp(sp.outputs[2], [(0, G(1.5)), (.0, G(1.5)), (.25, G(.75))]); c = k.mix(.6, c, li, 'MULTIPLY')
    p = k.n('BsdfPrincipled'); k.l(c, p.inputs['Base Color']); p.inputs['Roughness'].default_value = .45; p.inputs['Specular IOR Level'].default_value = .15
    # painted catchlight instead of a mirror: a real reflection drags the horizon across the pupil
    gl = k.math('SQRT', k.math('ADD', k.math('POWER', k.math('ADD', sp.outputs[0], .20), 2.0), k.math('POWER', k.math('SUBTRACT', sp.outputs[2], .26), 2.0))); gl = k.math('MULTIPLY', k.ramp(gl, [(0, G(1)), (.085, G(1)), (.105, G(0))]), k.math('LESS_THAN', sp.outputs[1], 0.0)); p.inputs['Emission Color'].default_value = (1, .95, .86, 1); k.l(k.math('MULTIPLY', gl, 1.4), p.inputs['Emission Strength'])
    k.l(p.outputs[0], k.out.inputs[0]); return k.m
def panel(corners, centre, back=.12):                # a sheet of stiff cloth folded into planes meeting at a raised centre
    c = np.array(corners, float); n = len(c); b = c+np.array([0, back, 0]); v = np.vstack([c, [centre], b]); f = [(i, (i+1) % n, n) for i in range(n)]+[(i, i+n+1, (i+1) % n+n+1) for i in range(n)]+[(i, (i+1) % n+n+1, (i+1) % n) for i in range(n)]; return v, np.array(f)
def bevel(o, w=.02, seg=3):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = .12; m.harden_normals = False; return o
class Baba:
    def __init__(s, detail=1.0):
        s.root = empty('baba'); s.head = empty('b_head', (0, -.35, 0), s.root); H = s.head
        skin = paint('b_skin', '#a8764f', '#6b3f28', '#d6a375', stroke=3.2, bump=.35, rim='#ffc27c', rim_amt=.5, sss=.06, dirt=None); white = ('#cfc9c4', '#f4efe8', '#ffffff'); hm = hairmat('b_hair', *white, rim_amt=.7)
        v, f = mesh('baba_head', f_head, (-.75, -1.05, -1.15), (.75, .7, .8), int(210*detail)); s.hd = add('b_headm', v, f, skin, H); em = eyemat('b_eye', '#4b2a14', '#1a0c05', .5, .52, '#e6d3bb')
        s.eyes = []; s.lids = []; s.lows = []; bv, bf = ball(); lv, lf = lid(thick=.10); lash = flat('b_lash', '#160a05', .4)
        for sx in (-1, 1):
            e = empty('b_eyeroot', (sx*.205, -.365, .075), H); e.scale = (.142,)*3; e.rotation_euler = (0, sx*math.radians(7), 0); s.eyes.append(add('b_eyeb', bv, bf, em, e)); s.lids.append(add('b_lid', lv, lf, skin, e)); lw = add('b_low', lv*[1, 1, -1], lf[:, ::-1], skin, e); s.lows.append(lw)
        s.brow = []
        for sx in (-1, 1):
            b = empty('b_brow', (sx*.2, -.50, .285), H); P, R = lock([(-sx*.10, .02, .0), (sx*.05, -.05, .055), (sx*.22, -.02, .075), (sx*.40, .05, -.02), (sx*.50, .08, -.16)], [.055, .085, .085, .06, .01], int(800*detail), r=.0040, seed=5+sx, messy=.35, clump=.5); strands('b_browh', P, R, hm, b); s.brow.append(b)
        # moustache: a dense inner lock, then loose outer locks; ctrl points kept so it can sway
        s.mou = []; s.hm = hm
        for sx in (-1, 1):
            for j, (off, cnt, wid) in enumerate((((0, 0, 0), 4200, (.05, .17, .27, .35, .32, .20, .02)), ((.05, .03, -.10), 1900, (.05, .13, .20, .26, .24, .16, .02)), ((-.03, .0, .05), 1200, (.05, .14, .22, .24, .20, .12, .02)))):
                c = np.array([(.03, -.70, -.33), (.22, -.79, -.33), (.55, -.76, -.42), (.86, -.70, -.80), (.95, -.74, -1.42), (.80, -.80, -2.05), (.62, -.84, -2.65)])
                c[1:] += np.array(off)*np.linspace(.4, 1.6, 6)[:, None]; c[:, 0] *= sx
                if j == 2: c[3:] += np.array([(sx*.10, 0, .12), (sx*.25, 0, .10), (sx*.32, 0, .22), (sx*.28, 0, .55)])
                a = dict(wid=wid, count=int(cnt*detail), n=18, r=.0046, seed=20+j*3+sx, messy=.10, clump=.55, up=(0, 1, 0), flat_=.62); P, R = lock(c, **a); s.mou.append((strands('b_mou', P, R, hm, H), c, a, sx, j))
        bd = [((0, -.42, -.50), (0, -.50, -.95), (0, -.55, -1.6), (.0, -.62, -2.3)), (.20, .34, .30, .02)]; P, R = lock(bd[0], bd[1], int(2400*detail), n=14, r=.0046, seed=77, messy=.1, up=(0, 1, 0), flat_=.5); s.beard = strands('b_beard', P, R, hm, H)
        for sx in (-1, 1): P, R = lock([(sx*.44, -.02, .2), (sx*.52, .05, -.1), (sx*.56, .1, -.5), (sx*.62, .12, -.95)], (.05, .10, .12, .01), int(420*detail), r=.0045, seed=90+sx, messy=.25); strands('b_side', P, R, hm, H)
        g = np.random.default_rng(8); FP = []
        for i in range(int(46*detail)):
            sx = g.choice([-1, 1]); z = g.uniform(-1.7, -.5); a = np.array([sx*(1.12+.12*np.sin(z*2)), -.72, z]); d = np.array([sx*g.uniform(.12, .42), g.uniform(-.1, .0), g.uniform(-.6, .1)]); FP.append(cat([a, a+d*.5+[0, 0, .06], a+d+[sx*.08, 0, g.uniform(-.1, .2)]], 12))
        FP = np.array(FP); strands('b_fly', FP, np.linspace(.0032, .0005, 12)[None].repeat(len(FP), 0), hm, H)
        # turban: broad flattened wraps pressed into each other so only the creases show
        tm = paint('b_turban', '#c08a4a', '#84552f', '#e6bd80', stroke=3.2, stretch=(1, 1, 2.2), bump=.3, rim_amt=.6, cloth=True)
        dv, df = mesh('baba_turban', f_turban, (-.95, -.95, .1), (.95, 1.1, 1.45), int(170*detail)); add('b_turban', dv, df, tm, H)
        # body: cream tunic core, faceted indigo shawl in big planes
        cr = paint('b_cream', '#d8bd97', '#9a7250', '#f3e0bd', stroke=3, bump=.35, cloth=True); ind = paint('b_ind', '#66709e', '#3c4066', '#98a4cc', stroke=2.6, bump=.35, rim='#ffcf90', rim_amt=.7, cloth=True); s.body = empty('b_body', (0, 0, 0), s.root)
        def core(p): return smin(hull(p, [(x, y, z) for z, r in ((-.85, .75), (-1.6, 1.35), (-5.6, 1.75)) for x, y in ((r, 0), (-r, 0), (r*.6, -r*.62), (-r*.6, -r*.62), (r*.6, r*.6), (-r*.6, r*.6))], .06), cone(p, (0, .1, -.4), (0, .1, -1.2), .42, .8), .1)
        cv, cf = mesh('baba_core', core, (-2, -1.4, -5.8), (2, 1.4, -.1), 90); add('b_core', cv, cf, cr, s.body)
        P_ = []
        for sx in (-1, 1):
            q = lambda *a: [(sx*x, y, z) for x, y, z in a]
            P_ += [(q((.28, -.60, -.60), (1.05, -.62, -.80), (1.28, -1.20, -1.75), (.10, -1.30, -2.25)), (sx*.66, -1.22, -1.32)), (q((1.05, -.62, -.80), (2.12, .0, -1.32), (2.30, -.30, -2.55), (1.28, -1.20, -1.75)), (sx*1.66, -.72, -1.60)),
                   (q((2.12, .0, -1.32), (1.05, -.62, -.80), (.28, .1, -.35), (.4, .8, -.7), (1.6, .8, -1.25)), (sx*1.3, .15, -.74)), (q((.10, -1.30, -2.25), (1.28, -1.20, -1.75), (2.30, -.30, -2.55), (1.30, -1.40, -3.2)), (sx*1.30, -1.42, -2.45)),
                   (q((2.30, -.30, -2.55), (1.30, -1.40, -3.2), (.10, -1.42, -4.3), (.35, -1.35, -5.6), (1.5, -1.0, -5.7), (2.6, -.35, -5.7)), (sx*1.70, -1.52, -4.2)), (q((2.12, .0, -1.32), (2.30, -.30, -2.55), (2.6, -.35, -5.7), (2.4, .7, -5.7), (1.6, .8, -1.25)), (sx*2.5, .2, -3.2))]
        P_.append(([(-.95, -1.36, -2.2), (.95, -1.36, -2.2), (1.45, -1.40, -3.9), (1.0, -1.44, -5.7), (-1.0, -1.44, -5.7), (-1.45, -1.40, -3.9)], (.1, -1.78, -3.7)))
        for i, (c, m) in enumerate(P_):
            v, f = panel(c, m); o = add(f'b_shawl{i}', v, f, ind, s.body, smooth=False); bevel(o, .035)
        cl, cf2 = mesh('b_clasp', lambda p: hull(p, [(0, -.13, 0), (0, .1, 0), (.12, 0, 0), (-.12, 0, 0), (0, 0, .30), (0, 0, -.34)], .01), (-.2, -.2, -.45), (.2, .2, .4), 50); add('b_clasp', cl, cf2, paint('b_silver', '#b9c0cf', '#6d7590', '#ffffff', stroke=6, rough=.35, spec=.7), s.body, loc=(0, -1.27, -2.25))
        s.pose()
    def pose(s, blink=.55, brow=0, sway=0, t=0, look=(0, 0), smile=0):
        """blink 0 open .. 1 shut; brow + lifts; smile lifts the moustache; sway is wind"""
        for e, l, w in zip(s.eyes, s.lids, s.lows): l.rotation_euler = (math.radians(-46+blink*62), 0, 0); w.rotation_euler = (math.radians(38-blink*14), 0, 0); e.rotation_euler = (math.radians(look[1]), 0, math.radians(look[0]))
        for sx, b in zip((-1, 1), s.brow): b.location.z = .285+.05*brow-.03*blink; b.rotation_euler = (0, sx*math.radians(-10*brow+4), 0)
        w = np.linspace(0, 1, 7)[:, None]**1.6
        for o, c, a, sx, j in s.mou:
            d = c+w*np.array([[.16*sway*math.sin(t*3.1+j+sx*.4)+.10*sway, .05*math.sin(t*2.3+j)*sway, .05*math.sin(t*2.7+j*2)*sway]])
            if smile: d = d+np.array([(0, 0, 0), (0, 0, .05), (sx*.05, 0, .13), (sx*.08, 0, .16), (sx*.06, 0, .12), (sx*.03, 0, .08), (0, 0, .05)])*smile
            restrand(o, lock(d, **a)[0])
