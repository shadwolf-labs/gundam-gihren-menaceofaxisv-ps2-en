"""Which game this project is (Gihren no Yabou: Axis no Kyoui V, Bandai Namco, SLPS-25914): the one place that names the original disc."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISO_NAME = "Kidou Senshi Gundam - Gihren no Yabou - Axis no Kyoui V (Japan).iso"   # CRC32 E5CA9E1C, 2048-byte sectors
ORIGINAL = os.path.join(ROOT, ISO_NAME)
TEST = os.path.join(ROOT, "test_j.iso")    # the one test disc, rebuilt in place
BOOT = "SLPS_259.14"


def local_path(name, root=ROOT):
    return os.path.join(root, "work", "disc", *name.split("/"))
