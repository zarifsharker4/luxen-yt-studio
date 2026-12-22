"""Shared helpers for the command-line scripts: find ffmpeg, convert a voice file, paths."""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def ffmpeg():
    p = shutil.which('ffmpeg')
    if p: return p
    try:
        import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception: return None
def to_wav(src, dst):
    """Any audio file -> mono 44.1 kHz wav (needs ffmpeg unless it is already a wav)."""
    if src.lower().endswith('.wav') and not os.path.exists(dst): shutil.copy(src, dst); return dst
    ff = ffmpeg()
    if not ff: raise SystemExit('ffmpeg not available: run scripts/setup.py first')
    subprocess.run([ff, '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '44100', dst], check=True); return dst
def work_dir(story_path): d = os.path.join(os.path.dirname(os.path.abspath(story_path)), 'render'); os.makedirs(d, exist_ok=True); return d
