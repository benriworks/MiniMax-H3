"""Edit 16:9 theatrical fan concept. 30 Hz, 30.0 s. No external movie assets."""

from pathlib import Path
import cv2, numpy as np, argparse, subprocess, math
from functools import lru_cache
from PIL import Image, ImageFont, ImageDraw

HERE = Path(__file__).resolve().parent
O = HERE.parents[2] / "outputs" / "content-projects" / HERE.name
Q = O / "_private"
cv2.setNumThreads(4)


def shot(scene, n, small):
    im = cv2.imread(
        str(Q / scene / f"{n:04d}.jpg"), cv2.IMREAD_REDUCED_COLOR_2 if small else cv2.IMREAD_COLOR
    )
    assert im.shape == ((1080, 1920, 3) if small else (2160, 3840, 3))
    return im


@lru_cache(maxsize=4)
def dial(number):
    # Generate the countdown at oversize resolution, independently of the tunnel.
    n = 1536
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2.0 - 1
    r = np.hypot(x, y)
    phi = np.arctan2(y, x)
    font = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", 835)
    layer = Image.new("L", (n, n))
    d = ImageDraw.Draw(layer)
    box = font.getbbox(str(number))
    d.text(((n - box[0] - box[2]) // 2, (n - box[1] - box[3]) // 2), str(number), fill=255, font=font)
    shape = np.asarray(layer)
    sdf = cv2.distanceTransform(shape, cv2.DIST_L2, 3)
    arc = (
        np.exp(-(((r - 0.705) / 0.004) ** 2)) * 0.62 * np.clip(np.cos(phi * 3 + 0.23) * 2 + 0.27, 0, 1)
    )
    inner = np.clip(sdf / 4.0, 0, 1)
    text = inner * (0.73 + 0.19 * (1 - y) + 0.22 * np.exp(-(((sdf - 7) / 5) ** 2)))
    opacity = inner * 0.98 + 0.8 * np.exp(-np.power(r / 0.57, 4)) + arc
    shade = np.stack([text * 1.14 + arc, text * 1.08 + arc * 0.87, text * 0.928 + arc * 0.23], 2)
    soft = cv2.resize(cv2.GaussianBlur(cv2.resize(shade, (256, 256)), (0, 0), 4), (n, n))
    tint = np.clip(shade + soft * np.array([0.34, 0.16, 0.025], dtype=np.float32), 0, 1)
    return np.uint8(np.dstack((tint, np.clip(opacity, 0, 1))) * 255)


def smooth(t):
    x = min(1, max(0, t))
    return x * x * (3.0 - 2 * x)


def compose(n, small=False, refine=True):
    if n < 270:
        im = shot("aperture", n, small)
    elif n < 570:
        k = n - 270
        im = shot("vault", k, small)
        for j, gate in enumerate((60, 150, 210)):
            f = k - gate
            if not -29 <= f <= 16:
                continue
            a = smooth((f + 29) / 10.0) * (1.0 - smooth((f - 2) / 13.0))
            z = 0.25 + 0.27 * smooth((f + 29) / 34) + 0.31 * max(0, f / 16) ** 2
            if refine:
                z = 0.31 + 0.31 * smooth((f + 29) / 34) + 0.33 * max(0, f / 16) ** 2
            half = round(z * im.shape[0] / 2)
            y, x = im.shape[0] // 2, im.shape[1] // 2
            mask = (
                cv2.resize(dial(3 - j), (2 * half, 2 * half), interpolation=cv2.INTER_LINEAR).astype(
                    np.float32
                )
                / 255
            )
            crop = im[y - half : y + half, x - half : x + half]
            crop[:] = np.uint8(
                np.minimum(255, crop * (1.0 - a * mask[:, :, 3:]) + a * mask[:, :, :3] * 255)
            )
        if k >= 286:
            im = cv2.addWeighted(
                im, 1 - smooth((k - 286) / 14), shot("cosmos", 0, small), smooth((k - 286) / 14), 0
            )
    else:
        im = shot("cosmos", n - 570, small)
    if refine and 248 <= n <= 293:
        # Roll off the transition through white, preserving the movement of both cameras.
        im = cv2.convertScaleAbs(
            im, alpha=1.0 - 0.185 * smooth((n - 248) / 15.0) * (1 - smooth((n - 278) / 15.0))
        )
    return im


def render(version, small):
    dst = O / version
    film = dst / f"prism-theater-{version}.mp4"
    if film.exists():
        raise FileExistsError(film)
    res = "1920x1080" if small else "3840x2160"
    cmd = [
        "ffmpeg",
        "-n",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pixel_format",
        "bgr24",
        "-video_size",
        res,
        "-framerate",
        "30",
        "-i",
        "pipe:0",
        "-i",
        str(dst / "theater.wav"),
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "h264_nvenc",
        "-preset",
        "p6",
        "-rc",
        "vbr",
        "-cq",
        "19" if small else "17",
        "-b:v",
        "0",
        "-g",
        "60",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        str(film),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for n in range(900):
            frame = compose(n, small, version != "v01")
            enc.stdin.write(memoryview(frame))
            if n % 150 == 0:
                print("frame", n, flush=True)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError(film)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("version")
    ap.add_argument("--half", action="store_true")
    args = ap.parse_args()
    render(args.version, args.half)
