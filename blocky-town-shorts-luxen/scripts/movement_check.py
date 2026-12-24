import argparse, json, os, subprocess, random
import numpy as np
from PIL import Image

def ffmpeg(): return '/workspace/homes/794d93a5401154aa64e8319f/.local/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2'

def frame(video, t, out):
    subprocess.run([ffmpeg(), '-ss', str(t), '-i', video, '-frames:v', '1', '-q:v', '2', out, '-y'], capture_output=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('story')
    ap.add_argument('--video', default=None)
    ap.add_argument('--threshold', type=float, default=2.0)
    args = ap.parse_args()
    sd = os.path.dirname(os.path.abspath(args.story))
    video = args.video or os.path.join(sd, 'final.mp4')
    if not os.path.exists(video):
        raise SystemExit('final.mp4 missing')
    import wave
    # duration from video? use story END estimate or ffprobe; use 10 samples
    # get duration via ffmpeg
    r = subprocess.run([ffmpeg(), '-i', video], capture_output=True, text=True)
    dur = None
    for line in r.stderr.splitlines():
        if 'Duration' in line:
            part = line.split('Duration:')[1].split(',')[0].strip()
            h,m,s = part.split(':')
            dur = int(h)*3600 + int(m)*60 + float(s)
    if dur is None:
        raise SystemExit('cannot read duration')
    random.seed(42)
    times = [random.uniform(1.0, dur-1.0) for _ in range(4)]
    diffs = []
    for t in times:
        f1 = '/tmp/mc1.jpg'; f2='/tmp/mc2.jpg'
        frame(video, t, f1); frame(video, t+0.5, f2)
        a = np.asarray(Image.open(f1).convert('L'), dtype=np.float32)
        b = np.asarray(Image.open(f2).convert('L'), dtype=np.float32)
        diffs.append(float(np.abs(a-b).mean()))
    print('frame diffs (0.5s apart):', [round(d,2) for d in diffs])
    if any(d < args.threshold for d in diffs):
        print('MOVEMENT CHECK: FAIL - characters did not move enough')
        raise SystemExit(1)
    print('MOVEMENT CHECK: PASS')

if __name__ == '__main__':
    main()
