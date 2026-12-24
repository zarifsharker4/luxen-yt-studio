"""Step 5: join the chunks, build the soundtrack (music + sound effects + optional voice), write final.mp4.
Usage: python scripts/assemble.py story.json [--quality fast|standard|hd]"""
import argparse, os, subprocess, sys
from common import HERE, ffmpeg, work_dir
from engine.story import Story
from engine import audio
ap = argparse.ArgumentParser(); ap.add_argument('story'); ap.add_argument('--quality', default=None); a = ap.parse_args()
st = Story(a.story, a.quality); FF = ffmpeg(); wd = work_dir(a.story)
# auto-pick the quality whose chunks actually exist
q = a.quality
if not q:
    for cand in ('clean', 'standard', 'fast', 'hd'):
        if os.path.isdir(os.path.join(wd, f'chunks_{cand}')):
            q = cand; break
q = q or st.spec.get('quality', 'standard')
cd = os.path.join(wd, f'chunks_{q}')
nch = (int(round(st.END * st.fps)) + st.fps - 1) // st.fps; miss = [c for c in range(nch) if not os.path.exists(os.path.join(cd, f'c{c:04d}.mp4'))]
if miss: sys.exit(f'{len(miss)} chunks still missing - run scripts/render.py again first')
lst = os.path.join(cd, 'list.txt'); open(lst, 'w').write(''.join(f"file 'c{c:04d}.mp4'\n" for c in range(nch)))
wav = audio.build(st, os.path.join(wd, 'soundtrack.wav'))
# voice-only track: same voice lines and timing, no music or sound effects
import shutil
voice_src = os.path.join(os.path.dirname(os.path.abspath(a.story)), 'voice.wav')
voice_only = os.path.join(os.path.dirname(os.path.abspath(a.story)), 'voice_only.wav')
if os.path.exists(voice_src):
    shutil.copyfile(voice_src, voice_only)
    print(f'voice-only track: {voice_only}')
out = os.path.join(os.path.dirname(os.path.abspath(a.story)), 'final.mp4')
subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True)
print(f'FINISHED: {out}  ({st.END:.1f}s, {st.W}x{st.H})')
