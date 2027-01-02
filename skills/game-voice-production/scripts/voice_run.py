"""Optional supervision and timing for the local CPU synthesis commands."""
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import wave

from library import temporary_directory


def parse_args(parser):
    parser.add_argument("--timing", action="store_true", help="Report load and per-take speech timings on stderr")
    parser.add_argument("--guarded", action="store_true", help="Run one memory-monitored CPU job at a time (Linux)")
    args = parser.parse_args()
    if args.guarded and not args.check:
        if not sys.platform.startswith("linux") or "--guarded" not in sys.argv:
            parser.error("Use --guarded in full on Linux with memory pressure reporting")
        # Re-execute before opening the database or importing the model runtime.
        command = [sys.executable, "-B", *sys.argv]
        command.remove("--guarded")
        try:
            raise SystemExit(supervise(command))
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            parser.error(f"Memory guard stopped synthesis: {error}")
    return args


def memory():
    def field(path, key):
        for line in Path(path).read_text().splitlines():
            if line.startswith(key + " "):
                return int(line.split()[1])
        raise ValueError(f"No {key} in {path}")

    available = field("/proc/meminfo", "MemAvailable:") // 1024
    oom = field("/proc/vmstat", "oom_kill")
    pressure = Path("/proc/pressure/memory").read_text().splitlines()
    if not pressure or not pressure[0].startswith("some avg10="):
        raise ValueError("Missing Linux memory pressure readings")
    return available, oom, float(pressure[0].split()[1].split("=")[1])


def limits():
    # This runs only in the single-threaded launcher's child. The normal
    # safetensors loader uses private file mappings that count as data on Linux.
    import resource
    for kind, cap in ((resource.RLIMIT_AS, 7680 * 1024**2), (resource.RLIMIT_CORE, 0)):
        soft, hard = resource.getrlimit(kind)
        limit = min(value for value in (soft, hard, cap) if value != resource.RLIM_INFINITY)
        resource.setrlimit(kind, (limit, limit))
    Path("/proc/self/oom_score_adj").write_text("1000")
    os.nice(15)


def wait_ready():
    deadline = time.monotonic() + 1800
    available, baseline, _ = memory()
    print(f"Memory guard: {available} MiB available. Waiting up to 30 minutes for "
          "7800 MiB and low pressure.", file=sys.stderr, flush=True)
    ready = 0
    while time.monotonic() < deadline:
        available, oom, pressure = memory()
        if oom != baseline:
            raise RuntimeError("The system OOM counter changed before startup")
        ready = ready + 1 if available >= 7800 and pressure < 1 else 0
        if ready == 10:
            return baseline
        time.sleep(2)
    raise RuntimeError("Insufficient free memory after 30 minutes")


def monitor(child, baseline):
    status = Path(f"/proc/{child.pid}/status")
    while child.poll() is None:
        available, oom, pressure = memory()
        try:
            usage = {line.split(":")[0]: int(line.split()[1]) // 1024
                     for line in status.read_text().splitlines()
                     if line.startswith(("VmRSS:", "RssAnon:"))}
        except (FileNotFoundError, ProcessLookupError):
            if child.poll() is not None:
                break
            raise
        if (available < 4608 or oom != baseline or pressure > 4
                or usage.get("VmRSS", 0) > 6250 or usage.get("RssAnon", 0) > 2450):
            raise RuntimeError(f"Memory pressure or limit reached ({available} MiB available, "
                               f"{pressure}% pressure, OOM count {oom}, child MiB {usage})")
        time.sleep(.1)
    return child.wait()


def supervise(command):
    import fcntl

    def interrupted(signum, frame):
        raise SystemExit(128 + signum)

    # The lock lives on the shared script, so there is no stale lock file.
    with open(__file__, "rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("Another guarded voice job is running") from None
        baseline = wait_ready()
        # The parent can still clean up private reference audio after a hard stop.
        with temporary_directory("voice-guard", private=True) as folder:
            env = dict(os.environ, MALLOC_ARENA_MAX="2", MALLOC_TRIM_THRESHOLD_="131072",
                       OPENBLAS_NUM_THREADS="1", GAMEFACTORY_SCRATCH=folder,
                       TMPDIR=folder, TEMP=folder, TMP=folder)
            previous = signal.signal(signal.SIGTERM, interrupted)
            try:
                child = subprocess.Popen(command, env=env, preexec_fn=limits)
                try:
                    return monitor(child, baseline)
                finally:
                    if child.poll() is None:
                        child.kill()
                    child.wait()
            finally:
                signal.signal(signal.SIGTERM, previous)


def timing(audio, elapsed):
    """Estimate the span between first and last active frames, including pauses."""
    import numpy as np
    with wave.open(io.BytesIO(audio), "rb") as wav:
        rate = wav.getframerate()
        sound = np.frombuffer(wav.readframes(wav.getnframes()), "<i2").astype("float64")
    hop = max(1, round(rate * .01))
    padded = np.pad(sound, 2 * hop)
    frames = np.lib.stride_tricks.sliding_window_view(padded, 4 * hop)[::hop]
    power = np.mean(frames ** 2, axis=1)
    active = np.flatnonzero(power > power.max() * 10 ** (-34 / 10))
    span = 0
    if len(active):
        span = (min(len(sound), (active[-1] + 1) * hop) - active[0] * hop) / rate
    return dict(render_seconds=round(elapsed, 4), audio_seconds=round(len(sound) / rate, 4),
                speech_seconds=round(float(span), 4), speech_rtf=round(float(elapsed / span), 4) if span else None)


def report(start, audio=None):
    elapsed = time.perf_counter() - start
    data = dict(load_seconds=round(elapsed, 4)) if audio is None else timing(audio, elapsed)
    print(json.dumps(data), file=sys.stderr, flush=True)
