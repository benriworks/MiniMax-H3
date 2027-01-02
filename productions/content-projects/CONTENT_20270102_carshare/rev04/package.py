"""Attach the title, description, captions and a local-only blog draft to a checked export."""
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image

job = Path(__file__).parent
base = Path(sys.argv[1])
version = sys.argv[2]
dest = base / "Exports" / version
checks = base / "Renders" / version
stills = base / "Frames/v002/article"
slug = "mitsui-carshare-key"
draft = job / "article" / (slug + ".mdx")
post = ["youtube-title.txt", "youtube-description.txt", "japanese.srt"]


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def attach():
    for folder in [checks, checks / "review"]:
        qc = json.loads((folder / "qc.json").read_text())
        result = json.loads((folder / "shorts.json").read_text(encoding="utf8"))
        assert result["ok"] and not result["warnings"] and not result["failed"]
        assert qc["sha256"] == digest(dest / qc["file"])
        assert qc["frames"] == 1799 and not qc["black"] and not qc["center_blank"] and not qc["unexpected_static"]
    words = [(job / ("voice2.json" if i else "voice.json")) for i in range(2)]
    first, second = [json.loads(path.read_text(encoding="utf8"))["display"] for path in words]
    spoken = "".join(first[:3]+second[3:])
    cues = (job/"posting/japanese.srt").read_text(encoding="utf8").strip().split("\n\n")
    assert len(cues) == 22 and "".join("".join(c.splitlines()[2:]) for c in cues) == spoken
    note = "アプリデザインはリニューアルされている可能性があります"
    layout = json.loads((checks / "layout.json").read_text(encoding="utf8"))
    screens = ["".join(x[0] for x in row[1]) for row in layout["labels"]]
    assert sum(note in s for s in screens) == 7
    assert note in draft.read_text(encoding="utf8") and note in (job/"posting/youtube-description.txt").read_text(encoding="utf8")
    assert Image.open(dest / "thumbnail.jpg").size == (1080, 1920)
    files = {
        "content/guides/" + draft.name: draft,
        "article/README.md": job / "article/README.md",
        "article/SOURCES_JA.md": job / "article/SOURCES_JA.md",
        "article/stills.json": stills / "stills.json",
    }
    for name in post:
        files["posting/" + name] = job / "posting" / name
    body = draft.read_text(encoding="utf8")
    manifest = json.loads((stills / "stills.json").read_text())
    assert set(manifest) == {"key", "return", "sign"}
    for name, entry in manifest.items():
        photo = stills / (name + ".jpg")
        link = "/images/articles/" + slug + "/" + photo.name
        assert link in body and digest(photo) == entry["sha256"]
        with Image.open(photo) as pic:
            assert pic.size == (1600, 900)
            pic.verify()
        files["public" + link] = photo
    extra = dest / "article.zip"
    assert not any((dest / name).exists() for name in post + [extra.name])
    assert not (checks / "delivery.json").exists()
    for name in post:
        source = job / "posting" / name
        with (dest / name).open("xb") as out:
            out.write(source.read_bytes())
        assert digest(dest / name) == digest(source)
    with ZipFile(extra, "x", compression=ZIP_DEFLATED) as bundle:
        for arc, src in files.items():
            data = src.read_bytes()
            if arc == "article/README.md":
                data = data.replace(b"](mitsui-carshare-key.mdx)", b"](../content/guides/mitsui-carshare-key.mdx)")
            bundle.writestr(arc, data)
    with ZipFile(extra) as bundle:
        assert bundle.testzip() is None and set(bundle.namelist()) == set(files)
        for arc, src in files.items():
            if arc != "article/README.md":
                assert bundle.read(arc) == src.read_bytes()
    names = ["carshare-" + version + ".mp4", "carshare-review.mp4", "thumbnail.jpg", extra.name] + post
    result = {name: {"bytes": (dest / name).stat().st_size, "sha256": digest(dest / name)} for name in names}
    with (checks / "delivery.json").open("x") as fp:
        json.dump(result, fp, indent=2)
    print(json.dumps(result))


if __name__ == "__main__":
    attach()
