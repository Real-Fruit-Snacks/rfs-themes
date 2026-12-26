#!/usr/bin/env python3
"""Generate Cyclorama Dawn Windows 11 theme pack, Oklab wallpapers,
backup-first PowerShell installers, and SVG previews for apps/windows/.

Generates:
  - apps/windows/wallpapers/cyclorama-{dawn,steel,day}-{1080p,4k}.png
  - apps/windows/Cyclorama {Dawn,Steel,Day}.theme
  - apps/windows/install-cyclorama-{dawn,steel,day}.ps1
  - apps/windows/previews/cyclorama-{dawn,steel,day}.svg (+ docs/assets/previews/windows/)
  - apps/windows/themes.json & apps/windows/README.md

Zero external dependencies (Python 3.11+ standard library only).
Deterministic UTF-8 LF output and byte-identical PNGs across runs.
"""
from __future__ import annotations

import json
import os
import sys
import uuid
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from rfs_palette import (  # noqa: E402
    AUTHOR,
    BRAND_NAME,
    GALLERY_URL,
    REPO_URL,
    ROOT,
    VARIANT_ORDER,
    VARIANTS,
    hex_to_rgb,
)
from windows_landscape import wallpaper  # noqa: E402
from svg_previews import render_windows_preview, write_preview_pair  # noqa: E402

# ---------------------------------------------------------------------------
# Variant-specific Windows 11 DWM & Explorer AccentPalette specification
# 8 slots (Light3, Light2, Light1, Accent, Dark1, Dark2, Dark3, Complementary)
# ---------------------------------------------------------------------------

WINDOWS_ACCENT_SPECS: dict[str, dict] = {
    "cyclorama-dawn": {
        "colorization": "#F06E2B",  # ui["accent_vivid"]
        "palette": [
            "#FFD2B3",  # Light3
            "#FFB07A",  # Light2 (ui["accent_hover"])
            "#FF9254",  # Light1 (ui["accent"])
            "#F06E2B",  # Accent (ui["accent_vivid"])
            "#CC5016",  # Dark1  (ui["beacon_wash"])
            "#9E3B0C",  # Dark2  (ui["accent_fill_hover"])
            "#5C2006",  # Dark3
            "#74B8E8",  # Complementary (ui["secondary"])
        ],
    },
    "cyclorama-steel": {
        "colorization": "#1F547A",  # ui["accent_vivid"]
        "palette": [
            "#CDE7FA",  # Light3
            "#99CDF2",  # Light2 (ui["accent_hover"])
            "#74B8E8",  # Light1 (ui["accent"])
            "#1F547A",  # Accent (ui["accent_vivid"])
            "#18496B",  # Dark1  (ui["accent_fill"])
            "#123955",  # Dark2  (ui["accent_fill_hover"])
            "#0B2436",  # Dark3
            "#FF9254",  # Complementary (ui["secondary"])
        ],
    },
    "cyclorama-day": {
        "colorization": "#AD3D0A",  # ui["accent"]
        "palette": [
            "#F8C9B0",  # Light3
            "#F09B6E",  # Light2
            "#D45B24",  # Light1
            "#AD3D0A",  # Accent (ui["accent"])
            "#8B2F06",  # Dark1  (ui["accent_hover"])
            "#6A2304",  # Dark2
            "#471602",  # Dark3
            "#18496B",  # Complementary (ui["accent_fill"])
        ],
    },
}

def _generate_wallpaper_pair(vid: str, wp_dir: str) -> tuple[str, str]:
    os.makedirs(wp_dir, exist_ok=True)
    paths = []
    for suffix, width, height in (("1080p", 1920, 1080), ("4k", 3840, 2160)):
        path = os.path.join(wp_dir, f"{vid}-{suffix}.png")
        with open(path, "wb") as fh:
            fh.write(wallpaper(vid, width, height))
        paths.append(path)
    return paths[0], paths[1]


# ---------------------------------------------------------------------------
# Helpers for Windows .theme INI & PowerShell Installers
# ---------------------------------------------------------------------------

