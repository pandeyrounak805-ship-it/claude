"""MEERU: a wiry potter. Kite face, wedge nose, huge eyes, one braid as long as she is. Full jointed body."""
from sculpt import *; from look import *; from cast_baba import lid, ball, eyemat, panel, bevel
# Eyes are an almond opening cut into a smooth face, never a ball with lids stuck on: that is what keeps bags off a young face.
EC = V(.192, -.285, .035); ER = V(.172, .165, .172); TILT = math.radians(9); EW = .158
EYE = dict(calm=(.098, .056), part=(.106, .058), shock=(.134, .084), smile=(.094, .032))      # upper and lower height of the opening
def up_(u, h): q = np.clip(np.abs((u+.018)/(EW+.018*np.sign(u+.018))), 0, 1); return h*(1-q**2.3)**.85
def lo_(u, h): q = np.clip(np.abs(u/EW), 0, 1); return -h*(1-q**2.0)
def uw(m): x, z = m[..., 0]-EC[0], m[..., 2]-EC[2]; c, s = math.cos(TILT), math.sin(TILT); return x*c+z*s, -x*s+z*c
def on_eye(u, w, off):                               # almond coordinates -> point on the eyeball, pushed out by off
    c, s = math.cos(TILT), math.sin(TILT); x, z = u*c-w*s, u*s+w*c; r = ER+off; return np.stack([EC[0]+x, EC[1]-r[1]*np.sqrt(np.clip(1-(x/r[0])**2-(z/r[2])**2, .0, 1)), EC[2]+z], -1)
def face_f(o, smile, ex='calm'):
    hu, hl = EYE[ex]
    def f(p):
        raw = p[..., 2]; dz = .10*o*np.clip((-.33-raw)/.16, 0, 1)**1.0; p = p.copy(); p[..., 2] = raw+dz; m = mir(p); d = ell(p, (0, .10, .17), (.41, .44, .45))
        k = hull(m, [(-.1, -.33, .40), (.25, -.24, .40), (.385, -.10, .06), (.345, -.20, -.08), (.262, -.262, -.24), (.055, -.365, -.525), (-.1, -.365, -.525), (-.1, -.40, .1), (-.1, -.385, -.30), (.30, -.03, -.28), (.05, -.16, -.54), (-.1, -.16, -.54), (.38, .15, .15), (-.1, .3, .3), (.2, .2, -.3)], .075); d = smin(d, k, .09)
        d = smin(d, ell(m, (.215, -.225, -.125-.0*smile), (.125, .13, .115)), .09)                                   # cheek
        if smile: d = smin(d, ell(m, (.215, -.27, -.105), (.095, .095, .075)), .06)
        d = smin(d, ell(m, EC, ER+.016), .075)                                                                      # skin over the eyeball melts into the face
        d = smin(d, hull(m, [(-.05, -.36, .20), (.014, -.36, .19), (-.05, -.425, .08), (.011, -.42, .07), (.013, -.555, -.125), (-.05, -.56, -.125), (.012, -.525, -.165), (-.05, -.525, -.165), (.046, -.42, -.155), (.040, -.36, -.165), (.026, -.33, .06), (-.05, -.28, -.16)], .012), .022)
        d = smax(d, -ell(m, (.026, -.455, -.172), (.013, .025, .010)), .008)
        u, w_ = uw(m); alm = np.maximum(w_-up_(u, hu), lo_(u, hl)-w_)*.75; alm = np.where(np.abs(u) > EW, np.maximum(alm, (np.abs(u)-EW)), alm); d = smax(d, -np.maximum(alm, p[..., 1]+.25), .006); d = np.maximum(d, -ell(m, EC, ER+.002)*(1.))
        w = .078+.050*smile+.004*o; c = -.325+smile*(2.6*m[..., 0]**2-.012); q = np.stack([m[..., 0]/w, (p[..., 1]+.372)/.048, 0*raw], -1); lipz = p[..., 2]-c; bow = .005*np.exp(-(m[..., 0]/.014)**2)
        up = np.sqrt(q[..., 0]**2+q[..., 1]**2+((lipz-.013+bow)/.017)**2); lo = np.sqrt((q[..., 0]*1.22)**2+q[..., 1]**2+((lipz+.020)/.023)**2); d0 = d; d = smin(d, (np.minimum(up, lo)-1)*.026, .010)
        op = o; hz = .008+.070*op
        if op > .02:                                 # an open mouth is one ring of lip round the hole
            A_, cz = w*.74, c-.004-hz*.86; rr = np.sqrt((m[..., 0]/A_)**2+((raw-cz)/hz)**2); d = smin(d0, np.hypot((rr-1)*min(A_, hz), (p[..., 1]+.362)*.55)-.0155, .012)
        if op > .02: d = smax(d, -(np.sqrt((m[..., 0]/(w*.74))**2+((p[..., 1]+.42)/.17)**2+((raw-(c-.002-hz*.86))/hz)**2)-1)*.02, .008)
        else: d = smax(d, -(np.sqrt((m[..., 0]/(w*1.04))**2+((p[..., 1]+.425)/.05)**2+((lipz+.003)/.0055)**2)-1)*.0055, .006)
        ear = smax(ellr(m, (.412, .09, .02), (.032, .065, .105), (0, 12, 26)), -ellr(m, (.440, .07, .03), (.022, .036, .068), (0, 12, 26)), .012); return smin(d, ear, .02)
    return f
