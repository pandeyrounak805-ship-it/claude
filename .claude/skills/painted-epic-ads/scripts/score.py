#!/usr/bin/env python3
"""Original score and impacts from a cue sheet; numpy/scipy only, nothing sampled, so it is clear for paid ads.
usage: score.py cues.json out.wav
cues.json: {"seconds":30,"root":50,"cues":[{"t":0,"kind":"drone","dur":8,"gain":0.5}, ...]}
kinds: drone, tension, strings, choir, flute, heartbeat, riser, boom, taiko, whoosh, thud, drop, shimmer, water, wind, sting, silence
"notes": semitones above root for strings/choir/flute (flute: [[semitone,beats],...] with "beat" seconds)"""
import sys, json, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
R = 48000; rng = np.random.default_rng(11); C = json.load(open(sys.argv[1])); N = int(C['seconds']*R); root = C.get('root', 50)
dry = np.zeros((N, 2)); wet = np.zeros((N, 2)); duck = np.ones(N)
hz = lambda m: 440*2**((m-69)/12); T = lambda d: np.arange(int(d*R))/R; noise = lambda n: rng.normal(size=n)
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=R, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=R, output='sos'), x)
    return x
def env(t, a, r): d = t[-1]; return np.clip(t/max(a, .001), 0, 1)**1.5*np.clip((d-t)/max(r, .001), 0, 1)**1.3
def bow(m, d, bright=1800):                         # a section: detuned saws, slow vibrato, dark filter
    t = T(d); o = np.zeros((len(t), 2))
    for i in range(7):
        det = 2**(rng.uniform(-.09, .09)/12); vib = 1+.0035*np.sin(2*np.pi*rng.uniform(4.6, 5.8)*t+rng.uniform(0, 6))*np.clip(t/.8, 0, 1)
        ph = np.cumsum(hz(m)*det*vib)/R+rng.random(); s = (ph % 1)*2-1; pan = rng.uniform(.2, .8); o += s[:, None]*np.array([1-pan, pan])
    return np.stack([flt(o[:, k], 60, bright) for k in (0, 1)], 1)/5
def voice(m, d):                                    # wordless 'ah': pulses through vowel formants
    t = T(d); o = np.zeros((len(t), 2))
    for i in range(5):
        vib = 1+.006*np.sin(2*np.pi*(5+.3*i)*t+i)*np.clip((t-.4)/1, 0, 1); ph = np.cumsum(hz(m)*2**(rng.uniform(-.07, .07)/12)*vib)/R
        s = sum(np.sin(2*np.pi*ph*k)/k**1.1 for k in range(1, 12)); v = 0
        for fc, g in ((800, 1), (1200, .55), (2900, .16)): v = v+g*sosfilt(butter(1, [fc*.85, fc*1.17], 'bp', fs=R, output='sos'), s)
        pan = i/4; o += v[:, None]*np.array([1-pan, pan])
    return o/3.2
