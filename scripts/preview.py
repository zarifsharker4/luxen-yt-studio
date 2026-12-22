"""Step 3: test pictures. Renders one small frame per shot (plus each shot's key moment) into preview.jpg and prints
the shot timings. Fast: show this to the user before the full render.
Usage: python scripts/preview.py story.json [--shots 2,5]"""
import argparse, os, sys, time
from common import HERE, work_dir
from engine.story import Story
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument('story'); ap.add_argument('--shots', default=''); a = ap.parse_args()
st = Story(a.story, quality='fast'); pick = [int(x) - 1 for x in a.shots.split(',') if x.strip()] or range(len(st.shots))
ims = []; t_start = time.time()
for i in pick:
    sh = st.shots[i]; key = None
    for k in ('bubble', 'tag'):
        if sh.get(k): key = sh[k].get('at')
    for ac in sh.get('actors', []):
        for e in ac.get('events', []): key = e.get('at')
        key = ac.get('events', [{}])[0].get('at', key) if ac.get('events') else key
    if sh.get('fight'): key = sh['fight'].get('start', key)
    if st.beats[i]:
        bt = st.beats[i][0]; key = round(bt['t'] - st.t0[i] + 0.16, 3)
    t = min(st.t1[i] - 0.05, (st.at(i, key) + (0.0 if st.beats[i] else 0.5)) if key is not None else (st.t0[i] + st.t1[i]) / 2)
    im = st.frame(t).resize((270, 480)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 60, 30], fill=(0, 0, 0)); d.text((8, 6), f'#{i + 1}', fill=(255, 255, 255)); ims.append(im)
    print(f'shot {i + 1:2d}  {st.t0[i]:5.1f}-{st.t1[i]:5.1f}s  {sh.get("set")}: {sh.get("say", "")[:60]}')
cols = min(5, len(ims)); rows = (len(ims) + cols - 1) // cols; sheet = Image.new('RGB', (270 * cols, 480 * rows), (0, 0, 0))
for n, im in enumerate(ims): sheet.paste(im, ((n % cols) * 270, (n // cols) * 480))
out = os.path.join(work_dir(a.story), 'preview.jpg'); sheet.save(out, quality=88)
print(f'\nvideo length {st.END:.1f}s, {len(st.shots)} shots. preview: {out}  ({time.time() - t_start:.0f}s)')