def f_cap(p):
    d = ell(p, (0, .13, .20), (.445, .465, .47)); m = mir(p); face = hull(m, [(-.1, -.8, .52), (.10, -.8, .53), (.33, -.8, .33), (.43, -.8, -.05), (.40, -.8, -.9), (-.1, -.8, -.9), (-.1, -.12, .56), (.10, -.12, .56), (.36, -.04, .33), (.42, .0, -.05), (.40, .0, -.9), (-.1, .0, -.9)], .03); return smax(d, -face, .025)
def hand_f(curl):
    def f(p):                                       # right hand, fingers down -z, palm facing -y
        d = hull(p, [(-.085, -.03, 0), (.085, -.03, 0), (-.10, -.035, -.20), (.095, -.03, -.19), (-.07, .035, 0), (.07, .035, 0), (-.095, .03, -.20), (.09, .03, -.19)], .03); d = smin(d, cone(p, (0, 0, .15), (0, 0, 0), .055, .065), .04)
        for i, (x, L) in enumerate(((-.075, .19), (-.026, .225), (.025, .21), (.072, .165))):
            a = np.radians(curl*(38+4*i)); P0 = np.array([x, 0, -.19]); pts = [P0]; an = 0
            for j in range(3): an += a; pts.append(pts[-1]+L*(.46, .32, .26)[j]*np.array([x*.35, -np.sin(an), -np.cos(an)]))
            d = smin(d, chain(p, pts, (.027, .025, .022, .017), .012), .014)
        a = np.radians(30+curl*18); d = smin(d, chain(p, [(-.07, -.01, -.05), (-.15, -.045, -.11), (-.17+.05*curl, -.08-.03*curl, -.20)], (.034, .029, .02), .012), .025); return d
    return f
