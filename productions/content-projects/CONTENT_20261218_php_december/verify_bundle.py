"""Read-only check of the cut history and delivery package, with no API calls."""
import os
import re
import zipfile
from pathlib import Path
from base import HERE, OUT, ROOT, data, digest, read
from edit import plan, public


def check_file(row, base=OUT):
    target = base / row["path"]
    if target.stat().st_size != row["bytes"] or digest(target) != row["sha256"]:
        raise ValueError(f"Media mismatch: {row['path']}")
    return target


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    inputs = data(HERE / "dependencies.json")
    check_file(inputs["changelog"]["original"])
    for row in inputs["common"]:
        check_file(row, ROOT)
    for row in inputs["takes"]:
        check_file(row)
    for row in data(HERE / "media.json"):
        check_file(row, Path(os.environ["WINTER_LIBRARY"]))
    for row in data(HERE / "captures.json"):
        check_file(row["original"])
        check_file(row["quote"])

    archive = data(HERE / "article-qc.json")
    article = OUT / "blog-handoff/review-v01"
    with zipfile.ZipFile(check_file(archive["archive"])) as package:
        assert package.testzip() is None and len(package.namelist()) == archive["files"]
        for name in package.namelist():
            assert package.read(name) == (article / name).read_bytes(), name
    assert read(article / "article-draft-v01.md") == read(HERE / "article-draft-v01.md")
    for row in archive["assets"]:
        check_file(row, article)

    previous = set()
    for edition in ("v01", "v02", "v03"):
        cut, turns = plan(edition)
        qc = data(HERE / f"qc-{edition}.json")
        assert qc["decoded_full"] and qc["frames"] == cut["frames"]
        check_file(qc["video"])
        check_file(qc["font"], ROOT)
        assert data(check_file(qc["timeline"])) == public(cut)
        srt = read(check_file(qc["captions"])).strip().split("\n\n")
        assert len(srt) == qc["caption_pages"] == sum(len(t["caps"]) for t in turns)
        current = {check_file(row) for row in qc["takes"]}
        assert len(current) == len(turns)
        if edition != "v01":
            post = data(HERE / f"posting-{edition}.json")
            assert len(post["assets"]) == 3
            for row in post["assets"]:
                check_file(row)
            text = read(HERE / f"description-{edition}.txt")
            times = [int(m) * 60 + int(s) for m, s in re.findall(r"^(\d+):(\d+) ", text, re.M)]
            assert times == [c["first"] // cut["fps"] for c in cut["chapters"]]
            assert read(HERE / f"title-{edition}.txt").strip() == post["title"]
        if edition == "v03":
            assert data(HERE / "timeline-v03.json") == public(cut)
        print(edition, len(srt), "pages,", len(current & previous), "reused takes,", len(current - previous), "new to cut")
        previous = current
    print("Verified 3 timelines, 31 PCM inputs, 2 posting kits and article package")


if __name__ == "__main__":
    main()
