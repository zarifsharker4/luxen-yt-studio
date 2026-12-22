"""Step 4: render the video in rounds. Each run renders 1-second chunks until the time budget is used, saves them,
and stops; run it again (same command) to continue - finished chunks are kept, nothing is lost.
Prints 'DONE' when every chunk exists.  Usage: python scripts/render.py story.json [--budget 150] [--quality fast|standard|hd]"""
import argparse, glob, multiprocessing as mp, os, subprocess, sys, time
from common import HERE, ffmpeg, work_dir
from engine.story import Story
ap = argparse.ArgumentParser(); ap.add_argument('story'); ap.add_argument('--budget', type=float, default=150); ap.add_argument('--quality', default=None); a = ap.parse_args()
T0 = time.time(); st = Story(a.story, a.quality); FF = ffmpeg()
if not FF: sys.exit('ffmpeg missing: run scripts/setup.py')
wd = work_dir(a.story); q = a.quality or st.spec.get('quality', 'standard'); cd = os.path.join(wd, f'chunks_{q}'); os.makedirs(cd, exist_ok=True)
nf = int(round(st.END * st.fps)); CH = st.fps; nch = (nf + CH - 1) // CH
def path(c): return os.path.join(cd, f'c{c:04d}.mp4')
def work(c):
    a0, a1 = c * CH, min(nf, (c + 1) * CH); tmp = path(c) + '.part.mp4'
    p = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{st.W}x{st.H}', '-r', str(st.fps), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for k in range(a0, a1): p.stdin.write(st.frame(k / st.fps).tobytes())
    p.stdin.close(); p.wait(); os.replace(tmp, path(c)); return c
todo = [c for c in range(nch) if not os.path.exists(path(c))]
for f in glob.glob(os.path.join(cd, '*.part.mp4')): os.remove(f)
ncpu = max(1, min(os.cpu_count() or 1, 8)); done_now = 0; per = None
print(f'{len(todo)} of {nch} one-second chunks to go ({q}, {st.W}x{st.H}, {ncpu} cores)', flush=True)
with mp.get_context('fork').Pool(ncpu) as pool:
    while todo:
        batch, todo = todo[:ncpu], todo[ncpu:]; tb = time.time()
        for c in pool.imap_unordered(work, batch): done_now += 1
        per = time.time() - tb
        if time.time() - T0 + per > a.budget: break
left = sum(1 for c in range(nch) if not os.path.exists(path(c)))
if left == 0: print(f'DONE: all {nch} chunks rendered. Next: python scripts/assemble.py {a.story}')
else: print(f'PAUSED: {nch - left}/{nch} chunks done ({done_now} this round, ~{per:.0f}s per {ncpu} chunks). Run the same command again to continue.')
