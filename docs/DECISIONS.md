# Decisions

User decisions are in docs/PLAN.md ("Decisions made by the user"). Decisions taken while working
unattended go here, each with how to reverse it.

## 2026-12-25 (Claude Code, unattended)
- **Texts of the PS1 game reused**: where the Japanese is identical to Blood of Zeon (PS1), its finished English is used, so both games read the same. Reverse: change the line in script/en/*.tsv.
- **Lettering**: one condensed font (tools/fonts), dialogue 20 px high, lines as wide as 20 Japanese letters; captions shrink before they are squeezed. Reverse: SIZE/CELLS in tools/dialog.py, build.py.
- **Endings**: English paragraphs stand at the height of the Japanese ones, because the text scrolls with the narrator. Reverse: script/endings.txt.
- **No subtitles for voices or the opening movie**: all voiced lines have on-screen text, and the movie has no speech. Nothing to reverse.
- **Title screen**: (logo art first kept, now English, see below) "Translation by shadwolf-labs" bottom left, level with the copyright line. Reverse: tools/title.py (TEXT, X, Y).
- **Memory-card titles** in English: "Gihren: Axis V" / "01 Federation T012". Reverse: tools/saves.py.
- **Special plans**: the game joins two words, so the order of some was swapped to read as English (Operation V, Operation Odessa, Operation Star One, Operation Stardust). Reverse: plan-word swap in tools/build.py.
- **Lists with little room**: small narrow letters and shortened names (ranks: Lt. Cmdr. etc.; plans such as "Mobile Tank"). Reverse: script/small.txt, small2.txt.
- **Army names** 正統ジオン and 新生ジオン: settled by the user, see below.
- **Names without an official English spelling** (some staff and voice actors, minor pilots) are plain romanizations; among the least certain: Amu Hiramoto, Takanori Arima, Todoroki Denkosekka. Reverse: script/credits.txt, names.txt.
- **"Hathaway's Flash", "Z Plan"/"Project Z", chapter titles** ("Storm over Gryps", "Heir to the Ambition", "Tem Ray Stands on the Moon"): own wording. Reverse: script/titles.txt, chapters.txt.
- **Character plates**: "Cyber NT-002" for 強化人間-002 because the frame is small (the database says Cyber Newtype-002). Reverse: script/plates.txt.
- Phase titles (Strategy / Setup / Attack / Enemy Phase): one English line in the place of the big Japanese one; the game's small English copy under it is blanked, it would say the same twice. Reverse: tools/phase.py.
- "TEMU RAY'S ARMY" in the enemy-turn banner now uses the game's own "TEM RAY'S ARMY" lettering from the map screen, so the name is spelled one way. Reverse: script/ui.txt [26f6] line 959c.
- Glemy's side is "Glemy Forces" everywhere, also in the endings. Reverse: script/endings.txt 294b.3, 294c.0.

## 2026-12-25 (the user's answers)
- **Title logo redrawn in English** (user): MOBILE SUIT GUNDAM / GIHREN'S AMBITION / THE MENACE OF AXIS V in the places and colours of the Japanese; the sky under the old letters is painted in. Reverse: take title.logo out of tools/build.py.
- **正統ジオン = Legitimate Zeon, 新生ジオン = Zeon Reborn** (user), everywhere. The game's own English banners LEGITIMACY ZEON / NEW ZEON (map screen, enemy turn) are changed to match, put together from the game's own letters (Claude's choice). Reverse: banner.apply and banner.elf in tools/build.py. Short forms where there is no room: Legit.Zeon, ZeonReborn (narrow lists, save titles).
- **Kelley Layzner** (user: look it up): the spelling of the official Gundam site, en.gundam-official.com. Reverse: search in script/.
- **Name of the public repo** (user): github.com/shadwolf-labs/gundam-gihren-menaceofaxisv-ps2-en. v1.0 released 2026-12-25 at the user's word.

## 2026-12-29 (the user)
- **Dialogue text slides in smoothly** instead of block by block (user chose this over cutting between letters or letter by letter). Reverse: take wipe.patch out of tools/build.py.

## 2026-12-31 (player's report, passed on by the user)
- **Marigan -> Mulligan, Red Nose -> Akahana**, as in the PS2 sister games. Reverse: names.txt, credits.txt, small.txt, names_src.txt and small.KEPT.
- **La Coque, Antonio Karas, Gene Coliny, Dreyse, Detrow Kossel** (user): the spellings of our other games rather than those of the English dub casts (Callas, Dimitri, Dreiser, Detloff Cossel).
  The user was shown "Dimitry" as the other games' form of Demitry; that was a mistake (Texan Dimitry is someone else), so Demitry was left alone. Reverse: same files plus plates.txt, small2.txt, en/talk6.tsv, en/article1.tsv.
