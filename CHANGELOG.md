# Changelog

Each release publishes `rfs-themes-vX.Y.Z.zip` (all application ports, canonical tokens, documentation, and builders) alongside `SHA256SUMS.txt`.

## 1.3.4 (2026-12-28)

- The MIT license now covers everything here: the themes for every app, the wallpapers and the other artwork, not only the tools. The site's fonts keep their own license, and the RFS name and logo are not covered. Every app ZIP has the new text. Colors, settings and installation steps stay the same.
- GitHub now signs the complete ZIP. `gh attestation verify <file> --repo Real-Fruit-Snacks/rfs-themes` checks a download.

## 1.3.3 (2026-12-26)

- White terminal text is readable in the Day theme: `#646D7B` reaches 4.87:1 on the light ground, where the old `#E3E8EE` had 1.15:1. In return, programs that print plain white on a red, green or blue ground are now hard to read in Day (between 1.1:1 and 1.9:1, before 4.8:1 or more), and black on white drops to 3.6:1. Bright white stays `#FFFFFF`. It keeps 5.9:1 or more on colored grounds and is still faint on the light ground itself.
- The Windows and Notepad++ guides explain how to remove the themes. Their commands delete only the files that the installers copied.

## 1.3.2 (2026-12-25)

- Preview the Notepad++ and PowerShell ISE installers with `-WhatIf` before they change anything. The Notepad++ installers no longer leave half a settings file behind when they are interrupted.
- The gallery opens sooner, with a smaller first picture and only the app list. A preview shows that it is loading. If it can't load, it says so and you can try again.
- The license names the bundled fonts, also in the copy in every app ZIP. Colors, settings and installation steps stay the same.

## 1.3.1 (2026-12-20)

- Keep page controls, previews and download buttons in place when changing apps or palettes. The gallery also fits narrow screens with enlarged text.
- Use the updated Afterglow flock on the gallery and README covers. The Windows wallpapers retain their original illustrated landscapes.
- Update the offline gallery in the complete ZIP. All 56 app ZIPs now reference RFS Brand 3.3.2, including the version shown in T3 Code previews. The colors, settings, installer behavior and installation steps stay the same.

## 1.3.0 (2026-12-19)

- Bring the 56 app packs to RFS 3.3. Selections, search results and changes preserve syntax contrast. Improve the visibility of marked commits, exit messages and terminal colors.
- Compare Dawn, Steel and Day against matching alpine scenes. The Windows preview now shows each included wallpaper with the desktop hidden.
- Keep keyboard focus visible when paging through the gallery, returning from a preview or reading long settings snippets. Quick theme changes finish on the last choice.
- Recognize the gallery by its three swatches. The README includes still covers for readers who prefer reduced motion.

## 1.2.2 (2026-12-13)

- Keep the gallery, theme ZIP and PrivacyNotes SVG buttons readable in Windows contrast themes. The 56 theme packs and all 30 sidebar icons are unchanged.

## 1.2.1 (2026-12-13)

- Redraw the ten PrivacyNotes sidebar icons for Dawn, Steel and Day. Existing theme codes and file paths stay the same.
- Compare each icon at sidebar size in all three themes, save an individual SVG or share a link to the selected design.
- Check the gallery, guide, preview artwork and ZIP against the same source drawings during verification.

## 1.2.0 (2026-12-13)

- Download an individual app ZIP from the gallery. Each ZIP includes all three themes, the install guide and any companion files.
- Search and compare the 168 previews on a phone or desktop. Copy a color, share a preview link or save a settings snippet separately.
- Refresh the gallery, preview illustrations, PrivacyNotes symbols and shared design tokens for RFS v3.1.0.
- Add alpine lake wallpapers for Windows 11 in 1080p and 4K, with warm Dawn, cool Steel and light Day versions.
- Preview a Windows theme installation with `-WhatIf`. Installation now stops if Windows cannot back up existing colors.
- Keep generated theme files identical on Windows and Linux.

## 1.1.0 (2026-12-05)

Doubled the application catalog from 28 to **56 application ports (168 verified Cyclorama Dawn variants)** across **6 categories**, adding bespoke `660×390` SVG preview renderers and full schema/contrast verification for every new format.

- **Editors & IDEs (+4 -> 12):** Added Classic Vim (`colors/cyclorama-*.vim` with `termguicolors` + 256-color fallback), Helix Editor (`.toml`), Sublime Text (`.sublime-color-scheme`), and GNU Emacs (`deftheme` `.el`).
- **Terminals (+5 -> 13):** Added iTerm2 (sRGB `.itermcolors` plist), KDE Konsole (`.colorscheme` INI with Normal/Faint/Intense bands), Warp (`.yaml`), PuTTY (`.reg` `Colour0`..`Colour21`), and MobaXterm (`MobaXterm.ini` `[Colors]`).
- **CLI & TUI (+9 -> 14):** Added `tmux` (`.tmux`), Zellij (`v0.41+` 14-component `.kdl`), `btop++` (42-key `.theme`), `lazygit` (`gui.theme` `.yml`), Yazi (`v25+` `theme.toml`), `eza` (`theme.yml` + `LS_COLORS` `.sh`/`.ps1`), `lsd` (`colors.yaml`), `k9s` (YAML skins), and `glow`/Glamour (JSON styles with embedded Chroma syntax).
- **Notes & Writing (+1 -> 3):** Added Logseq (`custom.css` `--ls-*` + CodeMirror rules) and updated `docs/PORTS.md` to reflect all 10 PrivacyNotes logo icon options.
- **Browsers & Desktop (+7 -> 12):** Added Firefox (Gecko WebExtension `manifest.json`), Vivaldi (Theme JSON export), Thunderbird (WebExtension `manifest.json`), Spicetify/Spotify (`color.ini`), Rofi (`.rasi`), Waybar (GTK `@define-color` CSS), and YASB Reborn (Windows 11 `styles.css`).
- **Security & Analysis (+2 -> 2):** Added Ghidra 10.3+/11+ (`.theme` FlatLaf + Listing/Decompiler properties) and Wireshark (20-rule 16-bit RGB `colorfilters` profiles with AA contrast verified on all 60 rules).

