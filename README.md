# Fushigi no Dungeon: Fuurai no Shiren 3 Portable Addendum

Bug fixes for the existing fan English patch of **Fushigi no Dungeon: Fuurai no Shiren 3 Portable**
(PSP, ULJS00239). The fan patch put the US Wii scripts into the PSP game, which breaks the Final
Battle, cuts lines off the PSP's 2-line text boxes and leaves some text in Japanese. This project
merges the English text into the PSP's own scripts and fixes the layout, banners and menus.
[docs/CHANGES.md](docs/CHANGES.md) lists every fix.

**Players:** download `Shiren3_EN_fix.xdelta` from the
[Releases](../../releases) page and follow the steps there. You do not need anything else in this repo.

This repo holds the tools and the edits that produce that patch, so anyone can rebuild it or keep
working on it. It contains **no game data**: you supply your own copies of the games.

---

## What you need

| File | Put it at | MD5 |
|---|---|---|
| The English-patched PSP ISO, `Mystery Dungeon Shiren The Wanderer 3 (English Patched).iso` | `input/en_patched.iso` | `1c1c3e390d3c9f67223eaee7ec12b0f4` |
| The Japanese PSP ISO (ULJS00239). Any dump works if its `PSP_GAME/USRDIR/F4_DATA.cpk` matches. | `input/jp.iso` | cpk: `198064c2da150d9bf12d615c53485a3c` |
| `body.dat` from the US Wii disc (RFSEEB) | `input/wii/body.dat` | `735a7513c410c2e733fd23a8ec3dd637` |
| `direntry.dat` from the US Wii disc (RFSEEB) | `input/wii/direntry.dat` | `34a5988e49b6b81c41ac64d2d8f67a5a` |

The Wii files are only used for the English floor banners. To get them: in Dolphin, right-click
the game, choose **Properties > Filesystem**, open the Data partition, right-click `body.dat` and
`direntry.dat` and pick **Extract File...**.

Software: Python 3.10 or newer, then

```
pip install -r requirements.txt
```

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
| `python make.py patch` | Writes `out/Shiren3_EN_fix.xdelta` (English-patched ISO to fixed ISO). |

The build is deterministic. With unchanged inputs and tools the ISO MD5 is
`1bc9ddb55c72ec1cb2e219f67dc27196`, and `make.py build` says so. After you change something,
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

Players apply it with xdelta3, xdelta UI or Delta Patcher:

```
xdelta3 -d -s "Mystery Dungeon Shiren The Wanderer 3 (English Patched).iso" Shiren3_EN_fix.xdelta "Shiren 3 Portable (English Fixed).iso"
```

## Not covered

The staff credits stay in Japanese, and the seal markers on weapons and shields stay as single
kanji, as in the original English patch.
