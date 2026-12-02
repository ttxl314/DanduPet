![Dandu](docs/images/banner.png)

[简体中文](README.md) ｜ **English**

# Dandu — a tiny Windows desktop pet

> A translucent, always-on-top, draggable orange fuzzball that lives in the corner of your desktop.
>
> Pure **Python + tkinter + Pillow**. No framework, no registry, no background service — and a **single 21 MB .exe** that needs nothing installed on the target machine.

![demo](docs/images/demo.gif)

## Features

- **Transparent frameless window** — a magenta colour key (`-transparentcolor`) makes everything but the pet invisible.
- **Sprite-sheet animation** — one `1536×2288` WebP (8 cols × 11 rows, `192×208` per cell) drives `idle` / `walk`.
- **Drag with direction-aware mirroring** — walking animation flips live as you change drag direction.
- **Click** toggles an info bubble; **right click** opens a menu: pets, size (5 presets), autostart, about, quit.
- **Autostart without the registry** — a `.lnk` in the user's Startup folder, so it keeps working when security software blocks `HKCU\...\Run`.
- **Extensible** — drop `pets/<id>/pet.json` + a sprite sheet in and it shows up in the menu.

## Download

Grab `DanduPet.exe` from [Releases](https://github.com/ttxl314/DanduPet/releases) (Windows x64, ~21 MB, no install).

## Run from source

```bash
git clone https://github.com/ttxl314/DanduPet.git
cd DanduPet
python -m pip install -r requirements.txt
pythonw pet.pyw
```

Requires Windows 10/11 x64, Python 3.9+ (tkinter included), Pillow.

On Windows you can also just double-click `start-pet.vbs` (no console window), or use
`enable-autostart.cmd` / `disable-autostart.cmd` to toggle autostart from the command line.

## Build the exe

```bat
python -m pip install -r requirements-dev.txt
python -m PyInstaller DanduPet.spec --noconfirm
```

Output: `dist\DanduPet.exe` (single file, no console, icon + version info embedded, numpy/scipy excluded — 32 MB → 21 MB).

## Add your own pet

```
pets/<id>/pet.json          # id, displayName, description, frame, animations
pets/<id>/spritesheet.webp  # transparent N×M grid
```

`frame` = `{width, height, cols, rows}` must match the sheet; `animations` maps names to
`{row, startCol, count, fps}`. `idle` and `walk` are what the app uses by default.

## Development

```bash
python -m unittest discover -s tests -v   # asset/manifest consistency checks
python tools/make_assets.py               # regenerate icon, demo.gif, banner from the sheet
python pet.pyw --version
python pet.pyw --autostart on|off
```

Release process: see [docs/RELEASING.md](docs/RELEASING.md).

## Notes

- Antivirus false positives on PyInstaller one-file exes are common — the full source is here, build it yourself.
- SmartScreen will warn on an unsigned exe ("More info" → "Run anyway").
- Autostart writes a shortcut, never the registry. Moved the folder? Toggle autostart once.

## License

[MIT](LICENSE). The Dandu character/sprite assets are open-sourced together with the code; please keep attribution.

---

Made for people who like a little creature on their desktop. PRs adding new pets are welcome.
