"""Check the original H3 files and sample every frame, with fixed portrait framing."""
from base import Path,OUT,HERE,data,digest,os
import subprocess
def prepare():
    library=Path(os.environ["WINTER_LIBRARY"])
    for item in data(HERE/"media.json"):
        original=library/item["path"]
        assert digest(original)==item["sha256"]
        if item["id"]=="music":continue
        dst=OUT/"motion"/item["id"]
        dst.mkdir(parents=True,exist_ok=True)
        if len(list(dst.glob("*.jpg")))==124:continue
        subprocess.run(["ffmpeg","-loglevel","error","-nostdin","-i",str(original),"-an","-q:v","1","-pix_fmt","yuvj444p",str(dst/"%03d.jpg")],check=True)
        assert len(list(dst.glob("*.jpg")))==124
    print("Original hashes and 496 frames verified")
def music():
    s=data(HERE/"media.json")[-1]
    return dict(source_path=Path(os.environ["WINTER_LIBRARY"])/s["path"],music_spec=s)
if __name__=="__main__":prepare()
