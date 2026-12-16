# What the patch fixes

This is the player readme that ships with the release.

```text
Shiren the Wanderer 3 Portable (ULJS00239) - English patch bug fixes
=====================================================================

Apply Shiren3_EN_fix.xdelta to the existing English-patched ISO
("Mystery Dungeon Shiren The Wanderer 3 (English Patched).iso",
MD5 1c1c3e390d3c9f67223eaee7ec12b0f4) with xdelta3, xdelta UI or Delta Patcher.
Result: MD5 9162ac3a915142480ee7e9d9b945f31d (975,644,672 bytes).

  xdelta3 -d -s "Mystery Dungeon Shiren The Wanderer 3 (English Patched).iso" Shiren3_EN_fix.xdelta "Shiren 3 Portable (English Fixed).iso"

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
* Spell items show their uses in brackets, like staffs and jars ("Whiff Spell[2]"), instead of the kanji counter (枚).
* Floor banners (the dungeon name shown when you reach a new floor) are in
  English, taken from the US Wii version, plus English banners for the six
  PSP-only dungeons (Kokoha Shiren and the rest). The floor counter shows
  "F" instead of 階, and every digit sits fully inside its slot so none
  is clipped.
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
* Typos fixed (availible, occured, Millenium, cant') and leftover Japanese
  UI strings translated.

Not changed
-----------
* Seal (印) markers on weapons and shields stay as single kanji, as in the
  original English patch.
* The staff credits stay in Japanese.

```
