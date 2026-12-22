"""Story runner: takes a list of shots, renders frames, applies per-shot camera shake, captions, sfx, music, voice.
This is the glue between the engine and a concrete story (story_luxen/story.json)."""
import json, os, math, subprocess, sys
import numpy as np
from PIL import Image
from .blocky import Cam, render
from .look import Sky, LIGHT
from .fx import captions, rain, impact, speed_lines, bloom_vig, ring
from .people import faces
from .sets import make_shot

FPS = 30

def load_story(path):
    with open(path) as f: return json.load(f)

def render_shot(shot, W, H, sky_obj):
    """Render all frames of one shot. Returns list of PIL images."""
    frames = []
    cam0 = shot['cam']; boxes = shot['boxes']; decals = shot.get('decals', [])
    sky_name = shot.get('sky', 'day'); light = LIGHT[sky_name]
    dur = shot['dur']; n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        cam = Cam(cam0['pos'], cam0['target'], cam0.get('fov', 55))
        if shot.get('shake', 0) > 0:
            s = shot['shake'] * math.sin(t * 40) * (1 - t / dur)
            cam.pos = cam.pos + np.array([s * 0.6, s * 0.4, 0])
        img = render(boxes, cam, W, H, sky_img=sky_obj.__getattribute__(sky_name)(t + shot.get('t', 0)), **{k: v for k, v in light.items() if k != 'ground'}, ground=shot.get('ground', light.get('ground', (118, 184, 98))))
        depth = []
        render(boxes, cam, W, H, sky_img=sky_obj.__getattribute__(sky_name)(t + shot.get('t', 0)), **{k: v for k, v in light.items() if k != 'ground'}, ground=shot.get('ground', light.get('ground', (118, 184, 98))), depth_out=depth, transparent=False)
        # apply decals (faces, prints) using depth
        faces(img, cam, depth[0] if depth else None, decals)
        if shot.get('rain'): rain(img, t + shot.get('t', 0), strength=shot.get('rain', 1.0))
        if shot.get('impact'):
            imp = shot['impact']; impact(img, imp['x'], imp['y'], imp['p'](t), k=imp.get('k', 1.0))
        if shot.get('speed', 0) > 0:
            speed_lines(img, W // 2, H // 2, shot['speed'] * (1 - t / dur))
        if shot.get('ring'):
            r = shot['ring']; ring(img, r['x'], r['y'], r['r'](t), r['a'](t), r.get('col', (205, 190, 255)), r.get('w', 10))
        captions(img, t + shot.get('t', 0), shot.get('caps', []), shot.get('hot', set()), y_frac=shot.get('cap_y', 0.69))
        img = bloom_vig(img, strength=shot.get('bloom', 0.2), vig_k=shot.get('vig', 0.14))
        frames.append(img.convert('RGB'))
    return frames

def render_story(story_path, out_dir, W=720, H=1280, quality='clean'):
    story = load_story(story_path)
    sky_obj = Sky(W, H)
    os.makedirs(out_dir, exist_ok=True)
    chunks = []
    for shot in story['shots']:
        frames = render_shot(shot, W, H, sky_obj)
        chunk_path = os.path.join(out_dir, shot['name'] + '.mp4')
        # write frames to a temp dir and encode with ffmpeg
        tmp = os.path.join(out_dir, '_tmp_' + shot['name'])
        os.makedirs(tmp, exist_ok=True)
        for i, fr in enumerate(frames):
            fr.save(os.path.join(tmp, f'frame_{i:05d}.png'))
        subprocess.run(['ffmpeg', '-y', '-r', str(FPS), '-i', os.path.join(tmp, 'frame_%05d.png'), '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-pix_fmt', 'yuv420p', chunk_path], check=True)
        # cleanup
        for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
        os.rmdir(tmp)
        chunks.append(chunk_path)
    # concat
    listfile = os.path.join(out_dir, 'concat.txt')
    with open(listfile, 'w') as f:
        for c in chunks: f.write(f"file '{os.path.basename(c)}'\n")
    final = os.path.join(out_dir, 'final.mp4')
    subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', listfile, '-c', 'copy', final], check=True)
    return final
