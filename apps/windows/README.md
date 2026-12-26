# Cyclorama Dawn for Windows 11

Native Windows 11 `.theme` packs, alpine lake wallpapers in 1080p and 4K, and backup-first PowerShell installers calibrated from [`brand/rfs.tokens.json`](../../brand/rfs.tokens.json) (**Cyclorama Dawn v3.3.2**) for **[Windows 11](https://www.microsoft.com/windows/)** (`Windows 11 .theme + Wallpapers + .ps1`).

## Install

1. For just the picture, open the wallpapers folder and choose the 1080p or 4K image. Use **Set as desktop background**.
2. For the full theme, open PowerShell in `apps/windows/`. Preview the change with `.\install-cyclorama-dawn.ps1 -WhatIf`. Substitute `steel` or `day` for the other themes.
3. Run the same command without `-WhatIf` to change the wallpaper and Windows colors. The first run saves your original color settings in `%LOCALAPPDATA%\rfs-themes\windows\backup-pre-rfs.reg`.
4. Switch themes in **Settings > Personalization > Themes**. Use `-Resolution 4k` to force 4K or `-TintTaskbar` to color Start and the taskbar.

### Preview and install

```powershell
# Preview the changes without applying them
.\install-cyclorama-dawn.ps1 -WhatIf

# Apply Dawn with automatic resolution selection
.\install-cyclorama-dawn.ps1

# To use Steel instead, with 4K and a tinted taskbar
.\install-cyclorama-steel.ps1 -Resolution 4k -TintTaskbar
```

### Removing the theme

1. Choose another theme in **Settings > Personalization > Themes**.
2. To get back the exact colors and wallpaper from before the first run, double-click `%LOCALAPPDATA%\rfs-themes\windows\backup-pre-rfs.reg`. The file holds every setting under `HKCU\Control Panel\Desktop` from that day, so others go back too, such as the screen saver. Sign out and in again to see them.
3. Once the desktop looks right, delete the files the installer copied. The backup and any files of your own stay in these folders.

```powershell
$themes = "$env:LOCALAPPDATA\Microsoft\Windows\Themes"
$copies = "$env:LOCALAPPDATA\rfs-themes\windows"
Remove-Item -LiteralPath "$themes\Cyclorama Dawn.theme"
Remove-Item -LiteralPath "$themes\Cyclorama Steel.theme"
Remove-Item -LiteralPath "$themes\Cyclorama Day.theme"
Remove-Item -LiteralPath "$copies\Cyclorama Dawn.theme"
Remove-Item -LiteralPath "$copies\Cyclorama Steel.theme"
Remove-Item -LiteralPath "$copies\Cyclorama Day.theme"
Remove-Item -LiteralPath "$copies\wallpapers\cyclorama-dawn-1080p.png"
Remove-Item -LiteralPath "$copies\wallpapers\cyclorama-dawn-4k.png"
Remove-Item -LiteralPath "$copies\wallpapers\cyclorama-steel-1080p.png"
Remove-Item -LiteralPath "$copies\wallpapers\cyclorama-steel-4k.png"
Remove-Item -LiteralPath "$copies\wallpapers\cyclorama-day-1080p.png"
Remove-Item -LiteralPath "$copies\wallpapers\cyclorama-day-4k.png"
```

4. When you no longer need the backup, delete it as well. The folders go too, unless they hold files of your own.

```powershell
$copies = "$env:LOCALAPPDATA\rfs-themes\windows"
$backup = "$copies\backup-pre-rfs.reg"
if (Test-Path -LiteralPath $backup) { Remove-Item -LiteralPath $backup }
foreach ($folder in "$copies\wallpapers", $copies, "$env:LOCALAPPDATA\rfs-themes") {
    if ((Test-Path -LiteralPath $folder) -and -not (Get-ChildItem -LiteralPath $folder -Force)) {
        Remove-Item -LiteralPath $folder
    }
}
```

## Included Files

| Artifact | Path |
|---|---|
| Cyclorama Dawn Theme (Cyclorama Dawn.theme) | [`Cyclorama Dawn.theme`](Cyclorama%20Dawn.theme) |
| Cyclorama Steel Theme (Cyclorama Steel.theme) | [`Cyclorama Steel.theme`](Cyclorama%20Steel.theme) |
| Cyclorama Day Theme (Cyclorama Day.theme) | [`Cyclorama Day.theme`](Cyclorama%20Day.theme) |
| Cyclorama Dawn Installer (install-cyclorama-dawn.ps1) | [`install-cyclorama-dawn.ps1`](install-cyclorama-dawn.ps1) |
| Cyclorama Steel Installer (install-cyclorama-steel.ps1) | [`install-cyclorama-steel.ps1`](install-cyclorama-steel.ps1) |
| Cyclorama Day Installer (install-cyclorama-day.ps1) | [`install-cyclorama-day.ps1`](install-cyclorama-day.ps1) |
| Cyclorama Dawn Wallpaper 1080p | [`wallpapers/cyclorama-dawn-1080p.png`](wallpapers/cyclorama-dawn-1080p.png) |
| Cyclorama Dawn Wallpaper 4K | [`wallpapers/cyclorama-dawn-4k.png`](wallpapers/cyclorama-dawn-4k.png) |
| Cyclorama Steel Wallpaper 1080p | [`wallpapers/cyclorama-steel-1080p.png`](wallpapers/cyclorama-steel-1080p.png) |
| Cyclorama Steel Wallpaper 4K | [`wallpapers/cyclorama-steel-4k.png`](wallpapers/cyclorama-steel-4k.png) |
| Cyclorama Day Wallpaper 1080p | [`wallpapers/cyclorama-day-1080p.png`](wallpapers/cyclorama-day-1080p.png) |
| Cyclorama Day Wallpaper 4K | [`wallpapers/cyclorama-day-4k.png`](wallpapers/cyclorama-day-4k.png) |

## Variants

| Variant | Lighting Cue | Mode | Colorization (`ARGB`) | DWM Accent (`ABGR`) | Background | Wallpapers |
|---|---|---|---|---|---|---|
| **Cyclorama Dawn** | `LX 263` | `dark` | `0xC4F06E2B` | `0xFF2B6EF0` | `#050507` | [1080p](wallpapers/cyclorama-dawn-1080p.png) · [4K](wallpapers/cyclorama-dawn-4k.png) |
| **Cyclorama Steel** | `LX 263` | `dark` | `0xC41F547A` | `0xFF7A541F` | `#050507` | [1080p](wallpapers/cyclorama-steel-1080p.png) · [4K](wallpapers/cyclorama-steel-4k.png) |
| **Cyclorama Day** | `LX 512` | `light` | `0xC4AD3D0A` | `0xFF0A3DAD` | `#F5F7F9` | [1080p](wallpapers/cyclorama-day-1080p.png) · [4K](wallpapers/cyclorama-day-4k.png) |

## 8-Slot Windows 11 `AccentPalette`

| Variant | Light3 | Light2 | Light1 | Accent | Dark1 | Dark2 | Dark3 | Complementary |
|---|---|---|---|---|---|---|---|---|
| **Cyclorama Dawn** | `#FFD2B3` | `#FFB07A` | `#FF9254` | `#F06E2B` | `#CC5016` | `#9E3B0C` | `#5C2006` | `#74B8E8` |
| **Cyclorama Steel** | `#CDE7FA` | `#99CDF2` | `#74B8E8` | `#1F547A` | `#18496B` | `#123955` | `#0B2436` | `#FF9254` |
| **Cyclorama Day** | `#F8C9B0` | `#F09B6E` | `#D45B24` | `#AD3D0A` | `#8B2F06` | `#6A2304` | `#471602` | `#18496B` |

## Previews

### 1. Cyclorama Dawn (`LX 263 · Beacon Orange`)

An orange sunrise over an alpine lake with dark windows and Beacon Orange highlights.

![Cyclorama Dawn Windows 11 desktop preview](previews/cyclorama-dawn.svg)

### 2. Cyclorama Steel (`LX 263 · Steel Blue`)

Cool blue light on the same ridges with a dark desktop and Steel highlights.

![Cyclorama Steel Windows 11 desktop preview](previews/cyclorama-steel.svg)

### 3. Cyclorama Day (`LX 512 · Alabaster Day`)

Pale sky, light windows and a warm orange sun above the lake.

![Cyclorama Day Windows 11 desktop preview](previews/cyclorama-day.svg)

## Regenerating

```sh
python tools/build_windows.py
```

Browse all ports in the [Cyclorama Dawn Theme Gallery](https://real-fruit-snacks.github.io/rfs-themes/) or on [GitHub](https://github.com/Real-Fruit-Snacks/rfs-themes).