def _write_text(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def _write_json(path: str, payload: dict) -> None:
    _write_text(path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def _theme_guid(vid: str) -> str:
    return "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"{REPO_URL}/apps/windows/{vid}")).upper() + "}"


def _abgr_dword_hex(hx: str) -> str:
    r, g, b = hex_to_rgb(hx)
    return f"0xFF{b:02X}{g:02X}{r:02X}"


def _argb_dword_hex(hx: str, alpha: int = 0xC4) -> str:
    r, g, b = hex_to_rgb(hx)
    return f"0x{alpha:02X}{r:02X}{g:02X}{b:02X}"


def _accent_palette_ps_bytes(hex_slots: list[str]) -> str:
    """Format 8 hex colors as 32-byte Explorer AccentPalette (RR GG BB 00 x8)."""
    chunks = []
    for hx in hex_slots:
        r, g, b = hex_to_rgb(hx)
        chunks.append(f"0x{r:02X},0x{g:02X},0x{b:02X},0x00")
    return ", ".join(chunks)


def _build_theme_ini(v: dict) -> str:
    vid = v["id"]
    ui = v["ui"]
    spec = WINDOWS_ACCENT_SPECS[vid]
    r, g, b = hex_to_rgb(ui["bg"])
    mode_win = "Dark" if v["mode"] == "dark" else "Light"
    colorization = _argb_dword_hex(spec["colorization"], alpha=0xC4)
    guid = _theme_guid(vid)

    return (
        f"; {v['name']} ({v['lx']} {mode_win} · {v['accentRole']}) — Windows 11 Theme\n"
        f"; Brand: {BRAND_NAME} v{v['version']} | Author: {AUTHOR}\n"
        f"; Source: {REPO_URL}\n\n"
        f"[Theme]\n"
        f"DisplayName={v['name']}\n"
        f"ThemeId={guid}\n\n"
        f"[Control Panel\\Desktop]\n"
        f"Wallpaper=%LOCALAPPDATA%\\rfs-themes\\windows\\wallpapers\\{vid}-1080p.png\n"
        f"Pattern=\n"
        f"MultimonBackgrounds=0\n"
        f"PicturePosition=4\n\n"
        f"[Control Panel\\Colors]\n"
        f"Background={r} {g} {b}\n\n"
        f"[VisualStyles]\n"
        f"Path=%SystemRoot%\\resources\\themes\\Aero\\Aero.msstyles\n"
        f"ColorStyle=NormalColor\n"
        f"Size=NormalSize\n"
        f"AutoColorization=0\n"
        f"ColorizationColor={colorization}\n"
        f"VisualStyleVersion=10\n"
        f"SystemMode={mode_win}\n"
        f"AppMode={mode_win}\n\n"
        f"[MasterThemeSelector]\n"
        f"MTSM=RJSPBS\n\n"
        f"[boot]\n"
        f"SCRNSAVE.EXE=\n"
    )


def _build_installer_ps1(v: dict) -> str:
    vid = v["id"]
    ui = v["ui"]
    spec = WINDOWS_ACCENT_SPECS[vid]
    palette = spec["palette"]
    is_light = v["mode"] == "light"
    mode_win = "Light" if is_light else "Dark"
    light_val = 1 if is_light else 0
    bg_r, bg_g, bg_b = hex_to_rgb(ui["bg"])

    accent_hex = spec["colorization"]
    dark1_hex = palette[4]
    dwm_accent_abgr = _abgr_dword_hex(accent_hex)
    dwm_colorization = _argb_dword_hex(accent_hex, alpha=0xC4)
    start_color_abgr = _abgr_dword_hex(dark1_hex)
    palette_bytes = _accent_palette_ps_bytes(palette)
    theme_filename = f"{v['name']}.theme"

    return f"""#Requires -Version 5.1
<#
.SYNOPSIS
    Installs {v['name']} ({v['lx']} {mode_win} · {v['accentRole']}) on Windows 11.
.DESCRIPTION
    Backup-first installer for {BRAND_NAME} v{v['version']} ({AUTHOR}).
    Copies Oklab-calibrated 1080p & 4K wallpapers and native .theme files into
    %LOCALAPPDATA%\\rfs-themes\\windows and %LOCALAPPDATA%\\Microsoft\\Windows\\Themes,
    exports a one-time registry backup (backup-pre-rfs.reg), configures Personalize,
    DWM, Explorer AccentPalette (32 bytes), and applies the wallpaper and accents live.
.PARAMETER Resolution
    Wallpaper resolution: 'auto' (4k when any connected display exceeds 1920x1080 —
    such as 1440p, ultrawide, or 4K — else 1080p), '1080p', or '4k'.
.PARAMETER TintTaskbar
    When specified, enables accent tinting on Start and Taskbar (ColorPrevalence = 1).
    Defaults to off so the taskbar stays matte {mode_win.lower()}.
.EXAMPLE
    .\\install-{vid}.ps1 -WhatIf
.EXAMPLE
    .\\install-{vid}.ps1
.EXAMPLE
    .\\install-{vid}.ps1 -Resolution 4k -TintTaskbar
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [ValidateSet('auto', '1080p', '4k')]
    [string]$Resolution = 'auto',
    [switch]$TintTaskbar
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$VariantId      = '{vid}'
$ThemeName      = '{v["name"]}'
$ThemeFileName  = '{theme_filename}'
$ScriptDir      = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallRoot    = Join-Path $env:LOCALAPPDATA 'rfs-themes\\windows'
$WallpaperDest  = Join-Path $InstallRoot 'wallpapers'
$WinThemesDir   = Join-Path $env:LOCALAPPDATA 'Microsoft\\Windows\\Themes'
$BackupRegPath  = Join-Path $InstallRoot 'backup-pre-rfs.reg'

$sourceImage = if ($Resolution -eq 'auto') {{ '1080p', '4k' }} else {{ $Resolution }}
foreach ($size in $sourceImage) {{
    $image = Join-Path $ScriptDir "wallpapers\\$VariantId-$size.png"
    if (-not (Test-Path -LiteralPath $image -PathType Leaf)) {{
        throw "[x] Missing $image. Extract the full Windows ZIP and run this script in apps/windows."
    }}
}}
if (-not $PSCmdlet.ShouldProcess($env:USERNAME, "Install $ThemeName ($Resolution), save a color backup and change the desktop wallpaper and accents")) {{
    return
}}

if (-not ([System.Management.Automation.PSTypeName]'RfsThemes.NativeWin32').Type) {{
    Add-Type -Namespace 'RfsThemes' -Name 'NativeWin32' -MemberDefinition @'
        [System.Runtime.InteropServices.DllImport("user32.dll", SetLastError = true)]
        public static extern bool SetProcessDpiAwarenessContext(System.IntPtr value);

        [System.Runtime.InteropServices.DllImport("user32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode, SetLastError = true)]
        public static extern bool SystemParametersInfoW(uint uiAction, uint uiParam, string pvParam, uint fWinIni);

        [System.Runtime.InteropServices.DllImport("user32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode, SetLastError = true)]
        public static extern System.IntPtr SendMessageTimeoutW(
            System.IntPtr hWnd,
            uint Msg,
            System.UIntPtr wParam,
            string lParam,
            uint fuFlags,
            uint uTimeout,
            out System.UIntPtr lpdwResult
        );
'@
}}

# 1. Resolve target display resolution ('auto' -> 4k if any connected monitor exceeds 1920x1080)
if ($Resolution -eq 'auto') {{
    $screenWidth  = 0
    $screenHeight = 0
    # Query physical pixels via WMI video controllers (unaffected by DPI scaling)
    try {{
        $controllers = Get-CimInstance -ClassName Win32_VideoController -ErrorAction Stop |
            Where-Object {{ $_.CurrentHorizontalResolution -and $_.CurrentVerticalResolution }}
        foreach ($vc in $controllers) {{
            $screenWidth  = [Math]::Max($screenWidth,  [int]$vc.CurrentHorizontalResolution)
            $screenHeight = [Math]::Max($screenHeight, [int]$vc.CurrentVerticalResolution)
        }}
    }} catch {{}}
    # Enable Per-Monitor V2 DPI awareness (-4) and inspect ALL connected screens
    try {{
        $null = [RfsThemes.NativeWin32]::SetProcessDpiAwarenessContext([System.IntPtr](-4))
    }} catch {{}}
    try {{
        Add-Type -AssemblyName System.Windows.Forms -ErrorAction Stop
        foreach ($scr in [System.Windows.Forms.Screen]::AllScreens) {{
            $screenWidth  = [Math]::Max($screenWidth,  [int]$scr.Bounds.Width)
            $screenHeight = [Math]::Max($screenHeight, [int]$scr.Bounds.Height)
        }}
    }} catch {{}}
    if ($screenWidth -le 0) {{
        $screenWidth = 1920
    }}
    $Resolution = if ($screenWidth -gt 1920 -or $screenHeight -gt 1080) {{ '4k' }} else {{ '1080p' }}
}}

# 2. Copy wallpapers and native Windows 11 .theme files to permanent directories
New-Item -ItemType Directory -Path $WallpaperDest -Force | Out-Null
New-Item -ItemType Directory -Path $WinThemesDir -Force | Out-Null

$SourceWallpapers = Join-Path $ScriptDir 'wallpapers'
if (Test-Path -LiteralPath $SourceWallpapers) {{
    Get-ChildItem -LiteralPath $SourceWallpapers -Filter 'cyclorama-*.png' | ForEach-Object {{
        Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $WallpaperDest $_.Name) -Force
    }}
}}

$wpPath = Join-Path $WallpaperDest "$VariantId-$Resolution.png"
if (-not (Test-Path -LiteralPath $wpPath)) {{
    throw "Wallpaper not found at $wpPath. Run this script from apps/windows/."
}}

Get-ChildItem -LiteralPath $ScriptDir -Filter 'Cyclorama *.theme' | ForEach-Object {{
    $themeContent = [System.IO.File]::ReadAllText($_.FullName, [System.Text.Encoding]::UTF8)
    $themeContent = $themeContent -replace '-1080p\\.png', "-$Resolution.png"
    $destLocal = Join-Path $InstallRoot $_.Name
    $destWin   = Join-Path $WinThemesDir $_.Name
    [System.IO.File]::WriteAllText($destLocal, $themeContent, [System.Text.UTF8Encoding]::new($false))
    [System.IO.File]::WriteAllText($destWin, $themeContent, [System.Text.UTF8Encoding]::new($false))
}}

# 3. Export one-time registry backup before modifying any Windows personalization keys
if (-not (Test-Path -LiteralPath $BackupRegPath)) {{
    $keysToBackup = @(
        'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize',
        'HKCU\\Software\\Microsoft\\Windows\\DWM',
        'HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Accent',
        'HKCU\\Control Panel\\Desktop',
        'HKCU\\Control Panel\\Colors'
    )
    $mergedLines = New-Object System.Collections.Generic.List[string]
    $mergedLines.Add('Windows Registry Editor Version 5.00')
    $mergedLines.Add('')
    foreach ($regKey in $keysToBackup) {{
        $psRegPath = $regKey -replace '^HKCU\\\\', 'HKCU:\\'
        if (-not (Test-Path -LiteralPath $psRegPath)) {{
            continue
        }}
        $tmpFile = Join-Path $env:TEMP ("rfs-backup-" + [System.Guid]::NewGuid().ToString('N') + '.reg')
        $prevEap = $ErrorActionPreference
        try {{
            $ErrorActionPreference = 'Continue'
            & reg.exe export $regKey $tmpFile /y 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0 -and (Test-Path -LiteralPath $tmpFile)) {{
                $exported = Get-Content -LiteralPath $tmpFile -Encoding Unicode
                if (-not ($exported -match '^\\[HKEY_CURRENT_USER\\\\')) {{
                    throw "[x] Windows returned an empty backup for $regKey. Colors were not changed."
                }}
                foreach ($line in ($exported | Select-Object -Skip 1)) {{
                    $mergedLines.Add($line)
                }}
                $mergedLines.Add('')
            }} else {{
                throw "[x] Windows could not back up $regKey. Check folder permissions and try again."
            }}
        }} finally {{
            $ErrorActionPreference = $prevEap
            if (Test-Path -LiteralPath $tmpFile) {{
                Remove-Item -LiteralPath $tmpFile -Force -ErrorAction SilentlyContinue
            }}
        }}
    }}
    if ($mergedLines.Count -le 2) {{
        throw "[x] No Windows personalization settings could be backed up. Colors were not changed."
    }}
    Set-Content -LiteralPath $BackupRegPath -Value $mergedLines -Encoding Unicode
    Write-Host "[ok] Saved your original colors to $BackupRegPath"
}} elseif (-not (Select-String -LiteralPath $BackupRegPath -SimpleMatch '[HKEY_CURRENT_USER' -Quiet)) {{
    throw "[x] The existing backup at $BackupRegPath is incomplete. Preserve it elsewhere before retrying."
}}

function Set-RegistryValue {{
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)]$Value,
        [Parameter(Mandatory = $true)][string]$Type
    )
    if (-not (Test-Path -LiteralPath $Path)) {{
        New-Item -Path $Path -Force | Out-Null
    }}
    New-ItemProperty -Path $Path -Name $Name -Value $Value -PropertyType $Type -Force | Out-Null
}}

# 4. Personalize (Dark/Light mode, transparency, taskbar color prevalence)
$PersonalizeKey = 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize'
$TaskbarTintVal = if ($TintTaskbar.IsPresent) {{ 1 }} else {{ 0 }}
Set-RegistryValue -Path $PersonalizeKey -Name 'AppsUseLightTheme'    -Value {light_val} -Type DWord
Set-RegistryValue -Path $PersonalizeKey -Name 'SystemUsesLightTheme' -Value {light_val} -Type DWord
Set-RegistryValue -Path $PersonalizeKey -Name 'ColorPrevalence'      -Value $TaskbarTintVal -Type DWord
Set-RegistryValue -Path $PersonalizeKey -Name 'EnableTransparency'   -Value 1 -Type DWord

# 5. DWM Accent & Colorization ({accent_hex}: ABGR={dwm_accent_abgr}, ARGB={dwm_colorization})
$DwmKey = 'HKCU:\\Software\\Microsoft\\Windows\\DWM'
Set-RegistryValue -Path $DwmKey -Name 'AccentColor'           -Value {dwm_accent_abgr} -Type DWord
Set-RegistryValue -Path $DwmKey -Name 'ColorizationColor'     -Value {dwm_colorization} -Type DWord
Set-RegistryValue -Path $DwmKey -Name 'ColorizationAfterglow' -Value {dwm_colorization} -Type DWord
Set-RegistryValue -Path $DwmKey -Name 'ColorPrevalence'       -Value 0 -Type DWord

# 6. Explorer Accent Menu & 32-byte AccentPalette (8 slots x RR GG BB 00)
$AccentKey = 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Accent'
[byte[]]$AccentPalette = @(
    {palette_bytes}
)
Set-RegistryValue -Path $AccentKey -Name 'AccentColorMenu' -Value {dwm_accent_abgr} -Type DWord
Set-RegistryValue -Path $AccentKey -Name 'StartColorMenu'  -Value {start_color_abgr} -Type DWord
Set-RegistryValue -Path $AccentKey -Name 'AccentPalette'   -Value $AccentPalette -Type Binary

# 7. Desktop solid fallback background + wallpaper fit mode
$ColorsKey  = 'HKCU:\\Control Panel\\Colors'
$DesktopKey = 'HKCU:\\Control Panel\\Desktop'
Set-RegistryValue -Path $ColorsKey  -Name 'Background'     -Value '{bg_r} {bg_g} {bg_b}' -Type String
Set-RegistryValue -Path $DesktopKey -Name 'WallpaperStyle' -Value '10' -Type String
Set-RegistryValue -Path $DesktopKey -Name 'TileWallpaper'  -Value '0'  -Type String

# 8. Apply wallpaper live and broadcast WM_SETTINGCHANGE ("ImmersiveColorSet")
if (-not [RfsThemes.NativeWin32]::SystemParametersInfoW(0x0014, 0, $wpPath, 3)) {{
    throw "[x] Windows changed the colors but could not apply $wpPath. Select the wallpaper in Settings or restore $BackupRegPath."
}}
$broadcastResult = [System.UIntPtr]::Zero
$null = [RfsThemes.NativeWin32]::SendMessageTimeoutW(
    [System.IntPtr]0xFFFF,
    0x001A,
    [System.UIntPtr]::Zero,
    'ImmersiveColorSet',
    0x0002,
    5000,
    [ref]$broadcastResult
)

Write-Host "[ok] Installed $ThemeName ($Resolution, {mode_win} mode, TintTaskbar=$($TintTaskbar.IsPresent))"
Write-Host "[i]  Theme registered in Settings -> Personalization -> Themes ($ThemeFileName)"
Write-Host "[i]  To revert original Windows colors later, merge: $BackupRegPath"
"""


def _six_swatches(v: dict) -> list[dict[str, str]]:
    ui = v["ui"]
    spec = WINDOWS_ACCENT_SPECS[v["id"]]
    return [
        {"label": "Background", "hex": ui["bg"]},
        {"label": "Surface", "hex": ui["surface"]},
        {"label": "Accent", "hex": ui["accent"]},
        {"label": "Colorize", "hex": spec["colorization"]},
        {"label": "Dark1", "hex": spec["palette"][4]},
        {"label": "Secondary", "hex": ui["secondary"]},
    ]


def _render_readme(
    *,
    app_name: str,
    homepage: str,
    fmt: str,
    install_steps: list[str],
    files: list[dict[str, str]],
    summaries: dict[str, str],
) -> str:
    ver = VARIANTS["cyclorama-dawn"]["version"]
    lines = [
        f"# {BRAND_NAME} for {app_name}",
        "",
        f"Native Windows 11 `.theme` packs, alpine lake wallpapers in 1080p and 4K, "
        f"and backup-first PowerShell installers calibrated from [`brand/rfs.tokens.json`](../../brand/rfs.tokens.json) "
        f"(**{BRAND_NAME} v{ver}**) for **[{app_name}]({homepage})** (`{fmt}`).",
        "",
        "## Install",
        "",
    ]
    for idx, step in enumerate(install_steps, 1):
        lines.append(f"{idx}. {step}")

    lines += [
        "",
        "### Preview and install",
        "",
        "```powershell",
        "# Preview the changes without applying them",
        ".\\install-cyclorama-dawn.ps1 -WhatIf",
        "",
        "# Apply Dawn with automatic resolution selection",
        ".\\install-cyclorama-dawn.ps1",
        "",
        "# To use Steel instead, with 4K and a tinted taskbar",
        ".\\install-cyclorama-steel.ps1 -Resolution 4k -TintTaskbar",
        "```",
        "",
        "### Removing the theme",
        "",
        "1. Choose another theme in **Settings > Personalization > Themes**.",
        "2. To get back the exact colors and wallpaper from before the first run, double-click "
        "`%LOCALAPPDATA%\\rfs-themes\\windows\\backup-pre-rfs.reg`. The file holds every setting under "
        "`HKCU\\Control Panel\\Desktop` from that day, so others go back too, such as the screen saver. "
        "Sign out and in again to see them.",
        "3. Once the desktop looks right, delete the files the installer copied. The backup and any files "
        "of your own stay in these folders.",
        "",
        "```powershell",
        "$themes = \"$env:LOCALAPPDATA\\Microsoft\\Windows\\Themes\"",
        "$copies = \"$env:LOCALAPPDATA\\rfs-themes\\windows\"",
        *(f"Remove-Item -LiteralPath \"{folder}\\{VARIANTS[vid]['name']}.theme\""
          for folder in ("$themes", "$copies") for vid in VARIANT_ORDER),
        *(f"Remove-Item -LiteralPath \"$copies\\wallpapers\\{vid}-{size}.png\""
          for vid in VARIANT_ORDER for size in ("1080p", "4k")),
        "```",
        "",
        "4. When you no longer need the backup, delete it as well. The folders go too, unless they hold files of your own.",
        "",
        "```powershell",
        "$copies = \"$env:LOCALAPPDATA\\rfs-themes\\windows\"",
        "$backup = \"$copies\\backup-pre-rfs.reg\"",
        "if (Test-Path -LiteralPath $backup) { Remove-Item -LiteralPath $backup }",
        "foreach ($folder in \"$copies\\wallpapers\", $copies, \"$env:LOCALAPPDATA\\rfs-themes\") {",
        "    if ((Test-Path -LiteralPath $folder) -and -not (Get-ChildItem -LiteralPath $folder -Force)) {",
        "        Remove-Item -LiteralPath $folder",
        "    }",
        "}",
        "```",
        "",
        "## Included Files",
        "",
        "| Artifact | Path |",
        "|---|---|",
    ]
    prefix = "apps/windows/"
    for item in files:
        rel = item["path"][len(prefix):] if item["path"].startswith(prefix) else item["path"]
        href = quote(rel, safe="/")
        lines.append(f"| {item['label']} | [`{rel}`]({href}) |")

    lines += [
        "",
        "## Variants",
        "",
        "| Variant | Lighting Cue | Mode | Colorization (`ARGB`) | DWM Accent (`ABGR`) | Background | Wallpapers |",
        "|---|---|---|---|---|---|---|",
    ]
    for vid in VARIANT_ORDER:
        v = VARIANTS[vid]
        ui = v["ui"]
        spec = WINDOWS_ACCENT_SPECS[vid]
        c_argb = _argb_dword_hex(spec["colorization"], 0xC4)
        a_abgr = _abgr_dword_hex(spec["colorization"])
        wp_links = (
            f"[1080p](wallpapers/{vid}-1080p.png) · "
            f"[4K](wallpapers/{vid}-4k.png)"
        )
        lines.append(
            f"| **{v['name']}** | `{v['lx']}` | `{v['mode']}` | `{c_argb}` | `{a_abgr}` | `{ui['bg']}` | {wp_links} |"
        )

    lines += [
        "",
        "## 8-Slot Windows 11 `AccentPalette`",
        "",
        "| Variant | Light3 | Light2 | Light1 | Accent | Dark1 | Dark2 | Dark3 | Complementary |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for vid in VARIANT_ORDER:
        v = VARIANTS[vid]
        slots = " | ".join(f"`{hx}`" for hx in WINDOWS_ACCENT_SPECS[vid]["palette"])
        lines.append(f"| **{v['name']}** | {slots} |")

    lines += ["", "## Previews", ""]
    for idx, vid in enumerate(VARIANT_ORDER, 1):
        v = VARIANTS[vid]
        lines += [
            f"### {idx}. {v['name']} (`{v['lx']} · {v['accentRole']}`)",
            "",
            summaries[vid],
            "",
            f"![{v['name']} Windows 11 desktop preview](previews/{vid}.svg)",
            "",
        ]

    lines += [
        "## Regenerating",
        "",
        "```sh",
        "python tools/build_windows.py",
        "```",
        "",
        f"Browse all ports in the [{BRAND_NAME} Theme Gallery]({GALLERY_URL}) or on [GitHub]({REPO_URL}).",
        "",
    ]
    return "\n".join(lines)


def build() -> dict:
    slug = "windows"
    app_name = "Windows 11"
    category = "Browsers & Desktop"
    homepage = "https://www.microsoft.com/windows/"
    fmt = "Windows 11 .theme + Wallpapers + .ps1"
    install = "Extract the ZIP, open apps/windows in PowerShell and run the script for your theme"
    install_steps = [
        "For just the picture, open the wallpapers folder and choose the 1080p or 4K image. Use **Set as desktop background**.",
        "For the full theme, open PowerShell in `apps/windows/`. Preview the change with `.\\install-cyclorama-dawn.ps1 -WhatIf`. Substitute `steel` or `day` for the other themes.",
        "Run the same command without `-WhatIf` to change the wallpaper and Windows colors. The first run saves your original color settings in `%LOCALAPPDATA%\\rfs-themes\\windows\\backup-pre-rfs.reg`.",
        "Switch themes in **Settings > Personalization > Themes**. Use `-Resolution 4k` to force 4K or `-TintTaskbar` to color Start and the taskbar.",
    ]

    app_dir = os.path.join(ROOT, "apps", slug)
    wp_dir = os.path.join(app_dir, "wallpapers")
    ver = VARIANTS["cyclorama-dawn"]["version"]

    theme_texts: dict[str, str] = {}
    files: list[dict[str, str]] = []

    for vid in VARIANT_ORDER:
        v = VARIANTS[vid]
        spec = WINDOWS_ACCENT_SPECS[vid]

        # A. Oklab 1080p + 4K wallpapers
        _generate_wallpaper_pair(vid, wp_dir)
        preview = os.path.join(ROOT, "docs", "assets", "previews", "windows")
        os.makedirs(preview, exist_ok=True)
        with open(os.path.join(preview, f"{vid}-wallpaper.png"), "wb") as fh:
            fh.write(wallpaper(vid, 960, 540))

        # B. Native Windows 11 .theme file
        ini_text = _build_theme_ini(v)
        theme_texts[vid] = ini_text
        _write_text(os.path.join(app_dir, f"{v['name']}.theme"), ini_text)

        # C. Backup-first PowerShell installer
        ps1_text = _build_installer_ps1(v)
        _write_text(os.path.join(app_dir, f"install-{vid}.ps1"), ps1_text)

        # D. Desktop SVG preview pair (apps/ + docs/)
        svg = render_windows_preview(
            app_name,
            slug,
            v,
            accent_palette=spec["palette"],
            colorization_hex=spec["colorization"],
        )
        write_preview_pair(slug, vid, svg)

    for vid in VARIANT_ORDER:
        v = VARIANTS[vid]
        files.append({"label": f"{v['name']} Theme ({v['name']}.theme)", "path": f"apps/{slug}/{v['name']}.theme"})
    for vid in VARIANT_ORDER:
        v = VARIANTS[vid]
        files.append({"label": f"{v['name']} Installer (install-{vid}.ps1)", "path": f"apps/{slug}/install-{vid}.ps1"})
    for vid in VARIANT_ORDER:
        v = VARIANTS[vid]
        files.append({"label": f"{v['name']} Wallpaper 1080p", "path": f"apps/{slug}/wallpapers/{vid}-1080p.png"})
        files.append({"label": f"{v['name']} Wallpaper 4K", "path": f"apps/{slug}/wallpapers/{vid}-4k.png"})

    summaries = {
        "cyclorama-dawn": "An orange sunrise over an alpine lake with dark windows and Beacon Orange highlights.",
        "cyclorama-steel": "Cool blue light on the same ridges with a dark desktop and Steel highlights.",
        "cyclorama-day": "Pale sky, light windows and a warm orange sun above the lake.",
    }

    themes_json = {
        "app": app_name,
        "slug": slug,
        "category": category,
        "homepage": homepage,
        "format": fmt,
        "install": install,
        "installSteps": install_steps,
        "author": AUTHOR,
        "brandVersion": ver,
        "primaryFile": "apps/windows/Cyclorama Dawn.theme",
        "files": files,
        "themes": [
            {
                "id": vid,
                "name": VARIANTS[vid]["name"],
                "lx": VARIANTS[vid]["lx"],
                "mode": VARIANTS[vid]["mode"],
                "accentRole": VARIANTS[vid]["accentRole"],
                "tagline": summaries[vid],
                "preview": f"apps/{slug}/previews/{vid}.svg",
                "file": f"apps/{slug}/{VARIANTS[vid]['name']}.theme",
                "copyLang": "ini",
                "copyLabel": f"Copy {VARIANTS[vid]['name']} Windows 11 .theme",
                "copySnippet": theme_texts[vid].rstrip("\n"),
                "swatches": _six_swatches(VARIANTS[vid]),
            }
            for vid in VARIANT_ORDER
        ],
    }
    _write_json(os.path.join(app_dir, "themes.json"), themes_json)

    readme = _render_readme(
        app_name=app_name,
        homepage=homepage,
        fmt=fmt,
        install_steps=install_steps,
        files=files,
        summaries=summaries,
    )
    _write_text(os.path.join(app_dir, "README.md"), readme)

    print("[ok] built apps/windows/ (3 .theme, 3 .ps1, 6 Oklab PNG wallpapers, 3 SVG preview pairs)")
    return {
        "slug": slug,
        "name": app_name,
        "category": category,
        "homepage": homepage,
        "format": fmt,
        "install": install,
        "variants": [
            {
                "id": vid,
                "name": VARIANTS[vid]["name"],
                "lx": VARIANTS[vid]["lx"],
                "mode": VARIANTS[vid]["mode"],
                "accentRole": VARIANTS[vid]["accentRole"],
                "summary": summaries[vid],
                "preview": f"apps/{slug}/previews/{vid}.svg",
            }
            for vid in VARIANT_ORDER
        ],
        "path": f"apps/{slug}",
        "data": f"apps/{slug}/themes.json",
    }


if __name__ == "__main__":
    build()
