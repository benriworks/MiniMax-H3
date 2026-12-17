"""Project paths. The source worktree and ignored media may reside in separate clones."""
import json, os, sys, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MEDIA = Path(os.environ.get("PHP_MEDIA_ROOT", ROOT)).resolve()
OUT = MEDIA/"outputs/content-projects"/HERE.name
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT))

def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def record(path,base=OUT):
    path=Path(path)
    return dict(path=path.relative_to(base).as_posix(),bytes=path.stat().st_size,sha256=digest(path))

def read(p):
    return Path(p).read_text(encoding="utf-8")

def data(p):
    return json.loads(read(p))

def write(p,obj):
    p=Path(p)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
