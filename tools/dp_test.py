"""Apply a release patch with the real Delta Patcher program to a temporary copy of the original image and compare with test_j.iso (after Gatchaman PS2's deltapatcher_test.ps1).   dp_test.py v1.1"""
import ctypes, glob, hashlib, os, shutil, subprocess, sys, time
from ctypes import wintypes as W
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game as paths
u = ctypes.windll.user32; CB = ctypes.WINFUNCTYPE(ctypes.c_bool, W.HWND, W.LPARAM)
u.SendMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, ctypes.c_wchar_p]; u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
def text(h, cls=False):
    b = ctypes.create_unicode_buffer(300); (u.GetClassNameW if cls else u.GetWindowTextW)(h, b, 300); return b.value
def tops(pid):
    o = []
    def f(h, l):
        p = W.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u.IsWindowVisible(h): o.append(h)
        return True
    u.EnumWindows(CB(f), 0); return o
def kids(h):
    o = []; u.EnumChildWindows(h, CB(lambda c, l: (o.append(c), True)[1]), 0); return o
work = os.path.join(paths.ROOT, "work", "dp"); os.makedirs(work, exist_ok=True)
copy = os.path.join(work, "copy.iso"); shutil.copyfile(paths.ORIGINAL, copy); patch = glob.glob(glob.escape(os.path.join(paths.ROOT, "release")) + "/*.%s.xdelta" % sys.argv[1])[0]
p = subprocess.Popen([r"D:\Claude\Delta Patcher\DeltaPatcher.exe"], cwd=work)
try:
    for _ in range(40):
        time.sleep(0.5); k = [c for t in tops(p.pid) for c in kids(t)]
        ed = [c for c in k if text(c, True) == "Edit"]; ap = [c for c in k if text(c).replace("&", "") == "Apply patch"]
        vis = [c for c in ed if u.IsWindowVisible(c)]
        if len(vis) >= 2 and ap: break
    else: sys.exit("window not found: " + str([(text(c, True), text(c)) for c in k]))
    def rect(c): r = W.RECT(); u.GetWindowRect(c, ctypes.byref(r)); return r.top, r.left
    ed = sorted(vis, key=rect)      # upper box = original, lower = patch
    main = tops(p.pid); u.SendMessageW(ed[0], 0xC, 0, copy); u.SendMessageW(ed[1], 0xC, 0, patch); time.sleep(1)
    u.PostMessageW(ap[0], 0xF5, 0, 0)
    for _ in range(400):
        time.sleep(0.5); d = [t for t in tops(p.pid) if t not in main]; s = [text(c) for t in d for c in kids(t) if text(c, True) == "Static" and text(c)]
        if s: print("Delta Patcher says:", s); break
finally: p.kill(); p.wait()
sha = lambda f: hashlib.file_digest(open(f, "rb"), "sha1").hexdigest()
got, want = sha(copy), sha(paths.TEST); print("IDENTICAL" if got == want else "DIFFERENT", got, os.listdir(work)); shutil.rmtree(work)
