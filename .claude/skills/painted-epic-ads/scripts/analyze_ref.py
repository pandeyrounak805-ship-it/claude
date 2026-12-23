#!/usr/bin/env python3
"""Study a reference film: true frame rate, every cut, shot lengths, palette, sound map, contact sheets.
usage: analyze_ref.py ref.mp4 outdir      needs: opencv-python-headless numpy librosa + ffmpeg"""
import sys, os, json, subprocess, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
cap = cv2.VideoCapture(src); fps = cap.get(5) or 30
prev = None; D = []; fr = []; pal = []
while True:
    ok, f = cap.read()
    if not ok: break
    h, w = f.shape[:2]; k = 384 / max(h, w); s = cv2.resize(f, (int(w*k), int(h*k))); fr.append(s)
    t = cv2.resize(f, (160, 90)).astype(np.float32)
    if prev is not None: D.append(float(np.abs(t - prev).mean()))
    if len(fr) % 6 == 0: pal.append(cv2.resize(f, (40, 24)).reshape(-1, 3))
    prev = t
D = np.array(D); n = len(fr)
# a frame that repeats at a fixed interval means the film was animated at a lower rate and re-wrapped
dup = D < 0.7; per = [int(p) for p in range(2, 11) if dup[(np.where(dup)[0][:1].sum() % p)::p].mean() > .6] if dup.any() else []
true_fps = round(fps * (1 - 1/per[0]), 2) if per else fps
cuts = [0]
for i in range(len(D)):
    # median ignores whip pans and crash zooms, whose neighbours are also large
    if D[i] > 20 and D[i] > 2.5 * np.median(D[max(0, i-6):i+7]) and i + 1 - cuts[-1] > fps*.3: cuts.append(i+1)
cuts.append(n)
shots = [dict(n=i+1, start=round(a/fps, 2), end=round(b/fps, 2), dur=round((b-a)/fps, 2), motion=round(float(np.median(D[a+1:b-1])), 2) if b-a > 3 else 0) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]
rows = []
for s, (a, b) in zip(shots, zip(cuts, cuts[1:])):
    ix = [min(b-1, a + int((b-a-1)*q)) for q in (0.03, .25, .5, .75, .97)]
    r = np.hstack([fr[j].copy() for j in ix]); cv2.putText(r, f"S{s['n']} {s['start']}-{s['end']} ({s['dur']}s)", (6, 24), 0, .7, (0, 255, 255), 2); rows.append(r)
for k in range(0, len(rows), 7): cv2.imwrite(f'{out}/shots_{k//7+1:02d}.jpg', np.vstack(rows[k:k+7]), [1, 88])
X = np.float32(np.vstack(pal)); _, lab, ct = cv2.kmeans(X, 8, None, (3, 30, 1), 2, cv2.KMEANS_PP_CENTERS)
share = np.bincount(lab.ravel(), minlength=8) / len(X)
palette = [dict(hex='#%02x%02x%02x' % tuple(int(v) for v in ct[i][::-1]), share=round(float(share[i]), 3)) for i in np.argsort(-share)]
rep = dict(file_fps=fps, true_fps=true_fps, seconds=round(n/fps, 2), shots=shots, average_shot=round(float(np.mean([s['dur'] for s in shots])), 2), palette=palette)
try:
    import librosa
    wav = f'{out}/ref.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', '22050', wav], check=True)
    y, sr = librosa.load(wav, sr=22050); r = librosa.feature.rms(y=y, hop_length=sr//2)[0]
    rep['loudness_every_half_second_db'] = [round(float(20*np.log10(v+1e-6))) for v in r]
    on = librosa.onset.onset_strength(y=y, sr=sr); pk = librosa.util.peak_pick(on, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=6, wait=10)
    rep['hard_hits_s'] = [round(float(librosa.frames_to_time(p, sr=sr)), 2) for p in pk]
except Exception as e: rep['audio'] = f'skipped: {e}'
json.dump(rep, open(f'{out}/report.json', 'w'), indent=1)
print(f"{n/fps:.1f}s, wrapped at {fps:.0f} fps, animated at {true_fps}; {len(shots)} shots, average {rep['average_shot']}s")
print('palette', ' '.join(f"{p['hex']}:{p['share']:.0%}" for p in palette)); print('look at', out, 'shots_*.jpg')
