"""release/README.txt with the checksums.  First: smallpatch.py make ORIGINAL test_j.iso release/<PATCH>; afterwards dp_test.py.   release.py v1.0"""
import hashlib, os, sys, zlib
from concurrent.futures import ThreadPoolExecutor
import game
NAME = "Gihrens.Ambition.Menace.of.Axis.V.PS2.English.%s.xdelta"
def sums(p):
    h = [hashlib.md5(), hashlib.sha1()]; c = n = 0
    with open(p, "rb") as f, ThreadPoolExecutor(3) as ex:
        while b := f.read(1 << 24): r = ex.submit(zlib.crc32, b, c); list(ex.map(lambda x: x.update(b), h)); c = r.result(); n += len(b)
    return "%d bytes, CRC32 %08X, MD5 %s, SHA-1 %s" % (n, c, h[0].hexdigest(), h[1].hexdigest())
if __name__ == "__main__":
    v = sys.argv[1]; a, b = sums(game.ORIGINAL), sums(game.TEST); t = f"""Mobile Suit Gundam: Gihren's Ambition - The Menace of Axis V (PS2) - English translation {v} by shadwolf-labs
(original title: Kidou Senshi Gundam: Gihren no Yabou - Axis no Kyoui V, Bandai Namco Games 2008, SLPS-25914)

Apply "{NAME % v}" with Delta Patcher or another xdelta patcher to the Redump image:
  {game.ISO_NAME}
  {a}

Patched image (same size as the original):
  {b}
"""
    open(os.path.join(game.ROOT, "release", "README.txt"), "w", encoding="utf-8", newline="\r\n").write(t); print(t)
