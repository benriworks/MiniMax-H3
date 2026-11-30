#!/usr/bin/env python3
"""Poll the Colab CLI from Ubuntu. All reported CU figures are account-wide."""

import argparse
import math
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

DEFAULT_CLI = Path.home() / ".venvs/colab-cli/bin/colab"
ENDPOINT = r"[A-Za-z0-9][A-Za-z0-9._-]{0,254}"
SESSION = re.compile(
    rf"\[[^\]\x00-\x1f]+\] ({ENDPOINT}) \| Hardware: ([A-Za-z0-9_-]+)"
    r" \| Shape: (?:Standard|High-RAM) \| Variant: [A-Z0-9_]+"
)
USAGE = re.compile(
    r"Current balance: (-?\d+\.\d{2}) compute units\n"
    r"Usage rate: (\d+\.\d{2})/hr\nActive assignments: ([0-9]{1,9})"
)
# The published CLI can prepend these update notices to either command.
NOTICE = re.compile(
    r"\[colab\] (?:A new version of Colab CLI is available: [\w.+-]+ \(current: [\w.+-]+\)"
    r"|You can run 'colab update --install' to upgrade in place\."
    r"|Run '(?:uv tool install -U|pip install --upgrade) google-colab-cli' to update\."
    r'|To silence this check, set "enable_update_check": false in ~/.config/colab-cli/settings\.json)'
)


class Unknown(Exception):
    """A sanitized reason why a read could not establish current state."""


def read_cli(cli, command, deadline):
    """Bound both the subprocess tree's lifetime and its private in-memory output."""
    try:
        child = subprocess.Popen(
            [cli, "--auth=oauth2", command], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True,
            env={**os.environ, "NO_COLOR": "1", "TERM": "dumb"},
        )
    except OSError:
        raise Unknown(f"{command}: cannot launch CLI") from None
    try:
        data = bytearray()
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout, selectors.EVENT_READ)
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise Unknown(f"{command}: timed out")
                if not selector.select(min(remaining, 60)):
                    continue
                block = os.read(child.stdout.fileno(), 8192)
                if not block:
                    break
                data.extend(block)
                if len(data) > 128 * 1024:
                    raise Unknown(f"{command}: unexpected output size")
        try:
            status = child.wait(timeout=max(0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            raise Unknown(f"{command}: timed out") from None
        if status:
            raise Unknown(f"{command}: CLI exited {status} (check local authentication/network)")
        lines = data.decode("utf-8", errors="replace").splitlines()
        return [line for line in lines if line and not NOTICE.fullmatch(line)]
    finally:
        # A helper can inherit the pipe or outlive its parent after a disconnect.
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.stdout.close()
        try:
            child.wait(timeout=0.5)
        except subprocess.TimeoutExpired:
            pass


def parse_usage(lines):
    match = USAGE.fullmatch("\n".join(lines))
    if not match:
        raise Unknown("usage: unrecognized reply")
    balance, rate, count = match.groups()
    return Decimal(balance), Decimal(rate), int(count)


def parse_sessions(lines):
    lines = [line for line in lines if not re.fullmatch(
        r"\[colab\] Pruned \d+ stale local session\(s\)\.", line
    )]
    if lines == ["[colab] No active sessions found on server."]:
        return {}
    rows = {}
    for line in lines:
        match = SESSION.fullmatch(line)
        if not match or match[1] in rows:
            raise Unknown("sessions: unrecognized or duplicate row")
        rows[match[1]] = match[2]
    if not rows:
        raise Unknown("sessions: no usable reply")
    return rows


def report(message):
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    print(f"{timestamp} {message}", flush=True)


def monitor(args):
    deadline = time.monotonic() + (args.minutes * 60 if args.minutes else 2 * args.timeout)
    seen_target = False
    last_valid = False

    def read(command):
        return read_cli(args.cli, command, min(deadline, time.monotonic() + args.timeout))

    while time.monotonic() < deadline:
        try:
            balance, rate, count = parse_usage(read("usage"))
            report(f"account balance={balance} CU, rate={rate} CU/h, assignments={count}")
            if args.min_balance is not None and balance <= args.min_balance:
                report("Balance floor reached. Monitor exiting. Runtimes may still be active.")
                return 5
            rows = parse_sessions(read("sessions"))
            # v0.8 can mask an authentication failure as an empty sessions reply.
            # Separate reads can also straddle a change to the assignments.
            if len(rows) != count:
                raise Unknown("account and session counts differ")
            last_valid = True
            if args.endpoint in rows:
                seen_target = True
                report(f"Target present ({rows[args.endpoint]}).")
            elif args.endpoint and seen_target:
                report("Previously observed target is absent from the verified session list.")
                return 0
            elif args.endpoint:
                report("Target has not been observed during this watch.")
            else:
                for endpoint, hardware in rows.items():
                    report(f"active endpoint={endpoint}, hardware={hardware}")
                if not rows:
                    report("Verified session list is empty.")
            if args.once:
                return 0 if not args.endpoint or seen_target else 3
        except Unknown as error:
            last_valid = False
            report(f"Unconfirmed: {error}.")
            if args.once:
                return 3
        next_read = min(time.monotonic() + args.interval, deadline)
        while (remaining := next_read - time.monotonic()) > 0:
            time.sleep(min(remaining, 60))
    report("Watch time elapsed. Runtime release has not been established.")
    return 4 if last_valid else 3


def positive(value):
    number = float(value)
    if not math.isfinite(number * 60) or number <= 0:
        raise argparse.ArgumentTypeError("must be finite and positive")
    return number


def cu_floor(value):
    try:
        result = Decimal(value)
    except InvalidOperation:
        result = Decimal("NaN")
    if not result.is_finite() or result < 0:
        raise argparse.ArgumentTypeError("must be finite and nonnegative")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        "Exit 0: valid snapshot or observed disappearance. 2: invalid arguments. "
        "3: state unconfirmed. 4: time elapsed. 5: account balance floor reached. "
        "130: interrupted. Every exit stops monitoring only."
    ))
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--once", action="store_true", help="read one snapshot")
    mode.add_argument("--minutes", type=positive, help="maximum wall time in minutes")
    parser.add_argument("--interval", type=positive, default=180, help="seconds between polls (180)")
    parser.add_argument("--timeout", type=positive, default=30, help="maximum seconds per CLI call (30)")
    parser.add_argument("--endpoint", help="exact endpoint to watch after it is first seen")
    parser.add_argument("--min-balance", type=cu_floor, metavar="CU", help=(
        "exit when the observed account balance is at or below CU; "
        "usage does not report cumulative consumption or per-job cost"
    ))
    parser.add_argument("--cli", type=Path, default=DEFAULT_CLI, help=f"CLI executable ({DEFAULT_CLI})")
    args = parser.parse_args()
    if args.endpoint is not None and not re.fullmatch(ENDPOINT, args.endpoint):
        parser.error("invalid endpoint; use the identifier in the sessions list")
    # Python unwinds the active CLI read and reaps its process group on disconnect.
    def disconnected(signum, frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGHUP, disconnected)
    signal.signal(signal.SIGTERM, disconnected)
    try:
        return monitor(args)
    except KeyboardInterrupt:
        report("Monitoring interrupted.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
