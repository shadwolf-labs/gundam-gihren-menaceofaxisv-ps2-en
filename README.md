# Mobile Suit Gundam: Gihren's Ambition – The Menace of Axis V (PlayStation 2): English Translation

This is an English fan translation of *Kidou Senshi Gundam: Gihren no Yabou – Axis no Kyoui V* (機動戦士ガンダム ギレンの野望
アクシズの脅威V, Bandai Namco Games 2008, SLPS-25914) for the Sony PlayStation 2, by **shadwolf-labs**. The game is a
turn-based strategy game: you lead the Earth Federation, the Principality of Zeon, the Titans, the A.E.U.G., Axis and
other armies through the wars of the Universal Century, develop mobile suits, and decide how history goes.

Also known as: *Gihren's Greed: The Menace of Axis V*, *Giren no Yabou: Axis no Kyoui V*.

**Current version: 1.3** (31 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![World map](screenshots/world_map.png)
![Army information](screenshots/army_info.png)
![Dialogue](screenshots/dialogue.png)
![Unit orders](screenshots/orders.png)
![Battle](screenshots/battle.png)
![Help](screenshots/help.png)

## Translated

- All dialogue and character events. The voices stay Japanese; their lines are on screen in English.
- The database: characters, machines, areas and their descriptions.
- Menus, lists, proposals, plans, messages, help pages, and the save and memory card screens.
- Campaign and chapter cards, all 43 endings and the staff roll.
- The title logo, redrawn in English in the style of the original.
- The titles of the saves on the memory card.
- "Translation by shadwolf-labs" on the title screen.

Names follow the official English names of the Gundam series. The full list is in
[`docs/GLOSSARY.md`](docs/GLOSSARY.md).

## Patching

The patch applies to the Redump image of the game.

| Your copy (Redump) | Patch |
|---|---|
| `Kidou Senshi Gundam - Gihren no Yabou - Axis no Kyoui V (Japan).iso` | `Gihrens.Ambition.Menace.of.Axis.V.PS2.English.v1.3.xdelta` |

Apply it to the `.iso` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher.
Check your image first:

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 1,843,331,072 | E5CA9E1C | cdff4537b7245bfa42b0bb77896539cf | a858e9553869e73816e86b283ac4134421e1cfb7 |

The patched image has the same size. Its checksums are in the release's `README.txt`.

If you use an emulator, start the patched game normally. An old save state brings the Japanese program back.

As in the Japanese original, Circle confirms and Cross cancels.

## Known limitations

- Some names in narrow lists are shortened.
- Names without an official English spelling (some staff, voice actors and minor pilots) are plain romanizations.

Reports are welcome in [Issues](../../issues).

## Source

[`tools/`](tools/) holds the tools (Python 3 with Pillow and numpy, on Windows) and [`script/`](script/) the English
texts. This repository contains no game data: files that hold the game's own Japanese text or letter pictures are left
out, so the tools need those made from your own copy first. [`NOTES.md`](NOTES.md) lists the game's formats and addresses.

## Credits

- Translation and hacking: shadwolf-labs.
- Fonts: Cabin Condensed and DejaVu (licences in `tools/fonts`).
- *Mobile Suit Gundam* © Sotsu, Sunrise; game © 2008 Bandai Namco Games.

This is an unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **1.3** (2026-12-31): seven character names corrected: Mulligan (was Marigan), Akahana (was Red Nose), La Coque (was Racock),
  Antonio Karas (was Antonio Karras), Gene Coliny (was Jean Colliny), Dreyse (was Dreize), Detrow Kossel (was Detrof Cossel).
- **1.2** (2026-12-31): the Promotions window shows the characters' names instead of garbled text; unit names show their
  marks (-F, +F, +) again; one misspelled name corrected (Gady Kinzey).
- **1.1** (2026-12-29): dialogue text now slides in smoothly instead of appearing in jerky steps with cut-off letters.
- **1.0** (2026-12-25): first release.