## 1.0.2 (2026-12-04)

Refined the PrivacyNotes `RFS` monogram to master optical proportions with Dawn/Steel/Day differentiation and expanded the PrivacyNotes custom logo icon library from 4 to **10 options (30 self-contained SVGs)**.

- **Master `RFS` & `PN` Monograms (`apps/privacynotes/icons/{monogram,pn-monogram}/`):** Upgraded `monogram` to the master `rfs-brand` `RFS` glyph proportions (`x: 9.82..54.18`) with distinct Dawn (`Steel → Beacon`), Steel (reversed `Beacon → Steel` + Steel-forward wash), and Day (`Alabaster Light`) floor washes and horizon rule bars, and added a matching `pn-monogram` (`PN`) stencil option.
- **Six New `[dwg] rfs-06` PrivacyNotes Product Icons (`apps/privacynotes/icons/`):** Added `vault-book`, `folder-vault`, `key-frame`, `pen-nib`, `cipher-eye` (with SVG mask knockout over the floor wash), and `pn-monogram` alongside `monogram`, `page-lock`, `stencil-lock`, and `shield-note`.
- **Gallery & Verification (`tools/build-privacynotes.py`, `tools/build_all.py`, `docs/assets/catalog.json`, `apps/privacynotes/README.md`):** Registered all 10 icon packs in the web gallery catalog and verified all 30 SVGs via `tools/verify-themes.py`.

## 1.0.1 (2026-12-04)

Upgraded the PrivacyNotes custom logo icons to match the `rfs-brand` `[dwg] rfs-06` Product Icon standard with distinct Dawn, Steel, and Day chromatic hierarchy.

- **PrivacyNotes Logo Icons (`apps/privacynotes/icons/`, `tools/build-privacynotes.py`, `apps/privacynotes/README.md`):** Kept `monogram` as the unmodified parent `RFS` mark (`[dwg] rfs-01`), upgraded `page-lock` and `stencil-lock`, and replaced `spotlight` with `shield-note` on the bar-free `64×64 rx 14` Cyclorama rising-wash tile chassis (`44×44u` centered slot, square/miter silkscreen strokes, distinct Beacon-first Dawn, Steel-first Steel, and Alabaster Day palettes).
- **Catalog & Verification (`tools/build_all.py`, `tools/verify-themes.py`, `docs/assets/catalog.json`):** Updated the gallery download entry and verifier to cover the `shield-note` icon set across all three variants.

## 1.0.0 (2026-12-04)

First official release of **rfs-themes**: **28 application ports** and **84 verified Cyclorama Dawn variants** (`Cyclorama Dawn` LX 263 dark with Beacon Orange focus, `Cyclorama Steel` LX 263 dark with Steel Blue focus, and `Cyclorama Day` LX 512 light), built deterministically from [`rfs-brand`](https://github.com/Real-Fruit-Snacks/rfs-brand) (`v2.3.2`, `brand/rfs.tokens.json`) with zero external Python dependencies and automated WCAG AA contrast checks.

- **Editors & IDEs (8):** VS Code, Neovim, Zed, JetBrains IDEs, Notepad++ (XML + backup-first Dark Mode `.ps1` appliers), Python IDLE, Windows PowerShell ISE (`.StorableColorTheme.ps1xml` + `.ps1` installers), and T3 Code (v1 JSON + CSS themes with 61 official color roles).
- **Terminals & Consoles (8):** Windows Terminal (with PSReadLine 2.0-safe `.ps1` scripts), WezTerm, Alacritty, Ghostty, Kitty, Git Bash / Mintty + native Git CLI `.gitconfig`, QTerminal / QTermWidget6, and Windows Console Host (`HKCU\Console` `.reg` + restore defaults).
- **CLI & TUI (5):** Starship, Oh My Posh v3, `bat`, `delta`, and `fzf` (`.sh` + `.ps1`).
- **Notes & Writing (2):** PrivacyNotes (`pn1:` theme codes passing 17/17 WCAG checks + 4 brand logo icon options) and Obsidian (`theme.css` + snippets).
- **Browsers & Desktop (5):** Windows 11 (`.theme` packs, Oklab-calibrated 1080p & 4K PNG wallpapers with multi-monitor auto-selection, and backup-first `.ps1` installers), Chromium MV3 browser themes, Discord (Vencord / BetterDiscord), qBittorrent (palettes + Qt QSS), and Flow Launcher (WPF XAML).
- **Interactive Theme Gallery & Verification (`docs/`, `tools/`):** Self-hosted GitHub Pages showcase with live previews, category filtering, snippet copy, and direct config downloads across desktop, tablet, and mobile in LX 263 Dark and LX 512 Light modes, verified by `tools/build_all.py` and `tools/verify-themes.py`.
