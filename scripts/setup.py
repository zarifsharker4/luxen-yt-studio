"""Step 1: check this computer can make videos. Installs the small ffmpeg package if it is missing.
Usage: python scripts/setup.py"""
import importlib, os, shutil, subprocess, sys
ok = True
for mod, pipname in (('numpy', 'numpy'), ('PIL', 'pillow')):
    try: importlib.import_module(mod); print(f'ok      {pipname}')
    except ImportError:
        print(f'install {pipname} ...'); r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', pipname]); ok &= r.returncode == 0
if not shutil.which('ffmpeg'):
    try: import imageio_ffmpeg; print('ok      ffmpeg (imageio-ffmpeg)')
    except ImportError:
        print('install imageio-ffmpeg (video encoder) ...')
        r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'imageio-ffmpeg'])
        if r.returncode != 0:
            ok = False
            print('\nCOULD NOT INSTALL THE VIDEO ENCODER.\nTell the user: in a browser, open claude.ai > Settings > Capabilities, turn on\n'
                  '"Code execution and file creation" AND allow network access for package managers, then start a NEW chat.')
        else: print('ok      ffmpeg (imageio-ffmpeg)')
else: print('ok      ffmpeg (system)')
try:
    from PIL import ImageFont; import glob
    fonts = [p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/System/Library/Fonts/SFNSRounded.ttf'] if os.path.exists(p)]
    print('ok      font', fonts[0] if fonts else '(built-in fallback)')
except Exception as e: print('font check failed', e)
print('CPU cores:', os.cpu_count())
print('READY' if ok else 'NOT READY')
