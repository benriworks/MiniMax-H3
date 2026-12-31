#!/usr/bin/env python3
"""Download one finished Colab MP4 to a Windows drive and verify it before publishing."""

import argparse
import base64
import errno
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile


def invoke(argv, *, timeout, label, capture=False):
    try:
        return subprocess.run(
            argv, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, check=True, timeout=timeout,
        ).stdout
    except subprocess.TimeoutExpired:
        raise ValueError(f"{label} timed out ({timeout}s).") from None
    except subprocess.CalledProcessError as error:
        raise ValueError(f"{label} failed (exit {error.returncode}).") from None


def windows_path(path):
    data = invoke(["wslpath", "-w", str(path)], timeout=10, label="wslpath", capture=True)
    return os.fsdecode(data).rstrip("\r\n")


def probe_video(path, probe):
    target = windows_path(path) if probe.lower().endswith(".exe") else str(path)
    data = invoke(
        [probe, "-v", "error", "-protocol_whitelist", "file", "-f", "mov",
         "-select_streams", "V:0", "-show_entries", "stream=width,height:format=duration",
         "-of", "json", target],
        timeout=60, label="MP4 probe", capture=True,
    )
    try:
        info = json.loads(data)
        stream = info["streams"][0]
        duration = float(info["format"]["duration"])
        if stream["width"] <= 0 or stream["height"] <= 0 or not math.isfinite(duration) or duration <= 0:
            raise ValueError
    except (IndexError, KeyError, TypeError, ValueError):
        raise ValueError("No valid video stream with positive duration found.") from None
    return duration


def publish(stage, output):
    # Linking publishes a complete verified inode and fails if the destination exists.
    try:
        os.link(stage, output)
        return
    except OSError as error:
        if error.errno not in {errno.ENOTSUP, errno.EPERM, errno.EACCES, errno.ENOSYS, errno.EXDEV, errno.EINVAL}:
            raise
    # Some Windows volumes reject hard links. File.Move's two-argument overload
    # moves within this same directory and fails on a competing destination.
    ps = shutil.which("powershell.exe")
    if not ps:
        raise ValueError("The filesystem rejected hard links and powershell.exe is unavailable.")
    paths = ["'" + windows_path(p).replace("'", "''") + "'" for p in (stage, output)]
    code = "$ErrorActionPreference='Stop'\n[IO.File]::Move(" + ", ".join(paths) + ")"
    encoded = base64.b64encode(code.encode("utf-16-le")).decode("ascii")
    invoke([ps, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
           timeout=30, label="Windows file move")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", required=True, help="Name of the existing Colab session")
    parser.add_argument("--remote", required=True, help="Completed MP4 under /content/")
    parser.add_argument("--output", required=True, type=Path, help="New MP4 path under /mnt/<drive>/")
    parser.add_argument("--sha256", required=True, help="64 hex characters from the completed remote MP4")
    parser.add_argument("--timeout", type=int, default=300, help="Download deadline in seconds (default: 300)")
    parser.add_argument("--cli", type=Path, default=Path.home() / ".venvs/colab-cli/bin/colab",
                        help="Colab CLI executable")
    args = parser.parse_args()
    remote = PurePosixPath(args.remote)
    output = args.output
    if not args.session.strip() or any(ord(c) < 32 for c in args.session):
        parser.error("--session must be a nonempty name without control characters")
    if remote.parts[:2] != ("/", "content") or ".." in remote.parts or remote.suffix.lower() != ".mp4":
        parser.error("--remote must be an MP4 under /content/")
    if not re.match(r"^/mnt/[a-z]/", str(output)) or ".." in output.parts or output.suffix.lower() != ".mp4":
        parser.error("--output must be an absolute Windows-drive MP4 path such as /mnt/c/Users/me/render.mp4")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", args.sha256) or args.timeout <= 0:
        parser.error("--sha256 must be a SHA-256 hex digest and --timeout must be positive")
    if os.path.lexists(output):
        raise ValueError("Output already exists. Choose a new filename.")
    probe = shutil.which("ffprobe") or shutil.which("ffprobe.exe")
    if not probe:
        raise ValueError("ffprobe or ffprobe.exe must be available on the Ubuntu PATH.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".colab-", suffix=".mp4", delete=False) as temp:
        stage = Path(temp.name)
    try:
        invoke([str(args.cli.expanduser()), "--auth=oauth2", "download", "-s", args.session,
                "--", str(remote), str(stage)], timeout=args.timeout, label="Colab download")
        size = stage.stat().st_size
        if not size:
            raise ValueError("Downloaded file is empty.")
        with stage.open("rb") as fp:
            digest = hashlib.file_digest(fp, "sha256").hexdigest()
        if digest != args.sha256.lower():
            raise ValueError("SHA-256 mismatch. The downloaded file was discarded.")
        duration = probe_video(stage, probe)
        publish(stage, output)
        print(json.dumps({"output": str(output), "bytes": size, "duration_seconds": duration,
                          "sha256": digest}, ensure_ascii=False))
    finally:
        stage.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"fetch_video: {error}", file=sys.stderr)
        sys.exit(1)
