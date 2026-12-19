# How the fixes work

## The problem

The existing fan English patch (the ISO this project starts from) had already replaced the PSP
game's event scripts (`script/*.fsb` inside `PSP_GAME/USRDIR/F4_DATA.cpk`) with English scripts
built on the **US Wii** version. The script engine is the same, but the PSP version changed some
scenes, so those scripts call things the PSP build does not have. That is what crashes the Final
Battle and drops Sensei's motion load in the bar scene. The Wii text boxes also hold more than 2
lines, so on the PSP the 3rd and later lines of a page were never shown.

The fix keeps the **Japanese PSP scripts** (all of their code) and moves the English lines **that
are already in the fan patch** into them. This project adds no text from the Wii disc. The only
thing taken from the US Wii disc is the floor banner artwork (step 6).

## Pipeline

```
input/en_patched.iso ──isoget──> work/enfiles/{EBOOT.BIN,F4_DATA.cpk} ──cpkx──> work/en_x/
input/jp.iso         ──isoget──> work/jpfiles/F4_DATA.cpk            ──cpkx──> work/jp_x/
input/wii/*.dat  (banner textures)

pipeline.py   jp_x + en_x scripts -> merge -> fixes -> autopage -> reflow -> work/merged/script/
  inifix.py     en_x ini + edits                                     -> work/merged/*.ini
  pspbanner.py  Wii banners -> PSP GIM textures                      -> work/merged/gr/sys/banner/
build.py      enfiles/F4_DATA.cpk + merged/ -> cpkbuild -> isopatch -> ebootpatch -> out/*.iso
xdelta3       en_patched.iso -> out/*.iso  => out/Shiren3_EN_Addendum.xdelta
```

Everything is plain Python. `make.py` runs the steps in order.

## Script files (`.fsb`)

[tools/fsb.py](../tools/fsb.py) reads them.

- Header: at `+4` the offset of the sub-header, at `+8` the offset of the pointer list.
- Byte code starts at `0x20` and runs until the function name strings. Each token is an opcode
  byte and a payload; `fsb.OPS` gives the payload kind per opcode (fixed size, a null-terminated
  string, or the variable-reference form of `0x08`).
- Opcodes that matter here: `0x34` = one line of message text (null-terminated),
  `0x33` = a short op found between text lines, `0x2c` / `0x2d` = open / close a message window.
- Sub-header: three words (two offsets and `0x20`), then `(name pointer, code offset)` pairs, one
  per function, ending at a zero.
- Pointer list: absolute file offsets that need relocation, stored as deltas in 7-bit big-endian
  varints, ending with `0`.

When text lengths change, [tools/merge.py](../tools/merge.py) `build_groups` re-serialises the
code, maps every old token offset to its new one, moves the tail, and rewrites the header, the
function table and the pointer list.

### Text encoding

English lines use single-byte Latin-1 with a few remaps, and Shift-JIS for the control glyphs:

| Bytes | Meaning |
|---|---|
| `0xBC` / `0xB8` / `0xBB` | `'` / `!` / `?` |
| `81 A5` (▼) at the end of a line | page break (wait for button, clear box) |
| `81 88 81 A0` | end of the message box |
| leading `\r` | the line continues the current page (2nd line of the box) |
| `[wA]`, `[s0]`, `[ms:..]` | waits, speed and other inline commands |
| `!cX` … `!r` | colour on / reset |

[tools/fixes.py](../tools/fixes.py) has `E()` (English text to game bytes) and `J()` (Shift-JIS).

## Step 1: merge English into the PSP scripts

`merge.merge_u` turns both scripts into a list of units: each run of text lines becomes one `MSG`
unit, every other token is its own unit keyed by its bytes. `difflib.SequenceMatcher` aligns the
JP unit list with the EN unit list. Where they line up, the JP message is replaced by the EN
message (all its lines). Where a block differs, messages are paired in order; leftovers are logged
as `JPONLY` (a PSP-only line the fan patch has no English for) or `ENONLY`.

There are three `JPONLY` lines (bs022, gr025, sd002). They are translated by hand in `RUN_FIXES`.

## Step 2: hand fixes

`fixes.py`:

