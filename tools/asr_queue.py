"""Run Whisper models one after another for this project, waiting for a free slot on the PC first.
CLAUDE.md limit: one model at a time here, never more than 2 Whisper jobs on the PC.
  python -X utf8 tools/asr_queue.py MODEL [MODEL ...]      writes work/asr/<model>/*.srt for work/audio/wav/*.wav
"""
import glob, os, random, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = r"D:\Claude\SubtitleEdit-Windows-x64\SpeechToText\Purfview-Faster-Whisper-XXL\faster-whisper-xxl.exe"

PS = r"""@(Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'faster-whisper-xxl.exe' -or
 ($_.Name -match '^python' -and $_.CommandLine -match 'whisper|asr_hf' -and $_.CommandLine -notmatch 'asr_queue') }).Count"""

def running():
    r = subprocess.run(["powershell", "-NoProfile", "-Command", PS], capture_output=True, text=True)
    return int(r.stdout.strip() or 99)          # unknown = treat as busy

def wait_slot():
    while running() >= 2: time.sleep(3)         # one() looks again after starting and gives way if it is the third

NEWEST = r"""$j=@(Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'faster-whisper-xxl.exe' -or
 ($_.Name -match '^python' -and $_.CommandLine -match 'whisper|asr_hf' -and $_.CommandLine -notmatch 'asr_queue') } | Sort-Object CreationDate);
 "$($j.Count) $($j[2].ProcessId) $($j[3].ProcessId)" """

def one(model, out, wav):
    """One movie; gives way (False) if this job turns out to be the third on the PC."""
    cmd = [EXE, wav, "--model", model, "--language", "Japanese", "--vad_filter", "False", "--output_format", "srt",
           "--output_dir", out, "--beep_off", "--compute_type", "float16"]
    if model == "anime": cmd += ["--model_dir", MODELS]
    log = open(os.path.join(out, "log.txt"), "a", encoding="utf8")
    p = subprocess.Popen(cmd, stdout=log, stderr=log)
    for _ in range(3):                          # two projects can see the same free slot: look again after starting
        time.sleep(4)
        r = subprocess.run(["powershell", "-NoProfile", "-Command", NEWEST], capture_output=True, text=True).stdout.split()
        if str(p.pid) in r[1:] and p.poll() is None:
            p.kill(); p.wait(); return False
    return p.wait() == 0

MODELS = r"D:\Claude\Patlabor PSX\work\asr\models"      # anime: read only
if __name__ == "__main__":
    A = lambda n: os.path.join(ROOT, "work", "audio", n + ".wav"); E = [A("%04x" % n) for n in range(0xd8, 0x103)]
    for m, w in [("large-v3", A("opening")), ("anime", A("opening"))] + [("large-v3", e) for e in E] + [("large-v3", A("%04x" % n)) for n in range(0xbc, 0xd8)]:
        out = os.path.join(ROOT, "work", "asr", m); os.makedirs(out, exist_ok=True); n = os.path.basename(w)[:-4]
        for _ in range(200):
            if os.path.exists(os.path.join(out, n + ".srt")): break
            wait_slot(); ok = one(m, out, w); print(time.strftime("%H:%M:%S"), m, n, "ok" if ok else "stopped", flush=True)
            if not ok: time.sleep(random.uniform(5, 25))
