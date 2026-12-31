"""Shared 700 x 720 RGB button. t=0 idle, 0.4 contact, 1 idle again."""
from pathlib import Path
from functools import lru_cache
from PIL import Image
import math
HOME=Path('E:/CodexMedia/Projects/AIYear2026')
FR=HOME/'Frames/v003/opening'
OUT=HOME/'Renders/v003/opening'
SOUND=HOME/'Audio/v003/opening'
CACHE=HOME/'Cache/v003/opening'
SOURCE=HOME/'Source/v003/opening'
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
BASE=ROOT/'productions/content-projects/CONTENT_20261231_codex_sound_next'
SFX=HOME.parent/'CodexSoundNext20261231/Audio/v001'
@lru_cache(maxsize=26)
def _button(n):
    with Image.open(FR/'button'/f'{n:03}.png') as im:
        return im.convert("RGB").resize((700,720),Image.Resampling.LANCZOS)
def button(t):
    t=float(t)
    if not math.isfinite(t):
        raise ValueError("finite button time required")
    # Contact is an event, so do not round up the frame before the press.
    return _button(max(0,min(25,int(t*25+1e-8)))).copy()