- `BYTE_FIXES`: byte replacements applied to every text line (broken `[s0]` / `[wA]` tags).
- `RUN_FIXES`: `(file, old lines, new lines)`. The run of consecutive text lines `old` is found in
  the merged script and replaced by `new` (the count may differ). The build stops if a run is not
  found, so a fix can never silently miss.
- `NO_AUTOPAGE`: scripts left alone by steps 3 and 4 (debug, world map and menu scripts).

## Step 3: autopage

[tools/pages.py](../tools/pages.py) splits each message into pages. The PSP box shows 2 lines,
so any page with more than 2 non-empty lines gets a page break (`81 A5`) after every 2nd line.
Pages with `[s0]` or `[ms:` are skipped (timed or special text).

Afterwards, a line that starts a new page must not begin with `\r`: the engine would draw an empty
first row and push the last line out of the box. The Japanese scripts never do this; about 2,300
English lines did. Those `\r` are removed.

## Step 4: reflow

[tools/gw.py](../tools/gw.py) gives a line's real on-screen width from letter widths measured in
the game (most letters 11, space 6, `i l I` 7, `!` 9, `?` 13, `'` 11, `"` 17; double-byte glyphs from
the font table; long runtime values such as item names are budgeted). A page is re-wrapped when a
1st line is wider than `DLG_L1` or a 2nd line wider than `DLG_L2` (the 2nd line must stay clear
of the ▼ arrow). `wrap_pages` in [tools/pipeline.py](../tools/pipeline.py) re-wraps the words of a
run of pages to those widths, two lines per page, and starts a new page at the end of a sentence
where it can. `WINDOW_FIXES` in [tools/fixes.py](../tools/fixes.py) resizes a few special text
windows (songs, the newspaper, voice lines) to fit their text. Every re-wrapped page is written to
`work/reflow_log.txt`.

## Step 5: ini files

[tools/inifix.py](../tools/inifix.py) writes `text.ini` and `menuname.ini`:

- typo fixes (`EDITS`),
- the Rescue / online retranslation in [tools/online_tr.py](../tools/online_tr.py): `MENU` and
  `TEXT` replace values by key, `PHRASES` maps each Japanese set phrase (`FixedMenu.N`) to English.
  Set phrases that are item or monster names are filled from the other ini files by matching keys
  between the JP and EN versions.

Labels are kept short enough to fit the PSP menus (about 42 characters per line, `!n` = new line).

## Step 6: floor banners

`gr/sys/banner/banner_XX.gim` are 512x64 GIM textures in DXT3 (PPSSPP block layout: u32 colour
indices, u16 c0, u16 c1 in BGR565, u64 alpha). The English patch left them in Japanese.

[tools/pspbanner.py](../tools/pspbanner.py) takes the US Wii banners (`banner_XX.tex` in Wii
`body.dat`, AT3P-compressed, CI8 512x256 with an RGB5A3 palette; readers in
[tools/wiiat3p.py](../tools/wiiat3p.py) and [tools/bannertex.py](../tools/bannertex.py)). The
index order is the same on both. It crops the name band, scales it by 3/4 into the PSP layout and
encodes DXT3.

Banners 100-105 are the six PSP-only dungeons, which have no Wii banner.
[tools/mkbanner_wiifont.py](../tools/mkbanner_wiifont.py) cuts letters out of real Wii banners,
sets the new names with the Wii spacing, and draws them with the Wii shadow on a blank swoosh made
by [tools/bannerbg.py](../tools/bannerbg.py).

`banner_floornum.gim`: the 階 cell becomes the Wii "F", then all 11 glyphs (0-9, F) are centred in
their 30 px slots. The game cuts glyph n at u = 30n..30n+30 (table at EBOOT `0x38c1f4`); the
original strip sat each digit 4-6 px right of its slot, which clipped its right edge.

## Step 7: EBOOT

The English ISO's `EBOOT.BIN` is already a decrypted ELF. Addresses below are virtual addresses;
file offset = address + `0xC0`. [tools/ebootpatch.py](../tools/ebootpatch.py) checks the old bytes
before writing, so it fails loudly on a different EBOOT.

- **Blank Scroll names**: the game converts the typed name (6 full-width characters) to Shift-JIS
  and compares it case-insensitively with a 34-entry table at `0x38cf34` of
  `(string pointer, scroll id)`. The kana strings are replaced with full-width English names cut
  to 6 letters, written into the old kana strings and five unused script-engine debug messages.
