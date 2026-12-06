# Zort Save Editor `1.1.0`

![Static Badge](https://img.shields.io/badge/OS-Windows-blue)
![Static Badge](https://img.shields.io/badge/.NET-10.0-512BD4)
![Static Badge](https://img.shields.io/badge/UI-Qt6-41CD52)
![Static Badge](https://img.shields.io/badge/Game-Zort%20v0.4.9-orange)

An offline save game editor and configuration manager for **Zort v0.4.9**.

Built with C# .NET 10 using [TwoSharpFourQt](https://github.com/KRWCLASSIC/2Sharp4Qt) (Qt6) for a lightweight desktop UI.

## Features

- **Seagate Save (`seagatesave.bin`)**:
  - Edit boat upgrades, repair status, fuel reserve, position coordinates, and supplies (planks, fuel cans, plushie dolls, food).
  - Complete or reset all 16 archipelago islands with one click.
  - Picked collectibles mask and story progression dialog flags.
- **Dynamic Multi-Player Co-op Inventory**:
  - Full support for arbitrary co-op profiles: add/remove player profiles and edit 64-bit Steam IDs.
  - Configure all 5 active loadout slots per player with automatic ammo/item data handling.
- **Game Settings & Finished Maps**:
  - Display settings, resolution, refresh rate / target FPS dropdown, volume sliders, and controls.
  - Finished map flags (`finished.json`) and encountered entities log (`entitylog.txt`).
- **Safety**:
  - Automatically creates timestamped `.bak` backups before modifying any save files on disk.

## Save Location

Zort saves its game data in `%LocalAppData%Low`:

```text
%USERPROFILE%\AppData\LocalLow\Londer Software\Zort\
```

The editor automatically detects this directory on launch. You can also manually browse or select any custom save folder via the toolbar.

## Building from Source

### Prerequisites
- [.NET 10 SDK](https://dotnet.microsoft.com/)
- Python 3.11+

### Build Instructions
```cmd
build
```
Or invoke the build script directly:
```cmd
python scripts/build.py [mode:all|self-contained|raw] [conf:release|debug]
```

Outputs are written to `dist\release\`:
- `dist\release\self-contained\win-x64\zse.exe` — compressed self-contained build (no .NET install required)
- `dist\release\raw\win-x64\zse.exe` — framework-dependent build (uses system .NET 10 runtime)
