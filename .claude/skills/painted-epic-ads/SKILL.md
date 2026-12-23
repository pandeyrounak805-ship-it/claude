---
name: painted-epic-ads
description: Make a finished cinematic 3D animated ad in the painted, mythic, big-shape style of Indian epic reels (giant sun, burnt-orange desert, lavender sky, chiselled characters, living water), built entirely in code with Blender, with original characters, score, sound effects and a brand end card. Use when the user wants a stylised 3D story film, an animated mythology-style or "painted 3D" reel, a character-led Meta/Instagram/YouTube ad, or says "like the Bhishma / Kathaakala video", or gives a reference video of that kind to match. No AI video generator and no credits needed.
---

# Painted epic ads

A 20 to 40 second animated film for a brand: characters sculpted in code, lit, posed and rendered in Blender (Cycles), given a painterly finish, cut fast, scored, and closed on an end card. The worked example is `examples/boondh/` (17 shots, 28.5 s plus a 3 s card).

**Bar:** every shot must look right as a still. If a face, hand or prop does not hold up in a still, resculpt it before animating it. Never hide a weak model behind camera shake.

## Set up (once per machine)
```bash
bash scripts/setup.sh /path/to/work      # makes a venv with bpy, opencv, scikit-image, scipy
export SCULPT_CACHE=/path/to/work/cache  # sculpted meshes are cached here
```
Needs Linux or macOS, Python matching the current `bpy` wheel, ffmpeg, and Node with Playwright for the end card. CPU is enough.

## Workflow
1. **Brief.** Brand, product, the one thing to remember, call to action, language, length, ratio, logo. Ask only for what is missing; otherwise choose and say so.
2. **Study the reference if there is one.** `python scripts/analyze_ref.py ref.mp4 outdir` gives true frame rate, every cut, contact sheets, palette and sound map. Look at every sheet. Then read `references/style.md` for the measurements this skill is built on.
3. **Story.** One wound, one gift, one change. The product IS the magic that arrives two thirds in. Write a shot table: seconds, size, what changes, camera, sound. See `references/story.md`.
4. **Cast and props.** Reuse the engine, change the design. New client, new characters: never ship Baba and Meeru for a second brand, and never copy the reference film's characters, marks or logo. See `references/engine.md`.
5. **Look test.** Render each face at ECU, bust, 3/4 and wide. Fix until all four are appealing. Do not go on before this passes.
6. **Film file.** Copy `examples/boondh/film.py`; one function per shot returns `frame(t)`.
7. **Probe.** `python engine/render.py film.py --out probe --probe 4 --w 480` makes one strip per shot in a few seconds a frame. Read every strip against the checklist below. This is where the film is made: expect three or four rounds.
8. **Full render** in the background, two processes with different `--shots`; it resumes if stopped.
   `python engine/render.py film.py --out full --shots s01,s02`
9. **Sound.** Cue sheet timed to the cuts, then `python scripts/score.py cues.json score.wav`.
10. **Card and cut.** `node scripts/endcard.mjs card.png 1280 720 '{"brand":"..","line":"..","cta":".."}'`, `python scripts/clips.py full clips`, then `python scripts/assemble.py edit.json ad.mp4`.
11. **Check the finished file, not the plan.** Contact sheet of the final mp4, duration, 24 fps, loudness near -14 LUFS, no black or missing frames, card readable at phone size. Put it beside the reference and say honestly where it differs.

## Timing (4 CPU cores)
Rendering at 960 px with 4 samples, upscaled to 1280 before the paint pass, costs about 4 seconds a frame, so a 28 s film is about 50 minutes. Probes take about a minute for three shots. Tell the user before starting anything over 10 minutes.

## Checklist for every probe strip
- Does it read as a thumbnail in one glance? One subject, one action.
- Is the next shot a different size? Wide to ECU to insert, never two mediums in a row.
- Eyes: clean white catchlight, pupils dark, no bags on young faces, looking at the right thing.
- Does the action move the way the body faces? Is the trail of dust, hair and cloth behind it?
- Hands grip, feet touch, props are not floating or broken.
- Is cyan absent until the magic arrives, and is it the brightest thing after?
- Is orange turning yellow or white anywhere? A cyan lamp too near the ground does that: move it or cut its power.

## Rights
The style is a genre; the characters, story, marks and music of a reference belong to its maker. Design originals. The score is synthesised, the fonts in `assets/fonts` are OFL, so output is clear for paid ads. If the client has a real product claim, get the wording from them; do not invent claims.

## Files
- `engine/`: `sculpt` (shape maths), `look` (materials, hair, camera, light), `world` (sky, sun, ground), `cast_baba`, `cast_meeru`, `props` (jug, staff, giant hand, dust, water, elephant spirit), `finish` (paint pass), `render` (runner)
- `scripts/`: `setup.sh`, `analyze_ref.py`, `score.py`, `endcard.mjs`, `clips.py`, `assemble.py`
- `references/`: `style.md`, `story.md`, `engine.md`, `meta.md`
- `examples/boondh/`: `film.py`, `cues.json`, `edit.json`, `preview.mp4` (what this pipeline produced)
