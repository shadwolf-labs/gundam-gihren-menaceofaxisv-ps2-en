# Technical notes - Gihren no Yabou: Axis no Kyoui V (PS2, SLPS-25914)

First survey 2026-12-25 (from the Claude app, scripts in tools/survey/).

## Disc
- DVD, 900,064 sectors (1,843,331,072 bytes). SYSTEM.CNF: BOOT2 = cdrom0:\SLPS_259.14;1, VER 1.02, NTSC.
  Redump NOT checked yet (http://redump.org only).
- Files: SLPS_259.14 (1,982,412), IOP\ (22 modules incl. STRADPCM.IRX - streamed ADPCM voice/music),
  **ZZZPS2.MIF (43,432 bytes at LBA 1284 = the index of the MKD files)**, **ZZZPS20.MKD ... ZZZPS212.MKD (13 files of
  ~133 MB, ZZZPS212 40 MB) + ZZZPS213-215.MKD (10,000,000 bytes each - placeholders?)** = all game data (~1.7 GB),
  MOVIE\MOVIE00.PSS (40.5 MB, the only movie - opening), DUMMY.BIN (100,000,000 bytes padding near the end).

## MKD / MIF
- ZZZPS2.MIF starts `00 00 cf 00 00 00 00 00 a8 00 00 00 d0 00 e6 00 d0 fe 00 00 ec 03 00 00 ...`: records of u16
  ranges + u32 offsets - the same shape as the head of the PS1 Gihren game's ZZZZZZZ0.MKD (`00 00 fe 0b 17 00 ...`)
  and the PS2 Zeon Dokuritsu Sensouki's ZZZZZZZ0.MKD (`00 00 a2 07 e8 03 ...`).
- ZZZPS20.MKD starts "SD0\0" + u32 0xFB6C + u32 0x219C9 ..., followed by MIPS code (27bdffxx...): an "SD0"-compressed
  block (here the program overlays) - the PS1 game's ZZZZZZZ1.MKD starts with the same "SD0" tag. **One container
  + compression family across all three Gihren's Ambition games.**

## Text
- Program: only 14 Japanese strings (faction names: ジオン公国軍, ティターンズ１, 正統ジオン軍 ...). Everything else is in the
  compressed MKD data. A very large strategy-game script (units, characters, events, campaigns, encyclopedia) -
  expect **well over 100,000 characters**.
- Movies: only one (opening). Voice: event voice probably streamed (STRADPCM) - check for speech without text.

## Related English work (reference only, never copy without permission)
- The PSP version *Gihren's Greed: Menace of Axis V* (ULJS-00178) has a partial fan translation by "Gihrens
  Translator" (v8.0, 2022: menus, unit/weapon names, campaign intros, some campaign dialogue; PPSSPP only).
  Different platform and files; useful only to compare term choices.

# Findings 2026-12-25 (Claude Code) - these replace the guesses above

## Disc and containers
- Exact Redump match (libretro's copy): 1,843,331,072 bytes, CRC32 E5CA9E1C, MD5 cdff4537b7245bfa42b0bb77896539cf, SHA-1 a858e9553869e73816e86b283ac4134421e1cfb7.
- ZZZPS2.MIF: records {u16 first, u16 last, u32 start, u32 table}, end 0xFFFF; table = {u16 sector, u16 bytes in the last sector}, closed by {total, 0}. "start" counts every
  container rounded up to 16 sectors, so it is NOT the disc position (the program opens "ZZZPS2%d.MKD" by name). 10,803 files in containers 0-12; tools/mkd.py.
- 10,732 are SD0-packed (as in both sister games), 71 plain "BSS" streams. 2.15 GB unpacked. tools/unpack_all.py (C, 1 minute). tools/disc.py writes changed files back in place.

## The data is the PS1 game's design
- MRG bundles, TX pictures {u32 size, u16 w, u16 h}, PL palettes, CMP0: as in Blood of Zeon (PS1). Files 0000-000A are even left-over PS1 program parts.
- PSET = PS1 "PTN SET" with 16-bit w, h, u, v (tools/pset.py; all 2,665 sets decode).
- Pictures here: pixel 0 = empty, 15 = full ink (the PS1 game is the other way round).

## Text = pictures of 22x22 letters
- Same typeface, pixel for pixel, as the coded font in the PS2 sister game's file 0002: 1,705 of 1,942 shapes have a code there, 237 read by eye (tools/glyphtable.py -> script/glyphs.pkl).
- Files 09ED-0D4A database (name 511x44 drawn, voice actor, series, article 220 wide, side, model number); 0D4C-0DAA area names; 0DAC-2357 dialogue; 24FA-2630 pictures; 26F7-27FF MESSAGE boxes
  (469 wide), 2800-280A small ones; 2943-294D endings (lines cut up and overlapping in one picture); 0025/0026 PS1 menu sets.
- Dialogue (tools/dialog.py): MRG of 6 {id: u16 speaker, TX strip 330 wide in reading order, palette, line list {lines, cells per line}, lip-sync, VAG voice}. Mostly 20 cells a line, up to 26.
- Dialogue reveal: 0x18A7C8 counts, 0x18AB20 draws the blocks shown so far (ours: tools/wipe.py, also the next block, partly). Variables from 0x13AECB0: +4 frames per block, +6 blocks, +30 time, +36 shown, +3A state
  (1 running, 2 waits for the button, 3 done), +48 window kind (3 = event scenes, all at once). Frames per block = 2 x lip-sync length // blocks with voice; by text speed 0 / 5 / 10 without (0x14040FA voice, 0x14040FD speed). At most 226 blocks a message.
  Recording tools: work/wipefind.py, wiperec.py, wipemodes.py, wipecold.py; work/speed.py compares the timing of all dialogues with the original.

## Test recipe
- captures/pcsx2/cards_keep = card with system data. tools/run.py, PINE 28152, desktop gihren_axis_capture. State 1 = opening movie, state 2 = prologue (Revil, Normal).

## Tile maps: endings, staff roll, chapter cards (tools/maps.py reads and writes, tools/pages.py draws)
- `MP20`: u32 size, u16 map w, h (tiles), u16 sheet w, h (tiles), u16 tile w, h (px), then u16 map. `MP16`: u32 size, u16 w, h, 16x16 tiles, sheet 512 wide. Each map is followed by its TX; one PL per bundle. Reading and writing back gives the same pictures (all 40 files).
- Endings 2943-294d: bundle = 1 ending = 3 pages. Program tables: 0x27A7A8 (43 x u16 file, u16 bundle), 0x27ABB8 (43 x 3 u16 top of each page), 0x2DE5F0 (u16 left edge), 0x27A858 (scroll time x 2). The scroll follows the narrator, so English paragraphs sit at the Japanese heights (script/endings.txt, one per Japanese paragraph). In the original neighbouring pages repeat some rows; ours draws them once.
- Staff roll 2a16-2a20: 44 pages of 384 rows, no gaps; list at 0x27ADA0. 2a1d had only 8 tiles a page: it now has the shape of 2a16.
- Chapter cards 2a21-2a32: one 640x448 MP16 picture.
- Test jump (emulator only): from the title menu (state 6) poke 140422c = ending number (0-42), 27adcc = 0, 2e2898 = 206ec8 -> plays that ending; then poke 13bdf9c = 1 ends it; a victory (e.g. 1) goes on to the staff roll. 0x245C80 = table of the program's screens, 0x2E2898 = the running one.

## Sound
- MOVIE00.PSS: private stream type 16 = SPU ADPCM (not PCM), 48 kHz stereo, interleave 16 -> 107.0 s = 3,207 frames at 29.97. Two Whisper models hear only music in it: no speech, no text in the picture.
- 71 plain "BSS" streams (files 00BC-0102; 32-byte head {'BSS\0', 0, size, rate, ..., interleave 0x10}, then ADPCM): 00BC-00D7 music, 00D8-0102 the narration of the 43 endings (list at 0x27ACF0).
  work/snd.py + work/adpcm.c decode them. All other voices are VAG clips inside the dialogue files; every one of the 6,246 dialogues has both voice and text.

## Program texts and tables (address = file offset + 0xFF000)
- Development-plan names: file offset 0x1C03E0, records of 52 bytes, 22 letters, "name/kind". Special plans: 0x25AAD0, 181 x 12 bytes {u16 picture, u16 cost, u8 word1, ?, ?, u8 word2 (255 = none)};
  the word numbers point into the pictures of file 0DAA.
- Titles in the PS2's memory-card browser: built at 0x191C88 from full-width letters at 0x2B3EB0 (game), 0x2B3AE8 (army, step 0x42), 0x2B3AD6, 0x2B3AE0; 32 letters at most. tools/saves.py.
- Small font for lists = picture 044d; tools/small.py redraws the kana places as narrow English letters.

## Pictures with words that are not in the obvious places
- 0082 save cards (Difficulty / Turn / Play Time under the emblem), 09ea title picture (tile map, 8 bit), 26e6-26f5 help pages, 0d9b-0da9 campaign cards, 27e1 small MESSAGE box.
- 265c-26e4 = 137 character plates (450x249) with the name under each portrait: script/plates.txt, tools/plates.py. The palette ("PL") stands behind the picture inside the PSET.
- Full sweep (work/sweep.py): lists every picture the build leaves untouched (36,466). All 16-colour ones and all large full-colour ones outside the battle graphics were looked at, of the small full-colour ones one per shape and file group (portraits, machines, effects): nothing Japanese left. The battle graphics 0104-0436 were looked at on 2026-12-30: nothing Japanese.

- Pictures inside the program: SD0 block at 0x245F90 (file offset 0x146F90, 0x661C packed, 0xD080 unpacked, loaded to 0x13CC300) = the four phase titles, small English copies, 7 emblems
  (tools/phase.py). The PTN SETs at 0x264990, 0x268F20, 0x26D3C8 are effects without words.
- English title logo: tools/logo.py (paints the sky over the Japanese letters, draws ours), put into 09ea page 3 by tools/title.py in the picture's own 256 colours.
- Faction banners in English art: 044c (map screen, 14 of them) and 26f6 (enemy turn). tools/banner.py builds LEGITIMATE ZEON and ZEON REBORN from the game's letters. Their places:
  0x25A040 = 14 records of 12 bytes {u16 set, x, y, u16 emblem set, x, y} for the map screen, right edge at 580 (code 0x1528D8); 0x2D8140 = 14 records of 16 bytes {x, y, emblem x, y} for the enemy turn, centred on 320.
- 2905 = the battle scene's shared pictures; it holds the 11 army names shown beside the damage bars, stored as 256-colour pictures that use 16 shades (script/ui.txt [2905]).
- How to find a word that is still Japanese on screen: save a state, take eeMemory.bin out of the .p2s, draw all TX/CMP0 pictures in it, look the picture's bytes up in work/raw.
- 000B, 0025-0027 are menus left over from the PS1 game: Japanese, never loaded.
- Terrain words of the battle map: pointer table at 0x276F80 (script/small.txt); the pools have about 450 bytes to spare.

## Emulator
- States are named after the program's checksum: after a change of the program copy them (work/states.py). A state keeps the OLD program and the files already loaded; program texts only show after a cold boot (work/boot.sh).
- Loading a state sometimes fails in the emulator ("TLB Miss" in captures/pcsx2/logs/emulog.txt, black screen); the same steps work on the next try. work/tour.sh repeats by itself.
- tools/build.py keeps finished drawings in work/kept_*.pkl (key = hash of the tools and texts): 20 s if nothing changed.
- Database screens: what is unlocked = one byte each, machines 0x14045B0 + number (579), people 0x14047F3 + number (276); 1 = shown. Poke after entering the screen (work/dbpoke.txt), emulator test only.
- Battle: from the world map "Military > Move" into an enemy area, "End"; then Circle = fight by hand, Triangle = automatic. States by program checksum: work/states.py.
- SD0 packing for the disc: sd0.keep (sd0keep.c) = original codes repeated where the content is unchanged, our own codes only for the changed parts, fallen back into step with the original groups of 8.
  Patch 508 MB -> 25 MB. After every build: tools/checkdisc.py.

## Name references (tools/small.py)
- A stored name of a person (record 0x13F39DE + 64 x number, +2) or machine (0x24CF70 + 80 x number, +0x34) is {1D, 8x, xx} = place in the name pool. Only the drawing routine 0x11B198 understands it, and only at the start of a text.
  Code that joins a name with other text must get the name itself: HELP (0x114288, instead of 0x11B8B0) or COPY (behind STUB, instead of strcpy 0x230A5C).
- The references are also written into saves: pool places must not move, or old saves show wrong names. So a full name must not change its length or alphabetical place without a look at this.
- Renaming a person after v1.0: small.KEPT keeps the new name at the old name's place (it may not be longer; codes 0x9A-0x9C = "ll", "La", "qu" as one letter save a byte each, small.JOIN). Lists sorted by name go by that place, so Akahana and La Coque stand among the R's, Gene Coliny among the J's.
- Promotions: at the start of a turn, person record +0x14 (merit) >= 100, +0x13 = rank; list of the promoted at 0x1404E08. Units: 0x13EB22C + 0x2AF8 x side + 0x2C x number, +2 machine, +0x1E marks (bit 0 -F/+F, bit 1 +).
- work/promo.py, marks.py, cold.py: the tests. State 5 = title, 4 = world map (program of 2026-12-30).
