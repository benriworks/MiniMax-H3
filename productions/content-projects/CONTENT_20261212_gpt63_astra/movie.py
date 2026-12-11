import json, sys, time, traceback
from scenes import *
from audio_mix import release
from pathlib import Path


def draw(f, r, n, total, section):
    key = r["id"]
    u = n / max(1, r["n"] - 1)
    t = n / 24
    now = (r["start"] + n) / 24
    f.bg(now, [0, 1, 0, 1][section])
    if key == "serve":
        f.intro(u, t)
    elif key == "pair":
        f.pair(u)
    elif key == "front":
        f.launch(u, t)
    elif key in ("source", "court", "court2"):
        f.source(key, u, t)
    elif key in ("mark", "play", "beats", "elapsed", "elapsed2", "diff", "diff2", "where"):
        f.timing(key, u, t)
    elif key in ("tilt", "net", "above"):
        f.orbitcourt(key, u, t)
    elif key in ("stail", "guy", "woman", "guess", "gap", "think", "bench", "plans", "price", "back"):
        f.talk(key, u, t)
    elif key in ("ask", "ask2"):
        f.prompt(key, u, t)
    else:
        f.explain(key, u, t)
    if key == "demo":
        return
    f.cap(r, t)
    f.tag(section, total, now, final=key == "serve")
    if key in ("stail", "out") and t > r["n"] / 24 - 1.04:
        f.center(
            505 if f.v else 960,
            1505 if f.v else 975,
            "音声　VOICEVOX Nemo",
            36 if f.v else 31,
            MUTED,
            580,
        )


def render(kind, job):
    f = Board(kind == "short")
    dr = release(kind)
    seq = json.loads((dr / "timeline.json").read_text())
    frames = seq[-1]["end"]
    total = frames / 24
    check = job == "check"
    if check:
        out = O / "qa" / kind
        out.mkdir(exist_ok=True)
        thumbs = []
    else:
        enc = encode(dr / f"gpt63-astra-{kind}-v01.mp4", dr / "mix.m4a", kind, 18)
    section = 0
    start = time.time()
    issues = []
    for r in seq:
        key = r["id"]
        if key in ("guy", "think", "plans"):
            section += 1
        for n in ([0, int(r["n"] * 0.67), r["n"] - 1] if check else range(r["n"])):
            try:
                draw(f, r, n, total, section)
            except Exception as e:
                if not check:
                    raise
                print(key, repr(e), flush=True)
                issues.append(key)
                break
            if check and n == int(r["n"] * 0.67):
                f.write(out / (key + ".jpg"))
                thumbs.append(
                    cv2.resize(
                        f.data[:, :, :3], (248, 441) if f.v else (416, 234), interpolation=cv2.INTER_AREA
                    )
                )
            if not check:
                enc.stdin.write(f.data)
        if not check:
            print(key, r["end"], round(time.time() - start, 1), flush=True)
    if check:
        nc = 5 if f.v else 4
        for page, i in enumerate(range(0, len(thumbs), nc * 4)):
            tiles = thumbs[i : i + nc * 4]
            while len(tiles) % nc:
                tiles.append(np.zeros_like(thumbs[0]))
            cv2.imwrite(
                str(O / f"qa/{kind}-{page}.jpg"),
                np.vstack([np.hstack(tiles[z : z + nc]) for z in range(0, len(tiles), nc)]),
            )
        print(kind, issues)
        if issues:
            sys.exit(1)
    else:
        enc.stdin.close()
        assert enc.wait() == 0
        (dr / "ink.json").write_text(json.dumps(sorted(f.audit), ensure_ascii=False))
    print(time.time() - start)


if __name__ == "__main__":
    render(*sys.argv[1:])
