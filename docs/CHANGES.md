# What the patch fixes

This is the player readme that ships with the release.

```text
Shiren the Wanderer 3 Portable (ULJS00239) - English Addendum
=============================================================
Bug fixes and polish on top of the existing English patch.

Apply Shiren3_EN_Addendum.xdelta to the existing English-patched ISO
("Mystery Dungeon Shiren The Wanderer 3 (English Patched).iso",
MD5 1c1c3e390d3c9f67223eaee7ec12b0f4) with xdelta3, xdelta UI or Delta Patcher.
Result: MD5 d22dfb39d1a2de5a0b00db8b8b7a69fd (975,636,480 bytes).

  xdelta3 -d -s "Mystery Dungeon Shiren The Wanderer 3 (English Patched).iso" Shiren3_EN_Addendum.xdelta "Shiren 3 Portable (English Addendum).iso"

New in this version (2026-12-19)
-------------------------------
* Fast Mode: Options > Settings > Dungeons, the "Pick-up Animation" row is
  now "Fast Mode". With Fast Mode On: the message log scrolls on twice as
  fast, defeated monsters fade out twice as fast, you can end the level-up
  pose by holding any direction, and the pick-up animation is off (it is
  the same saved setting). Fast Mode Off (the default) is the game as before.
  A save that already had the pick-up animation off will show Fast Mode On.
* Data Install bug fixed: if the in-game Data Install had been used, the
  game loaded some files from that copy, which was never translated. HUD
  labels (EXP, gold), ally lines and the cutscene font came out in Japanese
  or broken (apostrophes showed as "L", "!" as "<"). The game now always
  reads the English data from the disc. Players who already installed are
  fixed too; the ULJS00239DATAINSTALL folder (about 200 MB) is no longer
  used and can be deleted. The Data Install screens now say installing is
  not needed, and 14 other Japanese system messages (Memory Stick, sleep
  mode, save errors) are translated.
* Stacked Spells show the count in front of the name, like the US Wii
  version: "1 Whiff Spell", "3 Whiff Spell", "12 Whiff Spell".
* Boss roar title flash fixed in PPSSPP (see below). Tested on a real PSP:
  the roar looks the same as before there.

What is fixed
-------------
* Final Battle works. The English patch had swapped in the Wii scripts,
  which call things the PSP game does not have. The English text is now
  merged into the PSP's own scripts, so every scene runs the PSP code.
* Sensei's head in the bar scene: same cause (the Wii script skipped
  Sensei's motion load there); the PSP scene code is used now.
* Unreadable lines (the sick Blacksmith's "*Hack!* *wheeze!*", the Elder in
  Chapter 7 and others): PSP boxes hold 2 lines, the Wii's hold more; page
  breaks are added so no line is lost. About 2,300 lines that began a new
  page with an extra line break (which pushed the last line out of the box)
  are fixed too.
* Text running past the box: about 650 pages are re-wrapped to the PSP box
  width (measured in game), also keeping text clear of the arrow.
* On the Memory Stick warning at boot, the text next to the ◯ button is
  yellow. That's how to tell at a glance that this fix is applied.
* Dialogue line wrapping uses letter widths measured in game (the earlier
  estimate was too narrow for punctuation and quotes). About 3,300 messages
  that ran past the box edge or under the page arrow are re-wrapped; where
  a message needs an extra page, the new page starts at the end of a
  sentence where possible. For example "Sensei: A princess of the
  mountains... Must" after the first boss is now complete.
* Special text windows sized to their text: the "Did they call him
  Shiren!?" voice after the first boss (its second line was cut off),
  Kaguya's songs in the Karakuri Mansion, Koppa's newspaper story and the
  "obtained the Miracle Remedy and Book of Secrets" box.
* A few battle and hint messages that ran past the message box are
  shortened (a moon pun, the rescue request message, item hints).
* The village girls' handball rhyme now fits on screen (it was cut off
  after the fourth verse).
* Stacked Spells show their count ("3 Whiff Spell") instead of the kanji
  counter (枚).
* Floor banners (the dungeon name shown when you reach a new floor) are in
  English, taken from the US Wii version, plus English banners for the six
  PSP-only dungeons (Kokoha Shiren and the rest). The floor counter shows
  "F" instead of 階. The digits are the game's own, untouched.
* Blank Scrolls accept English. The name box holds 6 letters, so type the
  first 6 letters of the scroll's Wii name, leaving out "Scroll" and any
  spaces: LIGHT, HASTE, SLEEP, ESCAPE, SANCTU (Sanctuary), MONSTE (Monster),
  RICEBA (Riceball), JARGRO (Jar Growth), TRAPKI (Trap Killer),
  DRAGON (Dragon Orb). Case does not matter.
  As in the original game, the scroll type must already be identified.
  Written scrolls show "Blank:" instead of 白紙.
* Rescue / online text retranslated (menus, messages, rank titles, the
  1,000 set phrases for rescue messages, help page titles), with labels
  kept short enough for the PSP menus.
* The 10 Wanderer Rescue help pages (Wanderer Rescue > Help) are now in
  English. The original patch left their text in Japanese.
* The Asuka spin-off title card shown in Otsutsuki Village (after Koppa's
  "We arrived once again" line) now has the US Wii version's English
  subtitle: "Shiren the Wanderer Gaiden 2: The Return of the Flying Female
  Wanderer". The Japanese artwork itself is unchanged.
* Settings > Window: the second window style was labelled "Type 3";
  it now reads "Type 2".
* Typos fixed (availible, occured, Millenium, cant') and leftover Japanese
  UI strings translated.

Not changed
-----------
* Seal (印) markers on weapons and shields stay as single kanji, as in the
  original English patch.
* The staff credits stay in Japanese.

Boss roar flash (PPSSPP), fixed
-------------------------------
* Earlier versions (and the original English patch) briefly flashed the
  title screen logo in PPSSPP when a boss roared (for example the Sword
  Tiger, the first boss). The roar's blur effect copied more rows than the
  screen has, and PPSSPP filled the extra rows from stale video memory. The
  copy is now limited to the screen's 272 rows, which is all the effect
  ever shows, so a real PSP looks exactly the same and PPSSPP no longer
  flashes.
```