- **Spell count**: item lists printed `N` + a hard-coded 枚 after the name. The count block at
  `0x1863c0` now loads the count and jumps to a cave at `0x2e6a50` (an unreferenced VFPU leaf
  function). The cave finds the colour code `!c7` in the item's name buffer, shifts the name right
  and writes `N ` / `NN ` in front of it, like the US Wii (`3 Whiff Spell`). It returns through
  the original `j 0x185f10` at `0x18643c`, which must stay there because that word carries the
  module's R_MIPS_26 relocation. `0x1863c4` is also a branch target and stays an entry point.
- **Leftover Japanese UI strings** in the Rescue screens are overwritten in place (same size or
  smaller slots).

Further EBOOT patches, applied in this order by `build.py` after `ebootpatch.py`:

- **Fast Mode** ([tools/pspfastmode.py](../tools/pspfastmode.py)): the Dungeons option
  "Pick-up Animation" is relabelled "Fast Mode" (`text.ini`) and its saved byte is read by three
  hooks: message-log hold 8 -> 4 ticks, death fade 12 -> 6 ticks, and the level-up pose ends while
  a direction is held. The hooks branch to caves in unreferenced functions.
- **Data Install** ([tools/installfix.py](../tools/installfix.py)): the installed copy is the
  untranslated Japanese data. The path the game loads it from is renamed so the open fails as if
  nothing were installed, and everything is read from the English `F4_DATA.cpk`. Fourteen
  Japanese system dialog texts (Memory Stick, sleep, install) are translated in place.
- **Boss roar** ([tools/roarfix.py](../tools/roarfix.py)): the roar screen effect drew a quad
  taller than the 272-line screen, which PPSSPP showed as a flash of the title screen. The height
  is clamped to 272; a real PSP looks the same as before.

Two image and data fixes run at the end of `pipeline.py`:

- [tools/asukacard.py](../tools/asukacard.py) adds the US Wii English subtitle to the Asuka
  spin-off title card (tiles `bg05r_NN` in `gr/gr/to001/to001.gmo`). It draws the text with Arial
  Bold (`C:/Windows/Fonts/arialbd.ttf`), so this step needs Windows or that font at that path.
- [tools/rescuehelp.py](../tools/rescuehelp.py) translates the Wanderer Rescue help pages in
  `ms/ms_06.bin`, a SIR0 file ([tools/sir0ms.py](../tools/sir0ms.py) rebuilds its pointer list).

## Step 8: rebuild the archive and the ISO

[tools/cpkbuild.py](../tools/cpkbuild.py) rewrites `F4_DATA.cpk` in the original file order,
replacing changed files (stored uncompressed), 2048-byte aligned, and updates `FileOffset`,
`FileSize` and `ExtractSize` in the TOC and the TOC/ETOC offsets in the header.

[tools/isopatch.py](../tools/isopatch.py) copies the English ISO up to the cpk, writes the new cpk,
moves the files that came after it, and patches their directory records and the volume size.
`build.py` then writes the patched EBOOT over the old one (same size).

## Step 9: the patch file

The release patch is made with xdelta3 3.3.0: `xdelta3 -e -9 -S none -B 1073741824`.
The large source window (`-B`) lets it find data that moved inside the ISO, `-S none` (no
secondary compression, about 1 MB) keeps it readable by every xdelta patcher such as Delta
Patcher and xdelta UI, and each window carries an Adler-32 checksum, so applying it to the wrong ISO
fails instead of producing a broken game.

Fallback: [tools/vcdiff.py](../tools/vcdiff.py) is a small VCDIFF (RFC 3284) encoder whose output
xdelta3 reads. It matches whole 2048-byte sectors, since files inside the ISO and the cpk are sector
aligned. `python tools/vcdiff.py decode SRC PATCH OUT` applies a patch without xdelta3.

## Other helpers

- [tools/isolist.py](../tools/isolist.py): compare the file lists of two ISOs.
- [tools/width.py](../tools/width.py): width of a line from the game's own font table
  (`kanji.tbl`).
- [tools/pp.py](../tools/pp.py), [tools/go.py](../tools/go.py): PPSSPP debugger WebSocket client
  (buttons, memory, screenshots). Example: `python tools/go.py cross*3 w1 shot.png`.
