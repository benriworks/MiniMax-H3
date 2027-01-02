"""Shared paths and 24fps editorial timings. Never write over a previous cut."""
from pathlib import Path
import sys, hashlib, json, os
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT),str(HERE.parent/'CONTENT_20261231_ai_year')]
MEDIA=Path(os.getenv("DASH_MEDIA","E:/CodexMedia/Projects/AIStartDash"))
SRC=MEDIA/"Source/v001"
AU=MEDIA/"Audio/v001"
FR=MEDIA/"Frames/v001"
OUT=MEDIA/"Exports/v001"
R=MEDIA/"Renders/v001"
OPEN=Path("E:/CodexMedia/Libraries/ShortsOpeners/20270102/Exports/v002/03-opener-clean-7s.mp4")
FONT=ROOT/'studio/public/template-assets/NotoSansJP-Variable.ttf'
W,H=1080,1920
FPS=24
DUR=59
MUSIC_AT=4.875
STEPS=[11,19,27,35,44]
def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
assert digest(OPEN)=="225e5fb4f55114f5fc277baacac8750918902e5ae08c88151743c27ecfe0f76b"
def write(p,data):
    with p.open("x",encoding="utf8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
        f.write("\n")
def read(p):
    return json.loads(p.read_bytes())
