# The Legend of Zelda: Triforce of the Gods - Title Screen Restoration

![Before and after](images/before_after.png)

Restores the original Japanese subtitle to the title screen of *The Legend of Zelda: A Link to the Past* (SNES). "A LINK TO THE PAST" under the ZELDA logo becomes "TRIFORCE OF THE GODS", from the Japanese title *Zelda no Densetsu: Kamigami no Triforce*. Only the title screen changes; the script, graphics and gameplay are untouched.

**[Download v1.0](https://github.com/RetchERez/Zelda-ALttP-Triforce-of-the-Gods-Title/releases/tag/v1.0)**

## Lettering

- Every letter is the game's own logo lettering at full size, taken pixel for pixel from "THE LEGEND OF" and "A LINK TO THE PAST"
- The logo never had an R or a C; R is built from the game's own P and C from its own G and O, on the same top and bottom lines as the rest
- Same silver gradient, outline and palette as the original subtitle
- Centered on the same point as the original subtitle, just below the Z, clear of the logo, the sword and the Triforce

## Compatibility

One IPS patch works on both:

| ROM | CRC32 before | CRC32 after |
|---|---|---|
| The Legend of Zelda - A Link to the Past (USA), headerless | 777AAC2F | 83644A9D |
| The same ROM with [Native Fixes and Translation Improvement](https://retrogametalk.com/repo/snes-rom/the-legend-of-zelda-a-link-to-the-past-native-fixes/) v1.1 by [Rodimus Primal](https://www.romhacking.net/community/2564/) | 61F6ABFB | 95E84D49 |

For Native Fixes, apply Native Fixes first, then this patch. Headered ROMs (1,049,088 bytes) need the 512-byte header removed first. Use any IPS patcher (Floating IPS, Lunar IPS, ROM Patcher JS).

## How it works

- The game uploads the title screen's tilemap through a shared routine at `$00:92B2`; a 4-byte hook at `$00:933F` jumps to new code when a list ends
- The new code acts only on a bank `$0C` list whose row-17 header matches the title's own data, so it works whether or not a hack has moved the title tilemap (US 1.0 keeps it at `$0C:DD6D`, Native Fixes v1.1 at `$0C:E179`)
- It copies 38 new tiles and three map rows into VRAM with a table-driven DMA loop
- The tiles go into VRAM slots that neither the title nor the intro story displays; the intro reuses the title's VRAM without reloading it, so this was checked over 222 VRAM snapshots from the title through the attract demo
- Code and data sit in `$1B:B1F0-$1B:B7CA`, padding that is identical in both ROMs
- The internal header checksum is left as is so one patch fits both ROMs

## Tested

Mesen on both ROMs: title fade-in, the intro story, the attract demo, the loop back to the title and pressing Start into the file select screen. Not yet tested on real hardware or flash carts.

## Building

The tools are Python 3 with Pillow. They need data dumped from your own ROM; none of it is included here.

1. Run `tools/mesen/title_dump.lua` in Mesen (`Mesen.exe --testrunner ROM title_dump.lua`) to write `work/vram.bin` and `work/cgram.bin` from the title screen
2. `python tools/font.py work/vram.bin work/font.json` extracts the logo lettering
3. `python tools/build.py IN.sfc OUT.sfc` builds the patched ROM
4. `python tools/ips.py make IN.sfc OUT.sfc patch.ips` makes the patch

`tools/mesen/vram_timeline.lua`, `tools/vsafe.py` and `tools/vcheck.py` are the VRAM safety checks.

## Credits

- [Rodimus Primal](https://www.romhacking.net/community/2564/), for [Native Fixes and Translation Improvement](https://retrogametalk.com/repo/snes-rom/the-legend-of-zelda-a-link-to-the-past-native-fixes/), which inspired this patch (also on [RHDN](https://www.romhacking.net/hacks/9255/))
- theNightStar, whose review of it pointed out that restoring the original terminology should include the original subtitle
- Title screen restoration: RetchERez

---

Unofficial fan project. Ownership, reuse and warranty: [legal notice](LEGAL.md)
