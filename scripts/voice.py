"""Optional: use the user's own voice-over instead of the generated voice. Converts their audio file to voice.wav next to
story.json and points the story at it, so shots are timed to the real narration.
(Pair it with scripts/voicegen.py when you want the free generated narrator voice instead.)
Usage: python scripts/voice.py story.json path/to/voice.(mp3|m4a|wav)"""
import json, os, sys
from common import to_wav
story, src = sys.argv[1], sys.argv[2]
dst = os.path.join(os.path.dirname(os.path.abspath(story)), 'voice.wav'); to_wav(src, dst)
spec = json.load(open(story)); spec['voice'] = 'voice.wav'; json.dump(spec, open(story, 'w'), indent=1)
print('voice set:', dst)
