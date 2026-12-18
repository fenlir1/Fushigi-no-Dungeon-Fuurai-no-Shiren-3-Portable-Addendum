# Fushigi no Dungeon: Fuurai no Shiren 3 Portable Addendum

Bug fixes for Aka Translations' fan English patch of **Fushigi no Dungeon: Fuurai no Shiren 3
Portable** (PSP, ULJS00239): the Final Battle works, no more cut-off lines in text boxes, English
floor banners, Blank Scrolls that accept English, and more. [docs/CHANGES.md](docs/CHANGES.md)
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
2. `Shiren3_EN_fix.xdelta` from the [Releases](../../releases) page.

Open [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or xdelta UI, pick the ISO as
the original file and the `.xdelta` as the patch, and apply. That's it. The result has MD5
`9162ac3a915142480ee7e9d9b945f31d`. Play it in PPSSPP or on a PSP.

## Highlights

- The Final Battle works
- No more lines hidden or cut off in the 2-line text boxes
- Spells show their uses like staffs: `Whiff Spell[2]`
- Blank Scrolls accept English names
- English floor banners and a proper "F" floor counter
- Retranslated Rescue / online menus

The full list is in [docs/CHANGES.md](docs/CHANGES.md).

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
| `python make.py build` | Rebuilds `F4_DATA.cpk`, patches the EBOOT and writes `out/Shiren 3 Portable (English Fixed).iso`. |
| `python make.py patch` | Writes `out/Shiren3_EN_fix.xdelta` (English-patched ISO to finished ISO, about 800 KB with xdelta3) and checks that it applies back to the built ISO exactly. |

The build is deterministic. With unchanged inputs and tools the ISO MD5 is
`9162ac3a915142480ee7e9d9b945f31d`, and `make.py build` says so. After you change something,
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
| Text wrapping widths | `OVER`, `OVER2`, `wrap_words` in [tools/pipeline.py](tools/pipeline.py), character widths in [tools/est.py](tools/est.py) |
| Hard-coded strings and code in the executable | [tools/ebootpatch.py](tools/ebootpatch.py) |
| Floor banners | [tools/pspbanner.py](tools/pspbanner.py), [tools/mkbanner_wiifont.py](tools/mkbanner_wiifont.py) |

[docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) explains the file formats and each step.

Testing was done in PPSSPP. [tools/pp.py](tools/pp.py) and [tools/go.py](tools/go.py) drive
PPSSPP's debugger WebSocket (enable it in PPSSPP's developer settings) to press buttons and take
screenshots.

## Releasing

Only the `.xdelta` is published, as a GitHub Release. Never commit or attach ISOs, extracted
files or dumped scripts; `.gitignore` keeps `input/`, `work/` and `out/` out of git.

To test a patch from the command line:

```
xdelta3 -d -s input/en_patched.iso out/Shiren3_EN_fix.xdelta "Shiren 3 Portable (English Fixed).iso"
```

## Contributing

Before sending a change, run `python make.py all` and check the ISO still builds. If the change
is meant to alter the game, note the new ISO MD5 in `make.py` and in this README.

## Credits

- **Fenlir**: project lead, the Addendum fixes and testing.
- **Aka Translations**: the original English translation patch this project builds on.
- Floor banner artwork from the US Wii release, *Shiren the Wanderer*.
- Fixes and tooling developed with Claude (Anthropic).
