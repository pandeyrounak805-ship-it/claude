# Engine notes
Metres, z up, camera looks along +y, characters face -y. Everything is plain Python: no .blend files, no keyframes. Each frame calls your pose code, then renders.

## Shot
```python
def s01():
    m = Meeru(); stage(SKY, look_at=(0, 0, 2.5), scale=.42, sun=(0, 150, 130))
    def f(t): m.pose(.9, brow=.3, t=t); cam((0, -4, 2.5), (0, 0, 2.5), 180)
    return f
SHOTS = dict(s01=(1.5, s01))
```
`stage(sky, sun=(x, height, radius), key, look_at, scale, glow, crack)` lays sky, sun, ground, hills and four lamps. `scale` is subject size: .42 for a human face, .7 to 1 for the giant, 5 for an aerial. `sun=None` for overheads. `glow=r` lights the cracks to radius r; `reach(g, r)` animates it.

## Sculpting (`sculpt.py`)
Shapes are distance functions joined with `smin(a, b, softness)` and cut with `smax(a, -b, softness)`. `hull(points, bevel)` gives chiselled planes, `ell` soft masses, `chain` limbs, `mir(p)` mirrors left and right. `mesh(name, f, lo, hi, n, key)` caches: **change `key` whenever you change the function**, or you will keep seeing the old model.

### Faces, learned the hard way
- Never place an eyeball with separate lids on a young face: it makes bags. Melt skin over the eyeball (`smin(d, ell(eye, r+.016), .075)`), then cut an almond through it. See `face_f` in `cast_meeru.py`. Ball and lid is right for old men.
- An open mouth is one ring of lip round a hole. Sculpt expressions as separate heads (calm, part, shock, smile) and swap on a cut frame.
- Sad or shocked brows: inner ends **up**.
- Paint the catchlight into the eye material. A real reflection drags the horizon over the pupil.
- Lips and blush are `tints=[(centre, radii, colour, amount)]` on the skin material.

### Hair
`lock(controls, widths, count)` fills a tapered tube with strands, `restrand` moves it each frame. Use 2000 to 4000 strands a lock at radius .004 to .005; wisps on top. Keep flyaways behind the hairline or they look like scratches on the forehead.

## Water
`watermat` streaks run along the ribbon: keep the scale long and thin `(.42, 2.4)`. Dark, solid colours (`cols=`) for a body behind another, pale for the hero. `Ribbon.set(path, widths, grow, t)` grows a rope of water; `flat_=.06, up=(0,0,1)` lays it down as a river. `Spirit` is an elephant; copy `f_elephant` for another creature and keep the material quiet or the face disappears in its own pattern.

## Motion
- Falls: `into(t, a, b, 2.6)`, then a small damped bounce, shake and dust on the same frame.
- Run: pose with `run=phase`, about 2 cycles a second, seen from the side (root turned about 60 degrees) so the stride reads.
- Blink on a change of thought: `open * blink(t, at)`.
- Pop-ups overshoot: `u*(1+.5*sin(u*pi))`.

## Speed
Already set in `look.reset`: 4 samples, OIDN fast, no light tree, no adaptive sampling, 1 diffuse bounce. That is 3 times faster than Cycles defaults with no visible difference after the paint pass. Many point lamps and transparent dust are the slow things.

## Other ratios
`--ratio 9:16` or `4:5`. `cam()` widens the lens for tall frames; probe every shot again and move the camera where two characters stand apart.
