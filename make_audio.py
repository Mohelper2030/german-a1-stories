#!/usr/bin/env python3
"""Make same-origin MP3 pronunciation clips for story vocabulary."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parent
CACHE = Path.home() / '.cache/german-audio'
AUDIO = ROOT / 'audio'

def clip_name(term):
    return sha256(('de-thorsten-high-v1\0' + term).encode()).hexdigest()[:24] + '.mp3'

def generate(terms):
    AUDIO.mkdir(exist_ok=True)
    needed = [term for term in sorted(set(terms)) if not (AUDIO / clip_name(term)).is_file()]
    if not needed:
        return
    sys.path.insert(0, str(CACHE / 'lib'))
    from piper_tts import PiperVoice, SynthesisConfig
    voice = PiperVoice.load(CACHE / 'de_DE-thorsten-high.onnx')
    setup = SynthesisConfig(length_scale=1.16, volume=0.82)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'source.wav'
        mp3 = Path(tmp) / 'source.mp3'
        for term in needed:
            with wave.open(str(wav), 'wb') as target:
                voice.synthesize_wav(term, target, setup)
            subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(wav),'-codec:a','libmp3lame','-q:a','4',str(mp3)], check=True)
            (AUDIO / clip_name(term)).write_bytes(mp3.read_bytes())
    print(f'Generated {len(needed)} German pronunciation clips')
