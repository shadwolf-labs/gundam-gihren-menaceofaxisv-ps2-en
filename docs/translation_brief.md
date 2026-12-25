# Translation guide (for everyone who translates a batch)
Game: *Mobile Suit Gundam: Gihren's Ambition - The Menace of Axis V* (PS2, 2009), grand strategy from the One Year War to the Neo Zeon wars with many what-if campaigns. The player leads
a faction (Revil, Gihren, Kycilia, Garma, Casval, Delaz, Jamitov, Scirocco, Blex, Quattro, Haman, Glemy ...); officers report to him, ask for decisions (yes / no) and react.
**Input** `script/batches/NAME.tsv`, in game order: neighbouring lines belong together; read ahead and work out who is talking to whom. Fields:
- talkN: key, file, speaker, Japanese, English. If English is already there the line is DONE (context and model for names and tone; do not output it). An empty 5th field = yours. "speaker 397" / "pilot type 213" = not known: work it out from the context.
- articleN: key, file, max letters, context (voice actor / series / side), Japanese. Database entries on people and machines. `|` is only a row break with no meaning.
**Output** `script/en/NAME.tsv`: `key <TAB> English`, one line for every open input line, same order, UTF-8, nothing else. **Write no other project file**; no builds, no emulator, no downloads, no git, no helpers of your own.
Rules
- Translate by hand, every line, honestly and completely: add nothing, leave nothing out, don't soften. Natural spoken English that fits the speaker; reports crisp, the Zabis formal, Haman cold, Scirocco smooth, Judau cheeky, battle shouts short.
  Famous lines: their well-known English form, if it says what THIS Japanese says.
- Dialogue is voiced: about as long as the Japanese takes to say. The window shows 3 lines of about 65 letters and scrolls. No line breaks (the tool wraps); missing punctuation in the Japanese (spaces, run-together sentences) becomes normal English punctuation.
- Articles: 'max letters' is a hard limit (spaces count); one paragraph, encyclopedic; keep every fact, name and number. 【X】 = just X, no brackets.
- Only plain keyboard characters: A-Z a-z 0-9 . , ! ? ' " - : ; ( ) / & % + and `...`. No Japanese, accents, curly quotes, long dashes. Greek: Alpha, Beta, Gamma, Nu, Zeta. Roman numerals II, III. Model numbers with a hyphen: RX-78-2.
- Names: `docs/GLOSSARY.md`, then `script/names_src.txt`, then `..\..\Mobile Suit Z Gundam PSX\docs\GLOSSARY.md`; never another spelling. Not found: the official English Gundam name, else a sensible romanization; list it in your report.
- Forms of address: 閣下 Your Excellency (to his face) / His Excellency; ギレン総帥 Supreme Commander Gihren, 総帥 to his face Supreme Commander; デギン公王 Sovereign Degwin; ガルマ様 Lord Garma; キシリア様 Lady Kycilia; ハマーン様 Lady Haman; ミネバ様 Lady Mineva; 兄上 / 兄貴 Brother; 隊長 Captain or sir; 艦長 Captain.
- Ranks: 大佐 Colonel, 中佐 Lieutenant Colonel, 少佐 Major (but シャア少佐 Lieutenant Commander Char / "Commander", シャア大佐 Captain Char / "Captain"), 中将 (Dozle) Vice Admiral, 少将 Rear Admiral, 准将 Commodore (Blex: Brigadier General), 大尉 / 中尉 Lieutenant, 少尉 Ensign,
  曹長 Sergeant Major, 軍曹 Sergeant, 伍長 Corporal; バスク大佐 Colonel Bask; ジャマイカン少佐 Major Jamaican; クワトロ大尉 Lieutenant Quattro.
- Terms: 強化人間 Cyber Newtype; ニュータイプ / ＮＴ Newtype; ミノフスキー粒子 Minovsky particles; メガ粒子砲 mega particle cannon; 流体パルス fluid pulse; 宇宙世紀 U.C.; 木馬 the Trojan Horse; 赤い彗星 the Red Comet; ソーラ・システム Solar System; ソーラ・レイ Solar Ray; 地球圏 Earth Sphere;
  Ｖ作戦 Operation V; 星一号作戦 Operation Star One; 星の屑作戦 Operation Stardust; ブリティッシュ作戦 Operation British; 統合整備計画 United Maintenance Plan; コロニー落とし colony drop; 制圧 capture; 諜報部 Intelligence; 開発部 Development; 友好度 relations; 休戦 truce; 量産型 mass production type; 専用 custom.
- The same Japanese phrase gets the same English inside a batch.
Finish with a small Python check: every open key once, no extra keys, plain ASCII, no article over its max. Report in under 12 lines: count, names you had to choose (Japanese = English), unsure keys.
