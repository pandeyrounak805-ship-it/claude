"""BOONDH, "One drop is enough": the demo film. Every shot is code: lay the set, return frame(t).
Metres, z up, camera looks along +y. Baba is ~7 m tall, Meeru ~2.9."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'engine'))
from world import *; from cast_baba import Baba; from cast_meeru import Meeru; from props import *; import look as LK, finish as F
from mathutils import Matrix
SKY = os.path.join(os.environ.get('SCULPT_CACHE', '/tmp'), 'sky.png')
if not os.path.exists(SKY): F.sky(SKY)
RATIO = 16/9
# ---- timing helpers
cl = lambda x, a=0., b=1.: float(min(max(x, a), b))
def ease(t, a, b, p=3): k = cl((t-a)/(b-a)); return k**p/(k**p+(1-k)**p)
def out(t, a, b, p=3): return 1-(1-cl((t-a)/(b-a)))**p
def into(t, a, b, p=2.4): return cl((t-a)/(b-a))**p
mix = lambda a, b, k: tuple(np.array(a, float)*(1-k)+np.array(b, float)*k)
def shake(t, t0, amt, dec=5): k = amt*math.exp(-dec*(t-t0)) if t >= t0 else 0; return np.array([math.sin(t*61)*k, 0, math.sin(t*47+1)*k])
def blink(t, at, d=.20): return 1-math.exp(-((t-at)/(d*.33))**2)          # multiplies openness
def cam(loc, look, lens, roll=0, dof=None):
    if RATIO < 1.2: lens = lens*(.62 if RATIO < .7 else .80)              # keep the subject when the frame turns tall
    LK.camera(loc, look, lens, math.radians(roll), bpy.context.scene.camera, dof)
CY = '#45dcec'
def standing(b, at=(0, 0)): b.root.location = (at[0], at[1], 5.75); return b
def lying(b, at=(0, 0)): b.root.location = (at[0], at[1], .85); b.root.rotation_euler = (math.radians(-90), 0, 0); return b
def grip(h, at, scale=2.6, yaw=0):                          # turn the giant fist so its hollow holds a vertical pole at `at`, sleeve running back into the shawl
    R = Matrix.Rotation(math.radians(yaw), 3, 'Z')@Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0))); h.root.scale = (scale,)*3; h.root.rotation_euler = R.to_euler(); o = R@LK.Vector((0, -.075, -.245))*scale; h.root.location = LK.Vector(at)-o
def staffpose(st, base, tilt=0, spin=0): st.rotation_euler = (0, tilt, spin); v = Matrix.Rotation(spin, 3, 'Z')@LK.Vector((math.sin(tilt), 0, math.cos(tilt))); st.location = LK.Vector(base)+v*3.1

# ---- the shots
def s01():                                           # her eyes: calm, a blink, then up to him
    m = Meeru(); stage(SKY, look_at=(0, 0, 2.5), scale=.42, sun=(0, 150, 130))
    def f(t): k = ease(t, .75, 1.05); m.pose(.86*blink(t, .72)+.12*k, .25*k, .25*(1-k), look=(-16+23*k, 10-20*k), t=t); cam((0, -4.0+.25*t, 2.50), (0, 0, 2.545), 215)
    return f
def s02():                                           # wide: the giant against the sun, the girl at his feet
    b = standing(Baba(), (0, 0)); m = Meeru(); m.root.location = (-6.2, -2.5, 0); m.root.rotation_euler = (0, 0, math.radians(140)); h = GiantHand(); st = staff(7.4, .11); st.location = (3.1, -2.1, 3.7); grip(h, (3.1, -2.1, 4.6), 2.6, 38); stage(SKY, look_at=(0, 0, 4), scale=1.1, sun=(6, 150, 95), key=.8); m.pose(.9, .2, wind=.45); g_ = empty('g'); shadow(g_, 3.6, 3.4); shadow(empty('g2', (-6.2, -2.5, 0)), .75, 1.5); shadow(empty('g3', (3.1, -2.1, 0)), .3, 1.2, .5)
    def f(t): b.pose(.5, 0, .8, t); b.root.rotation_euler = (0, math.radians(1.6*math.sin(t*2.0)), 0); m.pose(.9, .2, wind=.45, t=t); cam((-1.6+.5*t, -27, 1.1), (-.8+.1*t, 0, 4.5), 40)
    return f
def s03():                                           # frontal: his lids give up
    b = standing(Baba()); stage(SKY, sun=(0, 150, 190))
    def f(t): k = ease(t, .25, .95); b.pose(.45+.55*k, .15-.55*k, .55, t); b.head.rotation_euler = (math.radians(7*k), 0, 0); b.head.location = (0, -.35-.05*k, -.10*k); cam((0, -10.2+.5*t, 5.35), (0, 0, 5.36), 92)
    return f
def s04():                                           # insert: the hand lets go of the staff
    h = GiantHand(); st = staff(7.4, .13); grip(h, (0, -2, 4.6), 3.0, -72); stage(SKY, look_at=(0, -2, 4.4), scale=.8, sun=(45, 150, 72))
    def f(t): h.grip(1-ease(t, .15, .5, 2)); k = into(t, .28, 1.05, 2.0); st.rotation_euler = (0, math.radians(-2-58*k), 0); st.location = (.0-2.8*k, -2.0-.5*k, 4.3-2.4*k); h.root.rotation_euler.x += 0; cam((-.6, -10.4, 3.9), (.35, -2, 4.45), 62+4*t)
    return f
def s05():                                           # wide: he falls like a tower, the desert jumps
    b = Baba(); pv = empty('pivot', (2.2, 0, 0)); b.root.parent = pv; b.root.location = (-2.2, 0, 5.75); d = Dust(34, 3); d2 = Dust(16, 8); stage(SKY, look_at=(1, 0, 4), scale=1.1, sun=(-14, 150, 80), key=.85); H = .82; sh = shadow(empty('g'), 3.4, 3.2)
    def f(t):
        k = into(t, 0, H, 2.6); a = 88*k-(3.0*math.sin((t-H)*22)*math.exp(-9*(t-H)) if t > H else 0); pv.rotation_euler = (0, math.radians(a), 0); sh.location.x = 5.4*k; sh.scale.x = 3.4+2.6*k; b.pose(1, -.4, .6+1.2*k*(t < H), t); d.burst(t-H, (5.6, -1.2, 0), 1.45, 3, 1.5, line=(4.6, 1.5)); d2.burst(t-H-.03, (8.5, -3.0, 0), .9, 5, 1.3)
        s = shake(t, H, .30, 6); cam(np.array([1.6, -27, 1.5])+s, np.array([2.7, 0, 3.7])+s, 37)
    return f
def s06():                                           # crash zoom on her shock
    m = Meeru(); stage(SKY, look_at=(0, 0, 2.4), scale=.42, sun=(-60, 150, 110))
    def f(t): m.expr('calm' if t < .16 else 'part' if t < .25 else 'shock'); k = ease(t, .12, .42); m.pose(.8+.2*k, 1.0*k, 0, wind=.25+.2*k, t=t, look=(1.5*math.sin(t*37)*k, 0)); m.head.rotation_euler = (math.radians(-5*k), 0, 0); z = out(t, .18, .62, 4); s = shake(t, .24, .010, 4); cam(np.array([0, -5.2, 2.45])+s, np.array([0, 0, 2.28+.16*z])+s, 58+108*z)
    return f
def s07():                                           # overhead: the still face on cracked earth
    b = lying(Baba()); g = stage(SKY, sun=None, look_at=(0, -.6, 1), scale=.95, key=1.0); light('AREA', (-9, 5, 9), (0, 0, 0), 900, '#ffcf9a', 4)
    def f(t): b.pose(1, -.35, .10, t); k = out(t, 0, 1.5, 2); cam((.0, -1.05, 13.2-1.1*k), (0, -.45, 0), 64, -9+5*k)
    return f
def s08():                                           # she runs
    m = Meeru(); d = Dust(20, 4); stage(SKY, look_at=(0, 0, 1.7), scale=.55, sun=(34, 150, 60), key=1.05); m.expr('part'); g_ = empty('g'); sh = shadow(g_, .75, .85)
    def f(t):
        r = t*2.05; m.pose(.95, .75, 0, wind=.95, t=t, run=r+.05, grip=(1, 1)); m.root.rotation_euler = (0, 0, math.radians(-60)); m.root.location = (.55-.55*t, 0, 0); g_.location = (.55-.55*t, 0, 0); q_ = 1-.35*abs(math.cos(2*math.pi*(r+.05))); sh.scale = (.8*q_, .9*q_, 1)
        for j, (o, q) in enumerate(zip(d.o, d.p)):    # little puffs kicked up behind each step
            u = (t*2.05*2-j*.42+4)/2.6; u = u-math.floor(u/3.2)*3.2; on = 0 < u < 1; o.hide_render = not on; sc = (.10+.30*q[0])*(.4+.8*u); o.scale = (sc,)*3; o.location = (.95-.55*t+2.4*u+.3*q[1], .4+1.2*u-.6*q[2], sc*.5+.5*u*q[3]); o.color = (1, 1, 1, .85*(1-u))
        cam((-1.7-.3*t, -7.6, .75+.05*math.sin(t*12.9)), (.62-.55*t, 0, 1.62), 47, -2)
    return f
def dropmesh(): v, f = ball(40); u = np.clip(v[:, 2], 0, 1); v = v*np.stack([1-.62*u**1.5, 1-.62*u**1.5, 1+.35*u], -1); return v, f
def drop_shape(o, r, st=1.): o.scale = (r*(1-.16*(st-1)), r*(1-.16*(st-1)), r*st)
def s09():                                           # the last drop gathers on the jug's lip
    m = Meeru(); m.root.location = (-.62, 1.0, -.02); m.expr('part'); m.root.rotation_euler = (0, 0, math.radians(34)); j = jug(); j.scale = (.62,)*3; w = watermat('dw', (.34, .34), 'obj', .80, .38, ('#4fb9d3', '#7ccfe0', '#b4e8f1', '#f6feff')); bv, bf = dropmesh(); dr = add('drop', bv, bf, w); stage(SKY, look_at=(0, 0, 2.4), scale=.42, sun=(58, 150, 118)); light('POINT', (.1, -.8, 2.2), (0, 0, 2), 6, CY)
    lip = np.array([.27, -.35, 2.52])
    def f(t):
        a = math.radians(-(92+22*ease(t, 0, .9))); R = Matrix.Rotation(a, 3, 'Y'); rim = R@LK.Vector((-.205, 0, .69))*.62; j.rotation_euler = (0, a, 0); j.location = LK.Vector(lip)-rim
        g = ease(t, .45, 1.35, 2); fall = max(0, t-1.55); r = .010+.042*g; st = 1+.40*g*(fall == 0)*ease(t, 1.1, 1.5); drop_shape(dr, r, st); wob = .004*math.sin(t*14)*g; dr.location = (lip[0]-.005+wob, lip[1], lip[2]-r*1.22*st-.5*9.8*fall**2*.55); dr.hide_render = t < .45
        m.pose(.86, .5, .0, look=(18, 2+24*into(t, 1.50, 1.75)), wind=.22, t=t); cam((-.02+.05*t, -3.7, 2.42), (.0+.02*t, 0, 2.44), 98, dof=(3.35, 1.6))
    return f
def s10():                                           # it lands: light races through every crack
    g = stage(SKY, look_at=(0, 0, .6), scale=.6, sun=(0, 150, 48), glow=-3.); w = watermat('dw', (.34, .34), 'obj', .80, .38, ('#4fb9d3', '#7ccfe0', '#b4e8f1', '#f6feff')); bv, bf = dropmesh(); dr = add('drop', bv, bf, w); L = light('POINT', (0, 0, .5), (0, 0, 0), 0, CY); sp = Drops(90, w, 2); d = Dust(9, 6, ('#e7a66e', '#b9683a', '#ffd9b0')); H = .42
    def f(t):
        z = 3.1*(1-(t/H)**1.7) if t < H else 0; dr.location = (0, 0, max(z, 0)+.10); drop_shape(dr, .13, 1.45); dr.hide_render = t >= H; reach(g, -3 if t < H else -.8+26*out(t, H, 1.9, 1.7)); L.data.energy = 0 if t < H else 22*math.exp(-1.2*(t-H)); wtime(w, t)
        q = sp.q; u = max(0, t-H); an = q[:, 0]*6.283; v = .7+1.3*q[:, 1]; P = np.stack([np.cos(an)*v*u, np.sin(an)*v*u, (2.2+2.6*q[:, 2])*u-4.9*u*u], -1); sp.set(P, (.015+.05*q[:, 3]**2)*(P[:, 2] > 0)*(t >= H)); d.burst(t-H, (0, .1, 0), .26, 1.0, .9)
        k = out(t, H, 1.7, 2.5); s = shake(t, H, .05, 6); cam(np.array([0, -4.6-3.4*k, .55+1.9*k])+s, np.array([0, 1.2*k, .75-.25*k])+s, 36)
    return f
COIL = [(0, 0, -.4), (.5, 0, 1.6), (2.1, .3, 3.2), (2.3, .8, 5.3), (.3, .9, 6.6), (-2.2, .3, 6.0), (-3.0, -.6, 4.2), (-1.7, -1.3, 2.9), (.2, -1.4, 3.3), (.9, -1.0, 4.5)]
def s11():                                           # the ground opens: water climbs out in one great curl
    g = stage(SKY, look_at=(0, 0, 3.5), scale=.9, sun=(-50, 150, 64), glow=22.); w = watermat('rw', alpha=.84); r = Ribbon(w, 220, 30); r2 = Ribbon(w, 120, 18, 'r2'); r3 = Ribbon(w, 120, 18, 'r3'); dr = Drops(260, w, 1); d = Dust(20, 2); light('POINT', (0, -4.5, 3.4), (0, 0, 0), 110, CY)
    def f(t):
        k = out(t, .08, 1.75, 1.8); wtime(w, t*3.2); x = r.set(COIL, (1.05, .72, .60, .56, .52, .46, .40, .32, .24, .14), k, t, .20); r2.set([(-.4, .2, -.3), (-1.0, .2, 1.0), (-1.9, .2, 1.6), (-2.7, .1, .9)], (.40, .28, .20, .05), out(t, .05, .6), t, .25); r3.set([(.5, -.3, -.3), (1.3, -.5, .8), (2.2, -.7, 1.0), (2.9, -.8, .2)], (.36, .26, .16, .05), out(t, .12, .7), t, .25)
        q = dr.q; n = len(q); i = (q[:, 0]*r.n*.98).astype(int); u = (t*1.3+q[:, 1]) % 1; off = np.stack([q[:, 2]-.5, q[:, 3]-.5, q[:, 4]-.5], -1); off /= np.linalg.norm(off, axis=1)[:, None]; P = x[i]+off*(r.w[i, None]*(1.05+.9*u[:, None])+.05)-np.array([0, 0, 1.])*(u**2)[:, None]*.9; dr.set(P, .085*(.25+q[:, 5]**2)*(1-u)**.6*(k > .03))
        d.burst(t, (0, 0, 0), 1.0, 3.6, 1.5); s = shake(t, .02, .10, 3); cam(np.array([0, -15.5, 1.3])+s, np.array([-.1, 0, 3.3+.25*t])+s, 33)
    return f
def s12():                                           # the water has a face
    m = Meeru(); m.root.location = (-3.6, -5.2, 0); m.root.rotation_euler = (0, 0, math.radians(158)); shadow(empty('g', (-3.6, -5.2, 0)), .8, 1.5); g = stage(SKY, look_at=(0, 0, 5), scale=1.1, sun=(44, 150, 104), glow=30.); e = Spirit(); w = watermat('rw', alpha=.66, glow=.26, cols=('#1d7199', '#3398ba', '#66c0d6', '#d8f4fb')); r = Ribbon(w, 200, 34); r2 = Ribbon(w, 160, 24, 'r2'); dr = Drops(260, watermat('dw', (.5, .5), 'obj', .9, .5), 1); light('POINT', (-1, -6, 4), (0, 0, 0), 260, CY)
    def f(t):
        k = out(t, 0, 1.35, 2.6); z = -1.5+7.6*k; s = .72+.42*k; e.root.location = (.8, .4, z); e.root.scale = (s*(1-.12*(1-k)), s, s*(1+.25*(1-k))); e.root.rotation_euler = (math.radians(-10+14*ease(t, .9, 2.0)), 0, math.radians(-40+10*k)); e.pose(t, .035+.09*(1-k)); wtime(w, t*3)
        r.set([(3.0, 1.6, -.5), (3.4, 1.8, z*.35), (2.3, 1.7, z*.72), (1.2, 1.1, z)], (1.5, .85, .85, .95), 1, t, .13, tip=.01); r2.set([(4.4, 1.2, -.4), (5.6, 1.2, 2.2), (4.6, 1.6, 4.6), (3.6, 1.7, 6.2), (4.4, 1.2, 7.8), (5.6, .8, 7.6)], (.55, .42, .36, .32, .24, .05), out(t, .3, 1.6), t, .2); dr.fountain(t+1, (.9, 0, .2), 9.5, 3.4, 1.5, .10, 9)
        m.pose(.9, .6, wind=.5, t=t); m.head.rotation_euler = (math.radians(-20), 0, 0); c = shake(t, 0, .07, 2.5); cam(np.array([-1.6-.3*t, -17.5+.5*t, 1.0])+c, np.array([.1, 0, 4.7])+c, 37)
    return f
def s13():                                           # it bends and pours
    b = lying(Baba(), (0, 1.35)); g = stage(SKY, sun=None, look_at=(0, .5, 2.2), scale=.75, glow=14., key=.9); light('AREA', (8, -5, 7), (0, 0, 1), 900, '#ffc48e', 4); e = Spirit(); e.root.scale = (1.15,)*3; w = watermat('rw', (.8, 1.6), alpha=.84); r = Ribbon(w, 90, 22); dr = Drops(170, w, 3); L = light('POINT', (1.6, .3, 3.4), (0, 0, 0), 160, CY)
    def f(t):
        k = out(t, 0, .8, 2); e.root.location = (0, 3.75, 9.4-1.35*k); e.root.rotation_euler = (math.radians(9*k), 0, 0); e.pose(t, .03); wtime(w, t*4); bpy.context.view_layer.update(); tip = np.array(e.root.matrix_world@LK.Vector((.12, -2.12, -3.12))); mouth = np.array([0, .95, 1.75]); gr = out(t, .35, .8, 1.6)
        r.set([tip+[0, .12, .02], tip+[0, -.22, -.18], tip*.5+mouth*.5+[0, -.16, .1], mouth], (.20, .20, .17, .24), gr, t, .12, up=(1, 0, 0), tip=.05)
        hit = max(0, t-.75); q = dr.q; u = (hit*1.7+q[:, 0]) % 1*(hit > 0); an = q[:, 1]*6.283; P = mouth+np.stack([np.cos(an)*1.1*u*(.4+q[:, 2]), np.sin(an)*1.1*u*(.4+q[:, 2]), .1+1.9*u*(.4+q[:, 3])-2.4*u*u], -1); dr.set(P, .055*(.3+q[:, 4]**2)*(1-u)**.5*(hit > 0)); L.data.energy = 30+110*gr
        b.pose(1-.18*ease(t, 1.1, 1.6), -.2, .1, t); cam((12.6-.4*t, -2.6, 2.7), (0, .9, 3.75), 40)
    return f
def s14():                                           # his eyes open, and the moustache smiles before he does
    b = lying(Baba()); stage(SKY, sun=None, look_at=(0, -.2, 1.2), scale=.7, key=1.0); light('AREA', (6, -4, 4), (0, 0, 1.2), 190, CY, 3); light('AREA', (-3.5, -2.5, 8), (0, 0, 1), 620, '#ffd0a0', 3); w = watermat('dw', (1, 1), 'obj', .8, .45); g_ = np.random.default_rng(4); dr = Drops(26, w, 4); P = np.stack([g_.uniform(-.42, .42, 26), g_.uniform(-.25, .55, 26), g_.uniform(1.25, 1.6, 26)], -1)
    dr.o.hide_render = True
    def f(t): k = out(t, .22, .62, 3); s = ease(t, .75, 1.3); b.pose(1-.82*k+.12*s, -.3+1.0*k, .06, t, look=(6*math.sin(t*2), 5*k), smile=s*.75); q = out(t, 0, 1.5, 2); cam((0, -.55, 9.2-.6*q), (0, -.20, 0), 90, 5-4*q)
    return f
def s15():                                           # she laughs through the one tear
    m = Meeru(); stage(SKY, look_at=(0, 0, 2.4), scale=.42, sun=(-70, 150, 104), key=.85); light('AREA', (3.2, -2.6, .9), (0, 0, 2.4), 70, CY, 2)
    def f(t): m.expr('part' if t < .5 else 'smile', cl((t-.45)/1.5)+.001 if t > .45 else 0); k = ease(t, .4, .8); m.pose(.98-.08*k-.62*k*(1-blink(t, 1.15, .5)), .85-.35*k, 0, look=(0, 4), wind=.3, t=t); m.head.rotation_euler = (math.radians(-3*k), math.radians(5*k), 0); m.head.location = (0, -.03, .52+.02*k); cam((.25, -4.6+.45*out(t, 0, 1.8, 2), 2.44), (0, 0, 2.47), 122)
    return f
RIVER = [(2, 64, 0), (-9, 50, 0), (8, 38, 0), (-7, 26, 0), (6, 15, 0), (-4, 5, 0), (3, -5, 0), (-1, -16, 0), (2, -30, 0)]
class Bushes:                                        # clumped trees that pop up where the water has passed
    def __init__(s, line, n=70, seed=2, near=(1.9, 6), size=1.3, avoid=None):
        def f(p):
            g = np.random.default_rng(3); e = ell(p, (0, 0, .5), (.55, .55, .45))
            for _ in range(13): q = g.normal(size=3); q /= np.linalg.norm(q); q[2] = abs(q[2]); e = smin(e, np.linalg.norm(p-(q*.5+[0, 0, .45]).astype(np.float32), axis=-1)-g.uniform(.20, .34), .04)
            return e
        g = np.random.default_rng(seed); C = cat(line, 300); v, fc = mesh('bush', f, (-1.05, -1.05, -.2), (1.05, 1.05, 1.5), 60); M = [paint(f'bush{i}', *c, stroke=5, bump=.6, rim='#ffe2a0', rim_amt=.8) for i, c in enumerate((('#86b45e', '#4a8058', '#d8e283'), ('#7dbb86', '#3f8a7c', '#cfe89a'), ('#e8a94c', '#b0702f', '#ffdc8a')))]; s.o = []
        for _ in range(n):
            i = g.integers(5, 295); T = C[min(i+3, 299)]-C[i-3]; N_ = np.array([-T[1], T[0], 0])/np.linalg.norm(T[:2]); p = C[i]+N_*g.choice([-1, 1])*g.uniform(*near)
            if avoid and avoid[0] < p[0] < avoid[1] and p[1] < avoid[2]: continue
            b = add('bush', v, fc, M[g.choice(3, p=(.5, .35, .15))]); b.location = p; b.rotation_euler = (0, 0, g.uniform(0, 6)); s.o.append((b, i/300+.02+g.uniform(0, .06), size*g.uniform(.5, 1.25)))
    def grow(s, k):
        for b, at, z in s.o: u = cl((k-at)/.10); u = u*(1+.5*math.sin(u*math.pi)); b.scale = (z*u+1e-4,)*3; b.hide_render = u <= 0
def s16():                                           # from the sky: a river writes itself across the desert
    g = stage(SKY, sun=None, look_at=(0, 10, 0), scale=5, key=.75, crack=.32, glow=-9., hazed=900.); w = watermat('rv', (1.1, 1.5), alpha=.97, glow=.22); r = Ribbon(w, 260, 24); bu = Bushes(RIVER, 190)
    side = [Ribbon(w, 90, 16, f'sd{i}') for i in range(3)]; SD = [([(-8, 46, 0), (-18, 44, 0), (-26, 36, 0), (-36, 34, 0)], .30), ([(6, 34, 0), (16, 30, 0), (22, 20, 0), (34, 18, 0)], .45), ([(-5, 24, 0), (-14, 18, 0), (-20, 8, 0), (-31, 5, 0)], .55)]
    def f(t):
        k = .16+.90*ease(t, -.45, 1.5, 1.6); wtime(w, t*2.2); r.set(RIVER, (1.5, 1.6, 1.8, 1.8, 2.0, 2.0, 2.2, 2.3, 2.4), k, t, .10, flat_=.06, up=(0, 0, 1), tip=.05); bu.grow(k)
        for q, (c, a) in zip(side, SD): q.set(c, (.9, .7, .5, .25), cl((k-a)/.4), t, .12, flat_=.06, up=(0, 0, 1), tip=.1)
        cam((-7+2*t, -24-2*t, 34+3.5*t), (1, 14, 0), 34, -6+2*t)
    return f
HERO = [(30, 150, 0), (6, 90, 0), (16, 55, 0), (3, 30, 0), (9, 14, 0), (3.5, 3, 0), (3.2, -8, 0), (1.5, -22, 0)]
def s17():                                           # he stands again; the last frame the end card sits on
    b = standing(Baba(), (-3.4, 0)); m = Meeru(); m.root.location = (.4, -2.2, 0); m.root.rotation_euler = (0, 0, math.radians(-38)); m.expr('smile'); g = stage(SKY, look_at=(-1, 0, 4), scale=1.15, sun=(-2, 150, 92), key=.9); w = watermat('rv', (1.1, 1.5), alpha=.97, glow=.22); r = Ribbon(w, 260, 24); bu = Bushes(HERO, 150, 5, (3.0, 12), 1.05, (-14, 40, 9)); light('AREA', (6, -7, .8), (-1, 0, 3.5), 160, CY, 5)
    h = GiantHand(); st = staff(7.4, .11); st.location = (-6.6, -2.1, 3.7); grip(h, (-6.6, -2.1, 4.6), 2.6, -38); shadow(empty('g', (-3.4, 0, 0)), 3.6, 3.4); shadow(empty('g2', (.4, -2.2, 0)), .75, 1.4); shadow(empty('g3', (-6.6, -2.1, 0)), .3, 1.2, .5)
    def f(t): wtime(w, t*1.5); r.set(HERO, (2.5, 2.5, 2.2, 1.9, 1.8, 1.9, 2.1, 2.4), 1, t, .06, flat_=.05, up=(0, 0, 1), tip=.01); bu.grow(.55+.5*out(t, 0, 1.2)); b.pose(.42, .45, .7, t, look=(14, -8), smile=1.2); b.head.rotation_euler = (math.radians(4), 0, math.radians(14)); m.pose(.9, .4, wind=.4, t=t, look=(-8, 12)); m.head.rotation_euler = (math.radians(-10), 0, math.radians(-14)); cam((.4, -22.5-1.6*out(t, 0, 2.2, 1.6), 2.0), (-.5, 0, 4.0), 37)
    return f
SHOTS = dict(s01=(1.5, s01), s02=(1.75, s02), s03=(1.25, s03), s04=(1.0, s04), s05=(1.5, s05), s06=(1.25, s06), s07=(1.5, s07), s08=(2.0, s08), s09=(2.0, s09), s10=(1.5, s10), s11=(2.0, s11), s12=(2.25, s12), s13=(1.75, s13), s14=(1.5, s14), s15=(1.75, s15), s16=(1.75, s16), s17=(2.25, s17))
