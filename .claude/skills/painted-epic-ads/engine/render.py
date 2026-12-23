"""Render the shots of a film file.   python render.py film.py --out DIR [--shots a,b] [--probe 3] [--w 960] [--final 1280] [--spp 4]
A film file defines SHOTS = {name: (seconds, build)}; build() lays the scene and returns frame(t) that poses it.
--probe N renders N stills per shot and one contact sheet per shot: always look at those before the full run.
Finished frames are skipped, so a stopped render carries on where it left off."""
import sys, os, time, argparse, importlib.util; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, bpy, look, finish as F
def main():
    a = argparse.ArgumentParser(); a.add_argument('film'); a.add_argument('--out', required=True); a.add_argument('--shots'); a.add_argument('--probe', type=int, default=0); a.add_argument('--w', type=int, default=960); a.add_argument('--ratio', default='16:9'); a.add_argument('--final', type=int, default=1280); a.add_argument('--spp', type=int, default=4); a.add_argument('--fps', type=int, default=24); a.add_argument('--part', default='0/1'); a = a.parse_args()
    sp = importlib.util.spec_from_file_location('film', a.film); film = importlib.util.module_from_spec(sp); sp.loader.exec_module(film); rw, rh = map(int, a.ratio.split(':')); even = lambda x: int(round(x/2))*2; os.makedirs(a.out, exist_ok=True); pi, pn = map(int, a.part.split('/'))
    for name in (a.shots.split(',') if a.shots else film.SHOTS):
        dur, build = film.SHOTS[name]; n = round(dur*a.fps); idx = list(range(n)); idx = [round(x) for x in np.linspace(0, n-1, a.probe)] if a.probe else idx; d = os.path.join(a.out, name); os.makedirs(d, exist_ok=True); out = lambda i: f'{d}/{i:04d}.jpg'; todo = [i for i in idx if a.probe or not os.path.exists(out(i))][pi::pn]
        if not todo: continue
        sc = look.reset(a.w, even(a.w*rh/rw), a.spp); look.CAM = sc.camera; film.RATIO = rw/rh; t0 = time.time(); fr = build(); t1 = time.time(); S = []
        for i in todo:
            kw = fr(i/a.fps) or {}; raw = f'{d}/raw_{pi}.png'; sc.render.filepath = raw; bpy.ops.render.render(write_still=True); im = np.float32(cv2.imread(raw)[..., ::-1]/255.); fw = a.w if a.probe else a.final
            if fw != a.w: im = np.clip(cv2.resize(im, (fw, even(fw*rh/rw)), interpolation=cv2.INTER_CUBIC), 0, 1)
            im = (np.clip(F.finish(im, frame=i, **kw), 0, 1)[..., ::-1]*255).astype(np.uint8)
            if a.probe: S.append(im)
            else: cv2.imwrite(out(i)+'.tmp.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 96]); os.replace(out(i)+'.tmp.jpg', out(i))
        if a.probe: cv2.imwrite(f'{a.out}/{name}.jpg', np.hstack(S))
        print(f'{name}: build {t1-t0:.0f}s, {len(todo)} frames, {(time.time()-t1)/len(todo):.1f}s each', flush=True)
main()
