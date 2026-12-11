"""Re-use mute clean windows of the reviewed winter episode only."""

from design import *
import hashlib
from bisect import bisect

src = O / "_private/chatgpt62-chat-full-v01.mp4"
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "b82bfcf3659775004d62058e4e8326b2c857aeb1e45fdfba30397647274fff01"
)
windows = {
    "pair": (0.1, 5.9, (911, 175, 927, 615)),
    "man": (18.9, 25.7, (1309, 241, 526, 557)),
    "her": (7.8, 13.25, (1309, 241, 526, 557)),
    "she": (52.8, 56.55, (1309, 241, 526, 557)),
    "he": (41.1, 44.75, (1309, 241, 526, 557)),
}
if __name__ == "__main__":
    cap = cv2.VideoCapture(str(src))
    rows = []
    for key, (a, b, (x, y, w, h)) in windows.items():
        cap.set(cv2.CAP_PROP_POS_FRAMES, round(a * 24))
        thumbs = []
        raw = []
        for i in range(round((b - a) * 24)):
            ok, im = cap.read()
            assert ok
            im = im[y : y + h, x : x + w]
            raw.append(im.copy())
        np.save(O / "_private" / (key + ".npy"), np.stack(raw))
        for i in np.linspace(0, len(raw) - 1, 6).astype(int):
            thumbs.append(cv2.resize(raw[i], (210, 164), interpolation=cv2.INTER_AREA))
        rows.append(np.hstack(thumbs))
    cv2.imwrite(str(O / "qa/cast.jpg"), np.vstack(rows))


@cache(6)
def film(name):
    return np.load(O / "_private" / (name + ".npy"), mmap_mode="r")


def show(f, name, box, u, a=0, b=1, anchor=0.14):
    mov = film(name)
    i = round((len(mov) - 1) * cl(a + (b - a) * cl(u)))
    x, y, w, h = box
    data = mov[i]
    if data.mean() > 110:
        raise ValueError(("cast", name, i, data.mean()))
    im = pic(cv2.cvtColor(data, cv2.COLOR_BGR2RGBA))
    f.blit(im, x, y, w, h, 26, anchor=anchor)
    f.box(x, y, w, h, ICE, 26, 0.26, 2)
