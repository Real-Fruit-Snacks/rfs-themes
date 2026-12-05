# Changelog

Each release publishes `rfs-themes-vX.Y.Z.zip` (all 28 application ports, canonical tokens, documentation, and builders) alongside `SHA256SUMS.txt`.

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
