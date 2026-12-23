#!/usr/bin/env python3
"""Cut generated clips into the finished ad from an edit list. usage: assemble.py edit.json out.mp4
edit.json: {"w":1920,"h":1080,"fps":24,"music":"score.wav","music_db":0,"clip_audio_db":-8,
 "shots":[{"src":"clip1.mp4","in":0.4,"out":1.9,"speed":1.0,"crop":[zoom,cx,cy],"to":[zoom,cx,cy],"grade":"warm|cool|none","audio_db":-6,"flash":0.0}],
 "endcard":{"seconds":3,"png":"card.png","bg":"last"}}
crop/to: start and end framing (zoom>=1, centre 0..1). Every shot is conformed to the same size, 24 fps and grade."""
import sys, json, re, subprocess, os, tempfile
from concurrent.futures import ThreadPoolExecutor
E = json.load(open(sys.argv[1])); out = sys.argv[2]; base = os.path.dirname(os.path.abspath(sys.argv[1]))
W, H, F = E.get('w', 1920), E.get('h', 1080), E.get('fps', 24); tmp = tempfile.mkdtemp(prefix='cut_')
p = lambda f: f if os.path.isabs(f) else os.path.join(base, f)
GR = {'none': '', 'warm': ',colorbalance=rm=.03:bm=-.03:rh=.02:bh=-.02,eq=saturation=1.06:contrast=1.04', 'cool': ',colorbalance=bm=.03:rm=-.01,eq=saturation=1.05:contrast=1.03'}
def sh(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: sys.exit('ffmpeg failed:\n' + r.stderr[-1500:])
def has_audio(f): return bool(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
def cut(a):
    i, s = a; d = s['out'] - s['in']; sp = s.get('speed', 1); L = round(d / sp * F); T = L / F
    z0, x0, y0 = s.get('crop', [1, .5, .5]); z1, x1, y1 = s.get('to', [z0, x0, y0])
    # upscale 2x before a moving crop so slow pushes do not step by whole pixels
    P = f"(n/{max(1, L-1)})"; lerp = lambda a, b: f"({a}+({b}-{a})*{P})"; Z = lerp(z0, z1)
    vf = f"setpts=(PTS-STARTPTS)/{sp},fps={F},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    if (z0, x0, y0) != (1, .5, .5) or (z1, x1, y1) != (z0, x0, y0):
        q = f"(on/{max(1, L-1)})"; lz = f"({z0}+({z1}-{z0})*{q})"; lx = f"({x0}+({x1}-{x0})*{q})"; ly = f"({y0}+({y1}-{y0})*{q})"
        vf += f",scale={W*2}:{H*2}:flags=lanczos,zoompan=z='{lz}':x='max(0,min(iw-iw/zoom,iw*{lx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{ly}-ih/zoom/2))':d=1:s={W}x{H}:fps={F}"
    vf += ',unsharp=5:5:0.35' + GR[s.get('grade', E.get('grade', 'none'))]
    if s.get('flash'): vf += f",fade=t=in:st=0:d={s['flash']}:color=white"
    vf += ',setsar=1,format=yuv420p'; v = f'{tmp}/{i:03d}.mp4'; f = p(s['src'])
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(s['in']), '-t', str(d + .2), '-i', f, '-an', '-vf', vf, '-frames:v', str(L), '-r', str(F), '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', v])
    w = f'{tmp}/{i:03d}.wav'; g = s.get('audio_db', E.get('clip_audio_db', -8))
    if has_audio(f) and g > -60:
        tempo = f'atempo={min(2, max(.5, sp))},'; af = f"{tempo}volume={g}dB,afade=t=in:d=0.02,afade=t=out:st={max(0, T-.06)}:d=0.06,apad"
        sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(s['in']), '-t', str(d), '-i', f, '-vn', '-af', af, '-t', str(T), '-ar', '48000', '-ac', '2', w])
    else: sh(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', str(T), w])
    return v, w, T
with ThreadPoolExecutor(3) as ex: parts = list(ex.map(cut, enumerate(E['shots'])))
if E.get('endcard'):
    c = E['endcard']; T = c['seconds']; lf = f'{tmp}/last.png'
    sh(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', parts[-1][0], '-frames:v', '1', '-update', '1', lf])
    # last picture sinks to near-black and the card rises over it, as in the reference
    fc = f"[0]scale={W}:{H},colorchannelmixer=rr=0.27:gg=0.24:bb=0.28,format=rgba[b];[0]scale={W}:{H},format=rgba,fade=t=out:st=0:d=0.35:alpha=1[l];[b][l]overlay[x];[1]scale={W}:{H},format=rgba,fade=t=in:st=0.3:d=0.4:alpha=1[k];[x][k]overlay,format=yuv420p[v]"
    v = f'{tmp}/end.mp4'; w = f'{tmp}/end.wav'
    sh(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-r', str(F), '-t', str(T), '-i', lf, '-loop', '1', '-r', str(F), '-t', str(T), '-i', p(c['png']), '-filter_complex', fc, '-map', '[v]', '-r', str(F), '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', v])
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', str(T), w]); parts.append((v, w, T))
for k, ext in ((0, 'v'), (1, 'a')): open(f'{tmp}/{ext}.txt', 'w').write(''.join(f"file '{x[k]}'\n" for x in parts))
total = sum(x[2] for x in parts); t = 0
for i, x in enumerate(parts): print(f'{i+1:2d} {t:6.2f} +{x[2]:.2f}'); t += x[2]
mix = '[1]anull[c]'; ins = ['-f', 'concat', '-safe', '0', '-i', f'{tmp}/v.txt', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/a.txt']
if E.get('music'):
    ins += ['-i', p(E['music'])]; mix = f"[2]volume={E.get('music_db', 0)}dB,apad[m];[1][m]amix=inputs=2:duration=first:normalize=0[c]"
# measure, then one straight gain with a limiter: keeps the quiet passages quiet, which loudnorm's live mode does not
r = subprocess.run(['ffmpeg', '-hide_banner', '-y', *ins, '-filter_complex', mix+';[c]ebur128[o]', '-map', '[o]', '-t', str(total), '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); gain = E.get('lufs', -14)-I+.4; mix += f";[c]volume={gain:.2f}dB,alimiter=limit=0.82:attack=2:release=80:level=false,aresample=48000[a]"
sh(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', mix, '-map', '0:v', '-map', '[a]', '-t', str(total), '-c:v', 'libx264', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out])
print('wrote', out, f'{total:.2f}s')
