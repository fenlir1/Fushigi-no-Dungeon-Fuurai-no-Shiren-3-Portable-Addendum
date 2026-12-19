# Fushigi no Dungeon: Fuurai no Shiren 3 Portable Addendum

Bug fixes and polish for Aka Translations' fan English patch of **Fushigi no Dungeon: Fuurai no
Shiren 3 Portable** (PSP, ULJS00239): the Final Battle works, no more cut-off lines in text boxes,
English floor banners, an optional Fast Mode, and more. [docs/CHANGES.md](docs/CHANGES.md)
lists every fix.

**Thanks to Aka Translations** for the original English patch. The story and game text are their
translation; this project fixes how it runs and displays on the PSP, and only retranslates the
Rescue/online menus and a few PSP-only lines.

The Addendum was made by **Fenlir** together with **Claude** (Anthropic's AI), which did
the reverse-engineering, the fixes and the build tools in this repo.

## Just want to play?

You only need two things:

1. Aka Translations' English-patched PSP ISO, `Mystery Dungeon Shiren The Wanderer 3 (English
   Patched).iso` (MD5 `1c1c3e390d3c9f67223eaee7ec12b0f4`).
2. `Shiren3_EN_Addendum.xdelta` from the [Releases](../../releases) page.

Open [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or xdelta UI, pick the ISO as
the original file and the `.xdelta` as the patch, and apply. That's it. The result has MD5
`d22dfb39d1a2de5a0b00db8b8b7a69fd`. Play it in PPSSPP or on a PSP.

If you used the in-game Data Install before, you can delete the `ULJS00239DATAINSTALL` save
folder: the patched game no longer uses it.

## Highlights

**New in v1.1 (2026-12-19)**

- **Fast Mode** (Options > Settings > Dungeons, replaces "Pick-up Animation"): faster message
  log, faster monster deaths, hold a direction to skip the level-up pose. Off plays exactly
  like the original.
- **Data Install fixed**: installed data no longer brings back Japanese HUD labels, ally lines
  and a broken cutscene font. The install and Memory Stick messages are in English.
- **Boss roar** no longer flashes the main title in PPSSPP (unchanged on a real PSP).
- **Spell stacks** show their count like the US Wii version: `3 Whiff Spell`
- About 3,300 more messages re-wrapped to the letter widths measured in game, and special text
  windows (songs, the newspaper) sized to their text
- English subtitle on the Asuka spin-off title card and English Wanderer Rescue help pages

**Also fixed**

- The Final Battle works
- No more lines hidden or cut off in the 2-line text boxes
- Blank Scrolls accept English names
- English floor banners and a proper "F" floor counter
- Retranslated Rescue / online menus

The full list is in [docs/CHANGES.md](docs/CHANGES.md).

## The original patch's known issues

Aka Translations' patch (v0.01, October 2012) listed these known issues and untranslated parts.
Here is where each one stands in the Addendum:

| Listed in the original patch | Status |
|---|---|
| Spell items show a kanji counter (枚) | **Fixed**: the count is shown like the US Wii, `3 Whiff Spell` |
| Some words run outside the text box (the Wii's boxes were larger) | **Fixed**: page breaks added and about 4,000 pages re-wrapped to the PSP box, using letter widths measured in game |
| Sensei's head disappears for a moment in the bar scene | **Fixed**: the scene runs the PSP's own script code again |
| One unreadable line when the sick Blacksmith gives you a scroll ("*Hack!* *wheeze!*") | **Fixed** |
| Several unreadable lines from the Elder in Chapter 7 | **Fixed** |
| Blank Scrolls have to be written in Japanese | **Fixed**: Blank Scrolls accept English names |
| The 106 floor/town banners are in Japanese | **Fixed**: English banners, built from the US Wii artwork and font |
| Rescue and online text was only machine-translated | **Fixed**: retranslated (menus, messages, rank titles, the 1,000 set phrases, help pages) |
| The warning screen at boot is in Japanese | Not translated. Its ◯ prompt is turned yellow as a sign that the Addendum is applied |
| Some text still needs a proper translation | Story and game text are left as Aka Translations wrote them |

Problems players reported later are fixed too: the Final Battle crash, the Data Install bringing
back Japanese text and a broken font, and the boss-roar title flash in PPSSPP.

Not changed: the staff credits stay in Japanese, and the seal markers on weapons and shields
stay as single kanji, as in the original English patch.

**You don't need anything else in this repo, and you don't need a Wii copy.** Everything below is
only for people who want to rebuild the patch or keep working on it.

---

# For developers: rebuilding or continuing the work

This repo holds the tools and the edits that produce the patch. It contains **no game data**:
to rebuild, you supply your own copies of the games.

## What you need

| File | Put it at | MD5 |
|---|---|---|
| The English-patched PSP ISO, `Mystery Dungeon Shiren The Wanderer 3 (English Patched).iso` | `input/en_patched.iso` | `1c1c3e390d3c9f67223eaee7ec12b0f4` |
| The Japanese PSP ISO (ULJS00239). Any dump works if its `PSP_GAME/USRDIR/F4_DATA.cpk` matches. | `input/jp.iso` | cpk: `198064c2da150d9bf12d615c53485a3c` |
| `body.dat` from the US Wii disc (RFSEEB) | `input/wii/body.dat` | `735a7513c410c2e733fd23a8ec3dd637` |
| `direntry.dat` from the US Wii disc (RFSEEB) | `input/wii/direntry.dat` | `34a5988e49b6b81c41ac64d2d8f67a5a` |

The Wii files are only used to rebuild the English floor banner artwork; no Wii text goes into
the patch. To get them: in Dolphin, right-click
the game, choose **Properties > Filesystem**, open the Data partition, right-click `body.dat` and
`direntry.dat` and pick **Extract File...**.

Software: Python 3.10 or newer, then

```
pip install -r requirements.txt
```

For the release patch you also need [xdelta3 3.3.0](https://github.com/jmacd/xdelta/releases)
(`xdelta3.exe`). Put it on your PATH or set `SHIREN3_XDELTA3` to its full path. Without it,
`make.py patch` falls back to `tools/vcdiff.py`, which works but makes a much larger patch.

## Building

```
python make.py all
```

This runs four steps, which you can also run one at a time:

| Step | What it does |
|---|---|
| `python make.py extract` | Checks the MD5s and unpacks the scripts, `.ini` files, banners and font table into `work/`. |
| `python make.py text` | Merges the English text into the PSP scripts and applies the text, ini and banner fixes (`work/merged/`). |
| `python make.py build` | Rebuilds `F4_DATA.cpk`, patches the EBOOT and writes `out/Shiren 3 Portable (English Addendum).iso`. |
| `python make.py patch` | Writes `out/Shiren3_EN_Addendum.xdelta` (English-patched ISO to finished ISO, about 1 MB with xdelta3) and checks that it applies back to the built ISO exactly. |

The build is deterministic on Windows (the Asuka title card is drawn with Arial Bold, and a very
different Pillow version could change that image). With unchanged inputs and tools the ISO MD5 is
`d22dfb39d1a2de5a0b00db8b8b7a69fd`, and `make.py build` says so. After you change something,
a different MD5 is expected.

`work/reflow_log.txt` lists every text page that was re-wrapped (before and after). It contains
game text, so it is not committed.

## Where to make changes

| To change | Edit |
|---|---|
| A specific script line (wrong text, missing line, bad split) | `RUN_FIXES` in [tools/fixes.py](tools/fixes.py) |
| A typo everywhere in the scripts | `BYTE_FIXES` in [tools/fixes.py](tools/fixes.py) |
| Rescue / online menus, messages, set phrases | [tools/online_tr.py](tools/online_tr.py) |
| Other `.ini` typos | `EDITS` in [tools/inifix.py](tools/inifix.py) |
| Text wrapping widths | `OVER`, `OVER2`, `wrap_words` in [tools/pipeline.py](tools/pipeline.py), `wrap_pages` in [tools/pipeline.py](tools/pipeline.py), character widths in [tools/gw.py](tools/gw.py) |
| Hard-coded strings and code in the executable | [tools/ebootpatch.py](tools/ebootpatch.py) |
| Floor banners | [tools/pspbanner.py](tools/pspbanner.py), [tools/mkbanner_wiifont.py](tools/mkbanner_wiifont.py) |
| Fast Mode | [tools/pspfastmode.py](tools/pspfastmode.py) |
| Data Install fix and system messages | [tools/installfix.py](tools/installfix.py) |
| Boss roar title flash | [tools/roarfix.py](tools/roarfix.py) |
| Asuka title card, Rescue help pages | [tools/asukacard.py](tools/asukacard.py), [tools/rescuehelp.py](tools/rescuehelp.py) |

[docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) explains the file formats and each step.

Testing was done in PPSSPP. [tools/pp.py](tools/pp.py) and [tools/go.py](tools/go.py) drive
PPSSPP's debugger WebSocket (enable it in PPSSPP's developer settings) to press buttons and take
screenshots.

## Releasing

Only the `.xdelta` is published, as a GitHub Release. Never commit or attach ISOs, extracted
files or dumped scripts; `.gitignore` keeps `input/`, `work/` and `out/` out of git.

To test a patch from the command line:

```
xdelta3 -d -s input/en_patched.iso out/Shiren3_EN_Addendum.xdelta "Shiren 3 Portable (English Addendum).iso"
```

## Contributing

Before sending a change, run `python make.py all` and check the ISO still builds. If the change
is meant to alter the game, note the new ISO MD5 in `make.py` and in this README.

## Credits

- **Fenlir**: project lead, the Addendum fixes and testing.
- **Aka Translations**: the original English translation patch this project builds on.
- Floor banner artwork from the US Wii release, *Shiren the Wanderer*.
- Fixes and tooling developed with Claude (Anthropic).