st = lambda x: np.stack([x, x], 1)
def make(c):
    k, d, n = c['kind'], c.get('dur', 2), c.get('notes', [0, 7, 12]); w = c.get('wet', .35)
    if k == 'drone': t = T(d); x = bow(root-12, d, 420)+.7*bow(root-5, d, 380)+st(.5*np.sin(2*np.pi*hz(root-24)*t)); x = x*(env(t, 1.2, 1.2)*(.85+.15*np.sin(2*np.pi*.23*t)))[:, None]
    elif k == 'tension': t = T(d); x = (bow(root+24, d, 3200)+.8*bow(root+25, d, 3200))*(env(t, d*.8, .05)*(.6+.4*np.sin(2*np.pi*11*t)))[:, None]*.6
    elif k == 'strings': t = T(d); x = sum(bow(root+q, d, c.get('bright', 2200)) for q in n)/len(n)**.6*env(t, c.get('attack', .7), c.get('release', 1.2))[:, None]
    elif k == 'choir': t = T(d); x = sum(voice(root+q, d) for q in n)/len(n)**.6*env(t, c.get('attack', .8), c.get('release', 1.4))[:, None]; w = c.get('wet', .7)
    elif k == 'flute':
        x = np.zeros((int(d*R), 2)); at = 0; B = c.get('beat', .5); last = None
        for q, b in n:
            t = T(b*B*1.12); f1 = hz(root+q); f0 = last or f1; last = f1; f = f1+(f0-f1)*np.exp(-t/.05); ph = np.cumsum(f*(1+.007*np.sin(2*np.pi*5.2*t)*np.clip((t-.2)/.4, 0, 1)))/R
            s = (np.sin(2*np.pi*ph)+.28*np.sin(4*np.pi*ph)+.1*np.sin(6*np.pi*ph)+.16*flt(noise(len(t)), 900, 5000))*env(t, .06, .14); i = int(at*R); s = s[:max(0, len(x)-i)]; x[i:i+len(s)] += s[:, None]*.4; at += b*B
        w = c.get('wet', .6)
    elif k == 'heartbeat':
        x = np.zeros((int(d*R), 2)); g = c.get('every', .9)
        for s in np.arange(0, d-.4, g):
            for o, a in ((0, 1), (.2, .65)): t = T(.22); i = int((s+o)*R); b = np.sin(2*np.pi*(46*t+1.6*(1-np.exp(-t/.02))))*np.exp(-t/.06)*a; b = b[:max(0, len(x)-i)]; x[i:i+len(b)] += b[:, None]
    elif k == 'riser': t = T(d); q = t/d; x = st(flt(noise(len(t)), 300)*q**3*.5+np.sin(2*np.pi*np.cumsum(90*2**(2.2*q))/R)*q**2*.4)
    elif k == 'boom': t = T(2.6); x = st(np.tanh(2*np.sin(2*np.pi*(33*t+4.2*(1-np.exp(-t/.07)))))*np.exp(-t/.6)+.5*flt(noise(len(t)), None, 260)*np.exp(-t/.25)+.25*flt(noise(len(t)), 1500, 6000)*np.exp(-t/.02))
    elif k == 'taiko': t = T(1.1); x = st(np.sin(2*np.pi*(62*t+3.1*(1-np.exp(-t/.035))))*np.exp(-t/.23)+.5*flt(noise(len(t)), 180, 1100)*np.exp(-t/.045))
    elif k == 'thud': t = T(.8); x = st(np.sin(2*np.pi*(44*t+2*(1-np.exp(-t/.03))))*np.exp(-t/.12)+.8*flt(noise(len(t)), 60, 700)*np.exp(-t/.09)+.16*flt(noise(len(t)), 900, 5000)*np.exp(-t/.2))
    elif k == 'whoosh': t = T(d); q = t/d; b = [flt(noise(len(t)), a, a*2.2)*np.exp(-((q-p)/.2)**2) for a, p in ((250, .2), (700, .45), (1800, .6), (3800, .7))]; x = st(sum(b)*np.sin(np.pi*q)*.7)
    elif k == 'drop': t = T(.5); x = st(np.sin(2*np.pi*(620*t+900*t*t))*np.exp(-t/.045)+.35*np.sin(2*np.pi*1750*t)*np.exp(-t/.02)); w = .9
    elif k == 'shimmer':
        x = np.zeros((int(d*R), 2))
        for i in range(int(d*16)):
            t = T(1.1); m = root+24+rng.choice([0, 2, 4, 7, 9, 12, 14, 16]); s = np.sin(2*np.pi*hz(m)*t+.8*np.sin(2*np.pi*hz(m)*3.01*t)*np.exp(-t/.08))*np.exp(-t/.28); j = int(rng.uniform(0, d*.8)*R); s = s[:max(0, len(x)-j)]; pan = rng.random(); x[j:j+len(s)] += s[:, None]*np.array([1-pan, pan])*.16
        w = .8
    elif k == 'water': t = T(d); m = np.interp(t, np.linspace(0, d, int(d*18)+2), rng.uniform(.5, 1, int(d*18)+2)); x = np.stack([flt(noise(len(t)), 350, 5200)*m, flt(noise(len(t)), 350, 5200)*m[::-1]], 1)*env(t, c.get('attack', .15), .6)[:, None]*.4
    elif k == 'wind': t = T(d); m = .55+.45*np.sin(2*np.pi*.17*t+rng.uniform(0, 6)); x = np.stack([flt(noise(len(t)), 220, 900)*m, flt(noise(len(t)), 260, 1100)*m[::-1]], 1)*env(t, .5, .8)[:, None]*.35
    elif k == 'sting': t = T(3); x = st(sum(np.sin(2*np.pi*hz(root+q)*t)*np.exp(-t/(1.1-.05*i)) for i, q in enumerate((0, 7, 12, 16, 24)))*.4); x += make(dict(kind='boom'))[0][:1]*0; w = .7
    else: sys.exit(f'unknown cue {k}')
    return x*.5, w
for c in C['cues']:
    i = int(c['t']*R)
    if c['kind'] == 'silence':                      # everything drops out: the shock beats depend on it
        j = min(N, i+int(c['dur']*R)); e = int(.03*R); duck[i:j] = c.get('gain', .04); duck[max(0, i-e):i] = np.linspace(1, c.get('gain', .04), i-max(0, i-e)); continue
    x, w = make(c); x = x[:max(0, N-i)]*c.get('gain', .6); dry[i:i+len(x)] += x; wet[i:i+len(x)] += x*w
ir = np.stack([noise(int(3.2*R))*np.exp(-T(3.2)/.75) for _ in (0, 1)], 1); ir = np.stack([flt(ir[:, k], 180, 5200) for k in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0))
y = (dry+.55*np.stack([fftconvolve(wet[:, k], ir[:, k])[:N] for k in (0, 1)], 1))*duck[:, None]
y = np.tanh(y/np.percentile(np.abs(y), 99.7)*.7); f = int(.4*R); y[-f:] *= np.linspace(1, 0, f)[:, None]
wavfile.write(sys.argv[2], R, np.int16(y*30000)); print('wrote', sys.argv[2], C['seconds'], 's')
