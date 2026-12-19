"""Use the fixed 95s clip only. No discovery of neighbouring media or unedited masters."""

from pathlib import Path
import os, json
from voice import OUT, HERE, sha
import cv2

CLIP_HASH = "939e568ed7cb3a3d57aa075c5db38871ad9837dcdadb916d2aab4a9a0a327edf"
CACHE = OUT / "_private" / "paint-input-r1"
MUSIC_HASH = "c665e20b826b5a13a9ea26500cf8a68cd0dbd81b2a7126a38d1409a31c4b7abf"
FPS = 30
CANVAS = (722, 447, 3118, 1843)
PROMPT = (1582, 15, 2258, 193)
FOLLOW = (1582, 15, 2258, 150)
TOOLS = (356, 96, 1642, 240)


def save(p, data):
    p.parent.mkdir(exist_ok=True, parents=True)
    p.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf8"))


def info(p, root=OUT):
    return dict(path=p.relative_to(root).as_posix(), bytes=p.stat().st_size, sha256=sha(p))


def clip():
    src = Path(os.environ["SKY_CLIP"])
    if src.name != "skydive-paint-demo_4k.mp4" or sha(src) != CLIP_HASH:
        raise ValueError("Only the verified cut may be opened")
    return src


def source_frame(n):
    # The first section is a preview and the next section uses the original request.
    if n < 37 * FPS:
        return None
    if n < 44 * FPS:
        return max(260, 240 + 4 * (n - 37 * FPS))
    if n < 52 * FPS:
        return 36 * FPS + 2 * (n - 44 * FPS)
    if n < 95 * FPS:
        return n
    return None


def extract():
    src = clip()
    manifest = {
        "purpose": "Windows Paint, typed prompts only",
        "source": info(src, src.parent),
        "frames": 2818,
        "audio": False,
        "size": [3840, 2160],
        "duration": 95,
        "recorded": "2026-12-19",
        "rectangles": {"canvas": CANVAS, "request": PROMPT, "change": FOLLOW, "tools": TOOLS},
        "timebase": "30fps display by original presentation timestamp; request at 2.2 s, change at 54.5 s",
        "focus": ["8.67–17.97: inner window only", "18–94.97: canvas, tool strip and prompt crops only"],
    }
    CACHE.mkdir(exist_ok=True, parents=True)
    for sub in ("stage", "input", "tool", "stills"):
        (CACHE / sub).mkdir(exist_ok=True)
    cap = cv2.VideoCapture(str(src))
    assert int(cap.get(3)) == 3840 and int(cap.get(4)) == 2160
    needed = set(filter(None, (source_frame(n) for n in range(95 * FPS))))
    stills = {
        round(t * FPS)
        for t in [
            27,
            31,
            36,
            46,
            52,
            53.5,
            54.5,
            56,
            60.4,
            60.5,
            61,
            64,
            67,
            70,
            72,
            78,
            80.6,
            81.2,
            82.3,
            85,
            88,
            92,
            93,
            94.5,
        ]
    }
    mapping = {}
    stamps = []

    def dump(folder, index, im):
        assert cv2.imwrite(str(CACHE / folder / f"{index:04d}.png"), im, [cv2.IMWRITE_PNG_COMPRESSION, 1])

    def crop(x, y, x2, y2):
        return raw[y:y2, x:x2]

    i = 0
    while cap.grab():
        t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        stamps.append(round(t, 6))
        n = round(t * FPS)
        if n not in needed and n not in stills and not 0 <= n <= 83 and not 750 <= n <= 818:
            i += 1
            continue
        ok, raw = cap.retrieve()
        assert ok
        if n <= 83:
            dump("input", n, crop(*PROMPT))
        if 52 * FPS <= n <= 56 * FPS:
            dump("input", n, crop(*FOLLOW))
        if n in stills:
            dump("stills", n, crop(*CANVAS))
        if n >= 750 and n < 52 * FPS:
            dump("tool", n, crop(*TOOLS))
        if n in needed:
            panel = crop(*CANVAS) if n >= 540 else crop(340, 122, 3500, 1962)
            dump("stage", n, cv2.resize(panel, (1272, 740), interpolation=cv2.INTER_AREA))
            mapping[n] = i
        i += 1
    cap.release()
    assert i == 2818 and len(mapping) > 1200
    for sub in ("stage", "input", "stills", "tool"):
        valid = sorted(int(f.stem) for f in (CACHE / sub).glob("*.png"))
        assert valid
        mapping1 = {str(k): min(valid, key=lambda t: abs(t - k)) for k in range(2850)}
        save(CACHE / (sub + ".json"), mapping1)
    assert all(b >= a for a, b in zip(stamps, stamps[1:]))
    save(CACHE / "pts.json", stamps)
    manifest["frames_prepared"] = len(mapping)
    manifest["reference_shots"] = [info(p) for p in sorted((CACHE / "stills").glob("*.png"))]
    manifest["references"] = [info(OUT / "official" / "guide-windows.png")]
    save(HERE / "media.json", manifest)
    print(i, len(mapping), stamps[-1])


if __name__ == "__main__":
    extract()
