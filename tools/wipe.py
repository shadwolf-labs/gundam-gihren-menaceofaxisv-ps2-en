"""Dialogue text slides in smoothly instead of in steps of one 22-pixel block (a block holds about three narrow English letters, often a cut one).
The game's own routine that draws the shown blocks (0x18AB20, 280 bytes) is written anew in its own place: the same work, and then also the NEXT block, as wide as the
share of its waiting time that is over. Timing, voices, button and files stay as they are.   patch(program) -> [(address, bytes)];   wipe.py = put it into test_j.iso (program only)"""
import hashlib, os, struct, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'ps2')]
from mipsasm import assemble
AT, ROOM, OLD = 0x18AB20, 280, '77b3c26522ab5dd9aac3367f660a58cb5b36491f'
# s2 = 0x13AECB0: +6 blocks in all, +30 time since the last block, +34 first block still on screen, +36 blocks shown, +3A state (1 = running), +48 window kind (3 = all at once), +70 the blocks
SRC = """
    addiu sp, sp, -0x40
    sq s0, 0x30(sp)
    sq s2, 0x10(sp)
    sd ra, 0(sp)
    lui s2, 0x13b
    addiu s2, s2, -0x1350
    lhu v1, 0x48(s2)
    addiu v0, zero, 3
    beq v1, v0, loop
    move s0, zero
    lhu s0, 0x34(s2)
loop:
    lhu v1, 0x48(s2)
    addiu v0, zero, 3
    beq v1, v0, limit
    lhu v0, 6(s2)
    lhu v0, 0x36(s2)
limit:
    sltu v0, s0, v0
    beq v0, zero, wipe
    sll v0, s0, 2
    addu v0, v0, s2
    lw a0, 0x70(v0)
    lh v0, 0x12(a0)
    slti v0, v0, 0x158
    beq v0, zero, show
    addiu a1, zero, 0x6a
    b next
    sh s0, 0x34(s2)
show:
    jal 0x10c2c0
    nop
next:
    b loop
    addiu s0, s0, 1
wipe:
    lhu v0, 0x3a(s2)
    addiu v1, zero, 1
    bne v0, v1, end
    lhu v0, 6(s2)
    sltu v0, s0, v0
    beq v0, zero, end
    lui v1, 0x26
    lw v1, 0x23c4(v1)
    lw v0, 0x30(s2)
    sltu a0, v0, v1
    beq a0, zero, end
    addiu a0, zero, 22
    mult v0, a0
    mflo v0
    divu v0, v1
    mflo v0
    beq v0, zero, end
    sll a0, s0, 2
    addu a0, a0, s2
    lw a0, 0x70(a0)
    addiu a1, zero, 0x6a
    jal 0x10c2c0
    sh v0, 0x18(a0)
end:
    jal 0x10c248
    addiu a0, zero, 0x14
    addiu v1, zero, 0x26
    sw v1, 8(v0)
    move a0, v0
    jal 0x10c2c0
    addiu a1, zero, 0x6a
    lq s0, 0x30(sp)
    lq s2, 0x10(sp)
    ld ra, 0(sp)
    jr ra
    addiu sp, sp, 0x40
"""
def patch(d):
    o = AT - 0xFF000; assert hashlib.sha1(d[o:o + ROOM]).hexdigest().startswith(OLD), 'not the original routine'
    b = assemble(SRC, origin=AT, ee=True)[0]; assert len(b) <= ROOM, len(b); return [(AT, b + bytes(ROOM - len(b)))]
if __name__ == '__main__':
    import disc; from game import ORIGINAL, TEST, BOOT
    l, n = disc.places(ORIGINAL)[BOOT]
    with open(ORIGINAL, 'rb') as f: f.seek(l * 2048); d = f.read(n)
    with open(TEST, 'r+b') as f:
        for a, b in patch(d): f.seek(l * 2048 + a - 0xFF000); f.write(b); print(hex(a), len(b), 'bytes')
