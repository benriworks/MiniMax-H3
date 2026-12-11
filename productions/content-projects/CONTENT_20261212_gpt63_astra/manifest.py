"""Public fingerprint index. No signed links, workspace identifiers or raw receipts."""

import platform, subprocess, datetime
from register import D, R, C, O, json
from voice import lines
from verify import digest, release, save


def record(path):
    return dict(path=path.relative_to(R).as_posix(), bytes=path.stat().st_size, sha256=digest(path))


def run():
    kinds = [k for k in ("short", "full") if (release(k) / "checks.json").exists()]
    samples = [
        C / p
        for p in [
            "chatgpt62-chat-full-v01.mp4",
            "title.png",
            "demo-shot.png",
            "markers.json",
            "persist.png",
            "score.png",
            "notice.png",
        ]
    ]
    samples += [R / "studio/public/template-assets/NotoSansJP-Variable.ttf", O / "refs/InterTight.ttf"]
    data = dict(
        project=D.name,
        version="v01",
        date_jst="2026-12-12",
        base_commit="a511022",
        python=platform.python_version(),
        ffmpeg=subprocess.check_output(["ffmpeg", "-version"])
        .decode()
        .splitlines()[0]
        .split(" Copyright")[0],
        media_root=O.relative_to(R).as_posix(),
        inputs=list(map(record, samples)),
        videos={},
        voice={},
        published=False,
        human_listening=False,
    )
    active = set()
    for k in kinds:
        dr = release(k)
        names = ["timeline.json", "audio.json", "captions.srt"]
        items = [dr / f for f in names] + [
            O / f"youtube/v01/{k}-{f}" for f in ("cover.jpg", "description.txt", "title.txt")
        ]
        data["videos"][k] = dict(
            checks=json.loads((dr / "checks.json").read_text()), files=list(map(record, items))
        )
        active.update(r["file"] for r in lines()[k] if r.get("file"))
    data["voice"] = {
        name: [record(O / "voice" / f"{name}.{ext}") for ext in ["wav", "json"]]
        for name in sorted(active)
    }
    data["exercise"] = record(O / "release/v01/check-the-chime.mp4")
    data["source_files"] = [
        record(p) for p in sorted(D.iterdir()) if p.suffix in {".cpp", ".py", ".txt"}
    ]
    data["article"] = [record(p) for p in sorted((O / "article/v01").rglob("*")) if p.is_file()]
    data["bundles"] = [record(p) for p in sorted((O / "delivery").glob("*.zip"))]
    save(D / "media-manifest.json", data)


if __name__ == "__main__":
    run()
