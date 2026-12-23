"""The painted finish: brush-stroke filter, haze by depth, bloom, grade. Also paints the sky."""
import numpy as np, cv2
def fbm(h, w, sx, sy, oct=5, seed=0, rough=.55):
    g = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1; tot = 0
    for i in range(oct):
        hh, ww = max(2, int(h/sy*2**i)+2), max(2, int(w/sx*2**i)+2); o += a*cv2.resize(g.random((hh, ww)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); tot += a; a *= rough
    return o/tot
def kuwahara(img, r=4, q=6, sect=8):
    """generalised Kuwahara: each pixel takes the colour of the calmest wedge around it, which is what a loaded brush does"""
    img = img.astype(np.float32); k = 2*r+1; y, x = np.mgrid[-r:r+1, -r:r+1].astype(np.float32); ang = np.arctan2(y, x); d2 = (x*x+y*y)/(r*r); num = 0; den = 0; lum = img@np.float32([.3, .59, .11])
    for i in range(sect):
        da = np.angle(np.exp(1j*(ang-i*2*np.pi/sect))); w = np.exp(-2*d2)*np.exp(-(da/(np.pi/sect*1.1))**2)*(d2 <= 1.05); w[r, r] = 1; w = (w/w.sum()).astype(np.float32)
        m = cv2.filter2D(img, -1, w, borderType=cv2.BORDER_REFLECT); ml = cv2.filter2D(lum, -1, w, borderType=cv2.BORDER_REFLECT); s = cv2.filter2D(lum*lum, -1, w, borderType=cv2.BORDER_REFLECT)-ml*ml
        a = 1/(1+(np.sqrt(np.clip(s, 0, None))*90)**q); num = num+m*a[..., None]; den = den+a
    return num/den[..., None]
hexf = lambda h: np.float32([int(h[i:i+2], 16)/255 for i in (1, 3, 5)])
def grad(t, stops): t = np.clip(t, 0, 1); xs = [s[0] for s in stops]; cs = np.stack([hexf(s[1]) for s in stops]); return np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1).astype(np.float32)
def sky(path, w=2600, h=1300, seed=3, stops=((0, '#5f5d78'), (.35, '#85798f'), (.62, '#b58f93'), (.82, '#dda388'), (1, '#f0b083'))):
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None].repeat(w, 1); wob = fbm(h, w, 900, 260, 4, seed)-.5; c = grad(y+wob*.10, stops)
    n = fbm(h, w, 760, 130, 6, seed+1, .6); dark = np.clip((n-.50)*5, 0, 1)*np.clip(1.15-y, 0, 1); n2 = fbm(h, w, 620, 95, 6, seed+2, .6); lit = np.clip((n2-.54)*6, 0, 1)*np.clip(1.2-abs(y-.62)*2, 0, 1)
    c = c*(1-dark[..., None]*.55)+hexf('#6a6480')*dark[..., None]*.55; c = c*(1-lit[..., None]*.6)+hexf('#f3b79a')*lit[..., None]*.6; st = fbm(h, w, 90, 12, 3, seed+5)-.5; c = np.clip(c*(1+st[..., None]*.16), 0, 1)
    c = kuwahara(c, 9); cv2.imwrite(path, (c[..., ::-1]*255).astype(np.uint8)); return path
_stroke = {}
def finish(img, depth=None, haze=None, sun=None, frame=0, brush=3, bloom=.35, warmth=1.0, sat=1.08, grain=.012, vign=.16):
    """img float rgb 0..1 display-referred; depth metres; haze=(start,end,hex,amount); sun=(x,y,r) in 0..1 screen for the glow"""
    h, w = img.shape[:2]; c = img.astype(np.float32); u = h/720
    if haze is not None and depth is not None:
        a = np.clip((depth-haze[0])/(haze[1]-haze[0]), 0, 1)**.9*haze[3]; yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]; low = np.clip((yy-.35)*1.6, .25, 1) if len(haze) < 5 else 1; a = (a*low)[..., None]; c = c*(1-a)+hexf(haze[2])*a
    if brush: p = kuwahara(c, max(2, round(brush*u))); c = p*.82+c*.18
    # canvas of bristle marks, held for 3 frames so it breathes like paint and does not crawl like noise
    key = (h, w, (frame//3) % 4)
    if key not in _stroke: a = fbm(h, w, 46*u, 9*u, 3, 40+key[2])-.5; b = fbm(h, w, 8*u, 40*u, 3, 60+key[2])-.5; _stroke[key] = (a+b*.6)[..., None]
    c = c*(1+_stroke[key]*.05)
    hot = np.clip(c.min(-1, keepdims=True)-.50, 0, None)*c; L = cv2.GaussianBlur(hot, (0, 0), 12*u)+cv2.GaussianBlur(hot, (0, 0), 44*u); c = 1-(1-np.clip(c, 0, 1))*(1-np.clip(L*bloom*1.6, 0, 1)*np.float32([1, .78, .52]))
    if sun is not None:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot(xx-sun[0]*w, yy-sun[1]*h)/(sun[2]*w); g = np.exp(-np.clip(d-.95, 0, None)*2.2)*np.clip((d-.80)/.2, 0, 1)*.34*(sun[3] if len(sun) > 3 else 1); c = 1-(1-c)*(1-g[..., None]*np.float32([1, .72, .40]))
    lum = (c@np.float32([.3, .59, .11]))[..., None]; c = lum+(c-lum)*sat; c = c+(c*(1-c))*(c-.5)*.9
    c = c*(1+np.float32([.02, 0, -.03])*warmth); yy, xx = np.mgrid[-1:1:h*1j, -1:1:w*1j].astype(np.float32); c = c*(1-vign*np.clip(xx*xx+yy*yy-.45, 0, 2)[..., None])
    c = c+np.random.default_rng(frame).normal(0, grain, (h, w, 1)).astype(np.float32); return np.clip(c, 0, 1)