class Meeru:
    H0 = 2.30                                        # head centre height above ground when standing
    def __init__(s, detail=1.0):
        s.root = empty('meeru'); s.hip = empty('m_hip', (0, 0, 1.18), s.root); s.torso = empty('m_torso', (0, 0, .05), s.hip); s.neck = empty('m_neck', (0, .02, .76), s.torso); s.head = empty('m_head', (0, -.03, .52), s.neck); s.head.scale = (.62,)*3; H = s.head
        skin = lambda lz, lr: paint('m_skin', '#c8966c', '#8f5f3e', '#ecc095', stroke=2.2, bump=.12, rim='#ffc98a', rim_amt=.4, sss=.07, tints=[((sx*.26, -.32, -.12), (.17, .3, .12), '#d0704e', .08) for sx in (-1, 1)]+[((sx*.20, -.42, .12), (.24, .2, .13), '#8a4a33', .55) for sx in (-1, 1)]+[((0, -.40, lz), (.105, .10, lr), '#a13a34', .95), ((0, -.55, -.14), (.05, .10, .06), '#c9603f', .18)]); s.skin = sk = skin(-.330, .048); s.faces = {}; D = detail
        for nm, o, sm in (('calm', 0, 0), ('part', .38, 0), ('shock', 1, 0), ('smile', .0, 1)): v, f = mesh('meeru_'+nm, face_f(o, sm, nm), (-.6, -.75, -.78), (.6, .65, .75), int(230*D), key=(o, sm, 8)); s.faces[nm] = add('m_'+nm, v, f, sk if o < .9 else skin(-.385, .092), H)
        dk = paint('m_mouth', '#4a1410', '#20060a', '#7a2a20', bump=0, rim_amt=0); bv, bf = ball(); s.mouth = add('m_in', bv*[.13, .05, .14], bf, dk, H, loc=(0, -.235, -.40)); s.teeth = add('m_te', *mesh('m_teeth', lambda p: hull(p, [(-.075, -.03, .0), (.075, -.03, 0), (-.07, -.03, -.035), (.07, -.03, -.035), (-.075, .06, 0), (.075, .06, 0), (-.07, .06, -.035), (.07, .06, -.035)], .012), (-.12, -.08, -.08), (.12, .1, .05), 50), paint('m_tooth', '#f3e6d2', '#cdb79a', '#ffffff', bump=0, rim_amt=0), H, loc=(0, -.285, -.318))
        em = eyemat('m_eye', '#74441f', '#1a0a05', .50, .58, '#fdf4ea'); lash = paint('m_lash', '#100807', '#0a0504', '#1f120f', bump=0, rim_amt=.03); lidm = paint('m_lidm', '#a8683f', '#7c4529', '#c98a5c', bump=.08, rim_amt=.2); s.eyes = []; s.lids = []; s.lash = []; s.kohl = []; s.brow = []; s.e = 'calm'
        for sx in (-1, 1):
            e = empty('m_eyeroot', EC*V(sx, 1, 1), H); e.scale = ER; s.eyes.append(add('m_eyeb', bv, bf, em, e)); fl = (lambda q: q) if sx > 0 else (lambda q: q[:, ::-1])
            A, B, C_ = s._lid(sx, 1); s.lids.append(add('m_lid', A[0], fl(A[1]), lidm, H)); s.lash.append(add('m_lash', *B, lash, H)); s.kohl.append(add('m_kohl', *C_, lash, H))
            br = empty('m_brow', (sx*.19, -.415, .245), H); add('m_browm', *tube([(-sx*.125, -.010, -.022), (-sx*.04, -.012, .012), (sx*.06, .012, .034), (sx*.145, .065, .018), (sx*.20, .125, -.030)], (.003, .019, .021, .014, .003), 60, 12, flat_=.55, up=(0, 1, 0)), lash, br); s.brow.append(br)
        add('m_bindi', bv*[.026, .010, .026], bf, paint('m_bindi', '#c8321c', '#8f1f12', '#ef5a34', bump=0, rim_amt=0), H, loc=(0, -.399, .255))
        s.tear = [add('m_tear', bv*[.015, .010, .020], bf, s._tearmat(), H, loc=(sx*.20, -.46, -.06)) for sx in (-1, 1)]
        # hair: a cap, combed strands from the parting, flyaways
        hd = hairmat('m_hair', '#0d0808', '#1d1210', '#3c2620', rim='#ffb97a', rim_amt=.55, rough=.42); cm = paint('m_capm', '#150c0b', '#0a0606', '#2b1a16', bump=.1, rim_amt=.15); v, f = mesh('meeru_cap', f_cap, (-.6, -.6, -.45), (.6, .75, .8), int(120*D)); add('m_cap', v, f, cm, H)
        g = np.random.default_rng(3); n = int(3600*D); u = g.random(n); sd = g.choice([-1, 1], n); k = 16; t = np.linspace(0, 1, k); a0 = -1.02+u*2.0; P = np.zeros((n, k, 3)); lift = 1.008+.03*g.random(n)
        for i in range(k):                          # each strand leaves the parting, drapes round the skull and gathers at the nape
            q = t[i]; al = a0*(1-q)+(1.55-.35*q)*q; ph = sd*(.02+1.62*np.sin(q*1.35)*(1-.0*u))*(1-.62*q**4); x = np.sin(ph)*np.cos(al*.55*(1-q*.4)); y = np.sin(al)*np.cos(ph*.55); z = np.cos(al)*np.cos(ph); nr = np.sqrt(x*x+y*y+z*z); P[:, i] = np.stack([.452*x/nr, .13+.472*y/nr, .20+.478*z/nr], -1)*1; P[:, i] = V(0, .13, .20)+(P[:, i]-V(0, .13, .20))*lift[:, None]
        strands('m_comb', P, np.full((n, k), .0042)*np.linspace(1, .6, k), hd, H)
        F_ = []
        for i in range(11): sx = g.choice([-1, 1]); a = np.array([sx*g.uniform(.05, .46), g.uniform(.05, .4), g.uniform(.15, .62)]); a = V(0, .13, .2)+(a-V(0, .13, .2))/np.linalg.norm((a-V(0, .13, .2))/V(.46, .48, .48)); d = np.array([sx*g.uniform(.05, .28), .1, g.uniform(-.25, .16)]); F_.append(cat([a, a+d*.4+[0, 0, .07], a+d], 10))
        strands('m_fly', np.array(F_), np.linspace(.0022, .0004, 10)[None].repeat(11, 0), hd, H)
        s.hd = hd; s.D = D; s.braid = []; s._braid(first=True)
        rd = paint('m_red', '#a8492f', '#6a241b', '#d57a55', stroke=3, bump=.35, rim_amt=.6, cloth=True); cr = paint('m_cream', '#e3cba6', '#a9835e', '#fbecd0', stroke=2.6, bump=.35, rim_amt=.6, cloth=True); s.mar = mar = paint('m_mar', '#d99a45', '#97591f', '#f7c677', stroke=3, bump=.35, rim_amt=.7, cloth=True); cop = paint('m_cop', '#c9803f', '#6e3a1c', '#ffcf90', rough=.3, spec=.8, bump=.1); gold = paint('m_gold', '#e0a23c', '#8a5218', '#ffe2a0', rough=.25, spec=.9, bump=.1)
        s.tie = add('m_tie', *mesh('m_tie', lambda p: ell(p, (0, 0, 0), (.085, .085, .06)), (-.12,)*3, (.12,)*3, 30), rd, s.root)
        for sx in (-1, 1): a = np.linspace(0, 2.12*np.pi, 24); add('m_ear', *tube(np.stack([.066*np.cos(a), .02*np.cos(a), .072*np.sin(a)], -1), .015*np.ones(24), 60, 10), gold, H, loc=(sx*.432, .055, -.150))
        add('m_neckm', *mesh('m_neckm', lambda p: cone(p, (0, .02, -.1), (0, .0, .46), .098, .072), (-.2, -.2, -.25), (.2, .25, .6), 50), sk, s.neck)
        def tor(p): m = mir(p); return smin(hull(m, [(-.1, -.15, .72), (.13, -.12, .74), (.36, -.06, .62), (.34, .1, .62), (.13, .13, .72), (-.1, .15, .7), (.30, -.18, .42), (-.1, -.21, .42), (.19, -.13, .02), (-.1, -.15, .02), (.19, .12, .02), (-.1, .13, .02), (.27, .13, .42), (-.1, .16, .42)], .05), hull(m, [(-.1, -.15, .05), (.2, -.13, .05), (.2, .13, .05), (-.1, .14, .05), (-.1, -.25, -.36), (.33, -.19, -.32), (.33, .2, -.32), (-.1, .25, -.36)], .05), .04)
        add('m_tunic', *mesh('m_tunic', tor, (-.5, -.4, -.5), (.5, .4, .85), 110), rd, s.torso); add('m_sash', *mesh('m_sash', lambda p: np.maximum(np.abs(np.linalg.norm(p[..., :2]/V(.225, .175), axis=-1)-1)*.18-.03, np.abs(p[..., 2])-.085+.012*np.sin(p[..., 2]*90)), (-.35, -.3, -.15), (.35, .3, .15), 90), mar, s.torso, loc=(0, 0, .06))
        def sc(p):
            d = None
            for i, (zz, R_, w, tl) in enumerate(((.045, .135, .032, 9), (.012, .160, .036, -8), (-.022, .185, .036, 7), (-.058, .215, .036, -5), (-.092, .240, .032, 6))): c = (p-V(0, .01, zz))@euler(tl, tl*.7, 0).astype(np.float32); an = np.arctan2(c[..., 1], c[..., 0]); e = np.hypot(np.linalg.norm(c[..., :2], axis=-1)-R_, c[..., 2]*.9)-w*(1+.12*np.sin(an*5+i)); d = e if d is None else smin(d, e, .010)
            return d
        add('m_scarf', *mesh('m_scarf', sc, (-.42,)*3, (.42,)*3, 150), mar, s.torso, loc=(0, 0, .79)); s.tailn = (34, 9); s.tail = add('m_tail', *s._tail(0), mar, s.root)
        # limbs: pivots at the joints
        s.arm = []; s.fore = []; s.hand = []; s.thigh = []; s.shin = []; s.hands = {}
        for sx in (-1, 1):
            a = empty('m_arm', (sx*.33, .02, .64), s.torso); add('m_arm', *mesh('m_armm', lambda p: smin(cone(p, (0, 0, 0), (0, 0, -.26), .115, .125), cone(p, (0, 0, 0), (0, 0, -.44), .09, .065), .02), (-.2, -.2, -.55), (.2, .2, .2), 70), rd, a); fo = empty('m_fore', (0, 0, -.44), a); add('m_forem', *mesh('m_foremm', lambda p: chain(p, [(0, 0, .02), (0, 0, -.14), (0, 0, -.42)], (.064, .074, .048)), (-.15, -.15, -.5), (.15, .15, .15), 60), sk, fo)
            add('m_bang', *tube(np.stack([.063*np.cos(np.linspace(0, 6.283, 20)), .063*np.sin(np.linspace(0, 6.283, 20)), np.zeros(20)], -1), .017*np.ones(20), 50, 10), cop, fo, loc=(0, 0, -.38)); h = empty('m_hand', (0, 0, -.44), fo); h.scale = (sx*1.0, 1, 1)
            for c in (0, 1): hv, hf = mesh('m_hand', hand_f(c), (-.28, -.32, -.52), (.2, .12, .22), 130, key=c); o = add('m_handm', hv, hf if sx > 0 else hf[:, ::-1], sk, h); s.hands[(sx, c)] = o; o.hide_render = c == 1
            s.arm.append(a); s.fore.append(fo); s.hand.append(h)
            th = empty('m_thigh', (sx*.15, 0, -.10), s.hip); add('m_thighm', *mesh('m_thighm', lambda p: smin(ell(p, (0, 0, -.12), (.23, .24, .34)), cone(p, (0, 0, -.2), (0, 0, -.52), .235, .235), .05)+.008*np.sin(np.arctan2(p[..., 1], p[..., 0])*11+p[..., 2]*5), (-.32, -.32, -.80), (.32, .32, .28), 80), cr, th); sh = empty('m_shin', (0, 0, -.52), th)
            add('m_shinm', *mesh('m_shinm', lambda p: smin(ell(p, (0, .02, -.03), (.235, .24, .26)), cone(p, (0, .02, -.05), (0, 0, -.40), .225, .085), .04)+.010*np.sin(np.arctan2(p[..., 1], p[..., 0])*11+p[..., 2]*5), (-.3, -.3, -.55), (.3, .3, .3), 70), cr, sh); add('m_foot', *mesh('m_foot', lambda p: smin(cone(p, (0, 0, .08), (0, 0, -.04), .05, .05), hull(p, [(-.05, .08, -.09), (.05, .08, -.09), (-.06, -.24, -.09), (.06, -.24, -.09), (-.045, .06, .0), (.045, .06, 0), (0, -.27, -.085), (.03, -.2, -.05), (-.03, -.2, -.05)], .02), .03), (-.12, -.35, -.15), (.12, .16, .2), 60), sk, sh, loc=(0, 0, -.44))
            s.thigh.append(th); s.shin.append(sh)
        s.expr('calm'); s.pose()
    def _lid(s, sx, o):                              # lid patch, winged lash line and lower kohl for an opening o (0 shut .. 1)
        hu, hl = EYE[s.e]; n, m = 34, 9; u = np.linspace(-EW*.995, EW*.995, n); U, L = up_(u, hu), lo_(u, hl); ln = L+(U-L)*o; f = V(sx, 1, 1)
        w = ln[:, None]+(U-ln+.022)[:, None]*np.linspace(0, 1, m)[None]; v = on_eye(u[:, None]*np.ones((1, m)), w, .009); i, j = np.meshgrid(np.arange(n-1), np.arange(m-1), indexing='ij'); q = np.stack([i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1], -1).reshape(-1, 4)
        c = on_eye(u[1:-1:2], ln[1:-1:2]+.002, .020); e = c[-1]; wing = np.array([e+[.030, .030, .016*o+.004], e+[.056, .062, .040*o-.004]]); c = np.vstack([c, wing]); k = np.linspace(0, 1, len(c)); r = np.interp(k, [0, .3, .75, .88, 1], [.005, .013, .017, .014, .002])
        lw = on_eye(u[1:-1:2], L[1:-1:2]-.001, .019); return (v.reshape(-1, 3)*f, q), tube(c*f, r, 90, 10), tube(lw*f, np.interp(np.linspace(0, 1, len(lw)), [0, .5, 1], [.002, .0045, .007]), 60, 8)
    def _tearmat(s): m = bpy.data.materials.new('tear'); m.use_nodes = True; b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Base Color'].default_value = (.42, .74, .86, 1); b.inputs['Roughness'].default_value = .04; b.inputs['Coat Weight'].default_value = 1; b.inputs['Emission Color'].default_value = (.5, .85, 1, 1); b.inputs['Emission Strength'].default_value = .12; return m
    def _guide(s, wind, t):                          # braid centre line in root space, wind 0 hangs, 1 streams
        k = np.linspace(0, 1, 9); bx = np.stack([.04+.30*k**.8+wind*.25*k, .30-.18*k+wind*1.35*k+.05*np.sin(k*7-t*7)*wind, 2.32-1.40*k**1.05*(1-.75*wind)+.13*np.sin(k*6-t*8)*k*wind], -1); return bx
    def _braid(s, wind=.12, t=0, first=False, guide=None):
        gd = s._guide(wind, t) if guide is None else guide; C = cat(gd, 60); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, [0, 1, .3]); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(A, T); w = np.linspace(1, .72, 60); w[54:] *= np.linspace(1, .4, 6)
        for i in range(3):
            ph = np.linspace(0, 2*np.pi*3.6, 60)+i*2*np.pi/3; c = C+A*(.085*np.sin(ph)*w)[:, None]+B*(.045*np.sin(2*ph)*w)[:, None]; P, R = lock(c[::3], .072*w[::3], int(620*s.D), n=30, r=.0046, seed=60+i, messy=.05, clump=0, tip=.3)
            if first: s.braid.append(strands('m_braid', P, R, s.hd, s.root))
            else: restrand(s.braid[i], P)
        e = C[-1]; P, R = lock([e, e+T[-1]*.12, e+T[-1]*.30, e+T[-1]*.42], (.045, .09, .06, .01), int(420*s.D), n=10, r=.0042, seed=70, messy=.2)
        if first: s.braid.append(strands('m_tuft', P, R, s.hd, s.root))
        else: restrand(s.braid[3], P)
        if hasattr(s, 'tie'): s.tie.location = e
    def _tail(s, t, wind=.6, at=(.10, .18, 2.05)):   # scarf end as a rippling ribbon
        n, m = s.tailn; k = np.linspace(0, 1, n)[:, None]; q = np.linspace(-.5, .5, m)[None]; w = .30*(1-.35*k)*np.clip(k*6+.35, 0, 1); am = .16*k*(.4+wind); rp = np.sin(k*9-t*9+q*1.5)*am
        x = at[0]+k*.25+q*w*.35+rp*.4; y = at[1]+k*(.25+1.5*wind)+0*q; z = at[2]-k*(1.25-1.05*wind)-k**2*.15+q*w+rp; v = np.stack([x+0*z, y+0*z, z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n-1), np.arange(m-1), indexing='ij'); f = np.stack([i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j], -1).reshape(-1, 4); return v, f
    def expr(s, e, tear=0):
        for k, o in s.faces.items(): o.hide_render = k != e
        op = {'calm': 0, 'part': .4, 'shock': 1, 'smile': 0}[e]; s.e = e; s.mouth.hide_render = s.teeth.hide_render = op == 0; s.teeth.location = (0, -.285, -.318)
        for o in s.tear: o.hide_render = not tear; o.location.z = -.055-.20*tear; o.location.y = -.452+.085*tear**1.5; o.scale = (1, 1, 1.0+.8*tear)
    def pose(s, open_=.85, brow=0, frown=0, look=(0, 0), wind=.12, t=0, grip=(0, 0), run=None, guide=None):
        """open_ 0 shut .. 1 wide; frown pinches the brows; run = phase in turns, or None to leave the limbs alone"""
        for i, sx in enumerate((-1, 1)):
            s.eyes[i].rotation_euler = (math.radians(look[1]), 0, math.radians(look[0])); A, B, C_ = s._lid(sx, float(np.clip(open_, 0, 1))); setv(s.lids[i], A[0]); setv(s.lash[i], B[0]); setv(s.kohl[i], C_[0]); b = s.brow[i]
            b.location = (sx*(.19-.018*frown), -.415+.02*max(0, brow), .245+.055*brow-.030*frown); b.rotation_euler = (0, sx*math.radians(13*frown+15*max(0, brow)), 0)
        for (sx, c), o in s.hands.items(): o.hide_render = c != grip[0 if sx < 0 else 1]
        s._braid(wind, t, guide=guide); setv(s.tail, s._tail(t, wind)[0])
        if run is not None:
            for i, ph in enumerate((run, run+.5)):   # p 0 = leg reaching forward, pi = pushed off behind; the knee folds on the way back to the front
                p = 2*math.pi*ph; c, sn = math.cos(p), math.sin(p); s.thigh[i].rotation_euler = (math.radians(-(16+48*c)), 0, 0); s.shin[i].rotation_euler = (math.radians(10+88*max(0, -sn)), 0, 0); s.arm[i].rotation_euler = (math.radians(8+56*c), (-1, 1)[i]*math.radians(-12), 0); s.fore[i].rotation_euler = (math.radians(-84+16*c), 0, 0)
            s.hip.location.z = 1.10+.13*abs(math.cos(2*math.pi*run)); s.torso.rotation_euler = (math.radians(17), 0, math.radians(10*math.cos(2*math.pi*run)))
