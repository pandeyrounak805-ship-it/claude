#!/usr/bin/env python3
"""Frame folders from engine/render.py -> one near-lossless clip per shot.  usage: clips.py FRAMES_DIR OUT_DIR [fps]"""
import sys, os, subprocess, glob
src, out = sys.argv[1:3]; fps = sys.argv[3] if len(sys.argv) > 3 else '24'; os.makedirs(out, exist_ok=True)
for d in sorted(glob.glob(src+'/*/')):
    f = sorted(glob.glob(d+'[0-9]*.jpg')); n = os.path.basename(d.rstrip('/')); gap = [i for i, x in enumerate(f) if int(os.path.basename(x)[:4]) != i]
    if not f or gap: print(n, 'SKIPPED: missing frame', gap[:1]); continue
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', fps, '-i', d+'%04d.jpg', '-c:v', 'libx264', '-crf', '10', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'{out}/{n}.mp4'], check=True); print(n, len(f), 'frames')
