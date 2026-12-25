"""Titles of the save files as the PS2's own memory card browser shows them (Shift-JIS, full-width letters). At most 32 letters, like the longest Japanese one.
Built by 0x191C88: game name (14 letters = line 1), slot (2), army, mark, turn (3), "turn". English: "Gihren: Axis V" / "01 Federation T012".  elf(d) -> [(address, bytes)]"""
B = 0xFF000; ARMY, STEP = 0x2B3AE8, 0x42
ARMIES = ['Federation', 'Zeon', 'Titans 1', 'Titans 2', 'Legit.Zeon', 'ZeonReborn', 'Neo Zeon 1', 'A.E.U.G. 1', 'Axis 1', 'Delaz', 'A.E.U.G. 2', 'Axis 2', 'Neo Zeon 2', 'Tem Ray']
def wide(t): return ''.join('\u3000' if c == ' ' else chr(ord(c) + 0xFEE0) for c in t).encode('cp932') + b'\0'
def elf(d):
    out = []
    def put(a, room, old, new):
        assert d[a - B:a - B + room].rstrip(b'\0') == old.encode('cp932'), hex(a); n = wide(new); assert len(n) <= room, new; out.append((a, n.ljust(room, b'\0')))
    J = ['地球連邦軍', 'ジオン公国軍', 'ティターンズ１', 'ティターンズ２', '正統ジオン軍', '新生ジオン軍', 'ネオ・ジオン１', 'エゥーゴ１', 'アクシズ１', 'デラーズ・フリート', 'エゥーゴ２', 'アクシズ２', 'ネオ・ジオン２', 'テム・レイ軍']
    for k, (j, e) in enumerate(zip(J, ARMIES)): assert len(e) <= 10; put(ARMY + STEP * k, 0x40, j, ' ' + e)
    put(0x2B3AD6, 10, '＿', ' T'); put(0x2B3AE0, 8, 'ターン', '')
    put(0x2B3E88, 24, 'コンティニューデータ', ' Continue'); put(0x2B3EA0, 16, 'システムデータ', ' System'); put(0x2B3EB0, 32, 'ギレンの野望アクシズの脅威Ｖ', 'Gihren: Axis V'); return out
if __name__ == '__main__':
    import os
    for a, b in elf(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work/disc/SLPS_259.14'), 'rb').read()): print('%x' % a, b.rstrip(b'\0').decode('cp932'))
