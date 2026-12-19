# Theme installation guide

[Open the gallery](https://real-fruit-snacks.github.io/rfs-themes/) to compare the three themes and download a ZIP for your app. Extract the ZIP first, then follow the link for your app below. Keep the folders together. For settings stored in a shared file, back up your current settings and merge the new values.

The 56 apps use the [same source palette](../brand/rfs.tokens.json). There are 168 theme variants in total.

## Three Standard Variants

| Variant | Lighting Cue | Mode | Role |
|---|---|---|---|
| **Cyclorama Dawn** | `LX 263` | Dark (`#050507`) | Beacon Orange (`#FF9254`) primary focus, Steel Blue (`#74B8E8`) secondary |
| **Cyclorama Steel** | `LX 263` | Dark (`#050507`) | Steel Blue (`#74B8E8`) primary focus, Beacon Orange (`#FF9254`) secondary |
| **Cyclorama Day** | `LX 512` | Light (`#F5F7F9`) | Alabaster Day light workspace, burnt Beacon (`#AD3D0A`) & Steel (`#164669`) |

## Editors & IDEs (12)

| App | Format | Install Summary | Port |
|---|---|---|---|
| **VS Code** | VS Code JSON Theme Extension | Copy `apps/vscode/` into `~/.vscode/extensions/rfs-cyclorama-dawn` and pick Color Theme (also works in Cursor, Windsurf, VSCodium) | [`apps/vscode/`](../apps/vscode/) |
| **Neovim** | Lua Colorscheme Plugin | Add `apps/neovim/` to your plugin manager and run `:colorscheme cyclorama-dawn` | [`apps/neovim/`](../apps/neovim/) |
| **Zed** | Zed JSON Theme (v0.2.0) | Copy `themes/cyclorama.json` into `~/.config/zed/themes/` and select a variant | [`apps/zed/`](../apps/zed/) |
| **JetBrains IDEs** | IntelliJ `.icls` + `.theme.json` | Import `.icls` under Settings → Editor → Color Scheme or load UI theme plugin | [`apps/jetbrains/`](../apps/jetbrains/) |
| [**Notepad++**](https://notepad-plus-plus.org/) | Notepad++ XML + Dark Mode `.ps1` | Run `apply-cyclorama-dawn.ps1` (copies XMLs + sets Custom Dark Mode) or copy `*.xml` to `%APPDATA%\Notepad++\themes\` | [`apps/notepad-plus-plus/`](../apps/notepad-plus-plus/) |
| [**Python IDLE**](https://docs.python.org/3/library/idle.html) | IDLE `config-highlight.cfg` | Append `apps/python-idle/config-highlight.cfg` to `~/.idlerc/config-highlight.cfg` and pick in Options → Configure IDLE → Highlights | [`apps/python-idle/`](../apps/python-idle/) |
| [**Windows PowerShell ISE**](https://learn.microsoft.com/en-us/powershell/scripting/windows-powershell/ise/introducing-the-windows-powershell-ise) | `.StorableColorTheme.ps1xml` | Run `install-cyclorama-dawn.ps1` in Windows PowerShell 5.1 or import `.StorableColorTheme.ps1xml` via Tools → Options → Manage Themes | [`apps/powershell-ise/`](../apps/powershell-ise/) |
| [**T3 Code**](https://github.com/pingdotgg/t3code) | T3 Code Theme JSON + CSS (v1) | Run `t3 theme set apps/t3code/cyclorama-dawn.json` or Settings → Themes → Import theme | [`apps/t3code/`](../apps/t3code/) |
| [**Vim**](https://www.vim.org/) | Vimscript `colors/*.vim` | Copy `colors/cyclorama-*.vim` to `~/.vim/colors/` and run `:colorscheme cyclorama-dawn` | [`apps/vim/`](../apps/vim/) |
| [**Helix**](https://helix-editor.com/) | Helix TOML Theme | Copy `cyclorama-*.toml` to `~/.config/helix/themes/` and set `theme = "cyclorama-dawn"` | [`apps/helix/`](../apps/helix/) |
| [**Sublime Text**](https://www.sublimetext.com/) | `.sublime-color-scheme` JSON | Copy `*.sublime-color-scheme` to `Packages/User/` and pick via `UI: Select Color Scheme` | [`apps/sublime-text/`](../apps/sublime-text/) |
| [**GNU Emacs**](https://www.gnu.org/software/emacs/) | Emacs Lisp `deftheme` (`.el`) | Add `apps/emacs/` to `custom-theme-load-path` and run `(load-theme 'cyclorama-dawn t)` | [`apps/emacs/`](../apps/emacs/) |

## Terminals (13)

| App | Format | Install Summary | Port |
|---|---|---|---|
| **Windows Terminal** | JSON Schemes + PSReadLine `.ps1` | Paste scheme into `settings.json` `"schemes"` array + dot-source PSReadLine `.ps1` | [`apps/windows-terminal/`](../apps/windows-terminal/) |
| **WezTerm** | TOML Color Scheme + Lua Snippet | Copy `.toml` into `~/.config/wezterm/colors/` and set `config.color_scheme` | [`apps/wezterm/`](../apps/wezterm/) |
| **Alacritty** | TOML Theme (`v0.13+`) | Import `cyclorama-*.toml` via `general.import` in `alacritty.toml` | [`apps/alacritty/`](../apps/alacritty/) |
| **Ghostty** | Ghostty `key = value` Theme | Copy theme file to `~/.config/ghostty/themes/` and set `theme = cyclorama-dawn` | [`apps/ghostty/`](../apps/ghostty/) |
| **Kitty** | Kitty `.conf` Theme | Include `cyclorama-*.conf` in `kitty.conf` or run `kitty +kitten themes` | [`apps/kitty/`](../apps/kitty/) |
| [**Git Bash (Mintty)**](https://gitforwindows.org/) | Mintty `.minttyrc` + Git `.gitconfig` | Copy `.minttyrc` to `~/.mintty/themes/` + include `git-colors-*.gitconfig` in `~/.gitconfig` | [`apps/git-bash/`](../apps/git-bash/) |
| [**QTerminal**](https://github.com/lxqt/qterminal) | QTermWidget `.colorscheme` INI | Copy `.colorscheme` into `~/.local/share/qtermwidget6/color-schemes/` and select in Preferences | [`apps/qterminal/`](../apps/qterminal/) |
| [**Windows Console**](https://learn.microsoft.com/en-us/windows/console/) | Windows Registry `.reg` (`HKCU\Console`) | Double-click `cyclorama-dawn.reg` (or run `reg import`) and open a new `cmd.exe` window | [`apps/windows-console/`](../apps/windows-console/) |
| [**iTerm2**](https://iterm2.com/) | iTerm2 `.itermcolors` Plist | Settings → Profiles → Colors → Color Presets → Import `.itermcolors` | [`apps/iterm2/`](../apps/iterm2/) |
| [**KDE Konsole**](https://konsole.kde.org/) | Konsole `.colorscheme` INI | Copy `*.colorscheme` to `~/.local/share/konsole/` and select under Edit Profile → Appearance | [`apps/konsole/`](../apps/konsole/) |
| [**Warp**](https://www.warp.dev/) | Warp YAML Theme | Copy `cyclorama_*.yaml` into `~/.warp/themes/` (or `%APPDATA%\warp\Warp\data\themes\`) | [`apps/warp/`](../apps/warp/) |
| [**PuTTY**](https://www.putty.org/) | Windows Registry `.reg` | Double-click `cyclorama-dawn.reg` (or `reg import`) and load the saved session in PuTTY | [`apps/putty/`](../apps/putty/) |
| [**MobaXterm**](https://mobaxterm.mobatek.net/) | `MobaXterm.ini` `[Colors]` | Close MobaXterm and replace the `[Colors]` section in `MobaXterm.ini` | [`apps/mobaxterm/`](../apps/mobaxterm/) |

## CLI & TUI (14)

| App | Format | Install Summary | Port |
|---|---|---|---|
| **Starship** | Starship `.toml` Palette | Copy `cyclorama-dawn.toml` to `~/.config/starship.toml` or include `palettes.toml` | [`apps/starship/`](../apps/starship/) |
| **Oh My Posh** | Oh My Posh `.omp.json` | Pass `--config apps/oh-my-posh/cyclorama-dawn.omp.json` to `oh-my-posh init` | [`apps/oh-my-posh/`](../apps/oh-my-posh/) |
| **bat** | TextMate `.tmTheme` XML | Copy `.tmTheme` files into `$(bat --config-dir)/themes` and run `bat cache --build` | [`apps/bat/`](../apps/bat/) |
| **git-delta** | Git Config `[delta]` Feature | Include `cyclorama-*.gitconfig` in `~/.gitconfig` and enable `features` | [`apps/delta/`](../apps/delta/) |
| **fzf** | Shell / PowerShell `FZF_DEFAULT_OPTS` | Source `cyclorama-dawn.sh` (Bash/Zsh) or `cyclorama-dawn.ps1` (PowerShell) | [`apps/fzf/`](../apps/fzf/) |
| [**tmux**](https://github.com/tmux/tmux) | tmux `.conf` Theme | Source `apps/tmux/cyclorama-dawn.tmux` from `~/.tmux.conf` and reload | [`apps/tmux/`](../apps/tmux/) |
| [**Zellij**](https://zellij.dev/) | Zellij KDL Theme (`v0.41+`) | Copy `cyclorama.kdl` to `~/.config/zellij/themes/` and set `theme "cyclorama-dawn"` | [`apps/zellij/`](../apps/zellij/) |
| [**btop++**](https://github.com/aristocratos/btop) | btop `.theme` | Copy `cyclorama_*.theme` to `~/.config/btop/themes/` and select in Options | [`apps/btop/`](../apps/btop/) |
| [**lazygit**](https://github.com/jesseduffield/lazygit) | lazygit `config.yml` | Merge `gui.theme` into `~/.config/lazygit/config.yml` or `%LOCALAPPDATA%\lazygit\config.yml` | [`apps/lazygit/`](../apps/lazygit/) |
| [**Yazi**](https://yazi-rs.github.io/) | Yazi `theme.toml` (`v25+`) | Copy `cyclorama-dawn/theme.toml` to `~/.config/yazi/theme.toml` | [`apps/yazi/`](../apps/yazi/) |
| [**eza + LS_COLORS**](https://github.com/eza-community/eza) | eza `theme.yml` + `LS_COLORS` | Copy `cyclorama-dawn/theme.yml` to `~/.config/eza/theme.yml` or source `ls-colors-*.sh`/`.ps1` | [`apps/eza/`](../apps/eza/) |
| [**lsd**](https://github.com/lsd-rs/lsd) | lsd `colors.yaml` | Copy `colors.yaml` to `~/.config/lsd/colors.yaml` and set `color.theme: custom` | [`apps/lsd/`](../apps/lsd/) |
| [**k9s**](https://k9scli.io/) | k9s YAML Skin | Copy `cyclorama-*.yaml` to `~/.config/k9s/skins/` and set `k9s.ui.skin: cyclorama-dawn` | [`apps/k9s/`](../apps/k9s/) |
| [**glow (Glamour)**](https://github.com/charmbracelet/glow) | Glamour JSON Style | Run `glow -s apps/glow/cyclorama-dawn.json README.md` or set `style` in `glow.yml` | [`apps/glow/`](../apps/glow/) |

## Notes & Writing (3)

| App | Format | Install Summary | Port |
|---|---|---|---|
| **PrivacyNotes** | `pn1:` theme code and sidebar icons | Settings → Design → Paste theme code. [Choose an SVG](https://real-fruit-snacks.github.io/rfs-themes/#app=privacynotes&variant=cyclorama-dawn&icon=monogram) and upload it under **Logo** in the theme editor. | [`apps/privacynotes/`](../apps/privacynotes/) |
| **Obsidian** | Obsidian Theme (`manifest.json` + `theme.css`) | Copy into `.obsidian/themes/Cyclorama Dawn/` or enable CSS snippets | [`apps/obsidian/`](../apps/obsidian/) |
| [**Logseq**](https://logseq.com/) | Logseq `custom.css` | Copy `cyclorama-dawn.css` into `<your-graph>/logseq/custom.css` | [`apps/logseq/`](../apps/logseq/) |

## Browsers & Desktop (12)

| App | Format | Install Summary | Port |
|---|---|---|---|
| **Windows 11** | `.theme` + Alpine wallpapers + `.ps1` | Preview with `install-cyclorama-dawn.ps1 -WhatIf` before applying a theme | [`apps/windows/`](../apps/windows/) |
| **Brave / Chrome / Edge** | Chromium MV3 Browser Theme | Extensions → Developer mode → Load unpacked variant folder | [`apps/chromium/`](../apps/chromium/) |
| [**Firefox**](https://www.mozilla.org/firefox/) | Firefox WebExtension Theme | Zip `cyclorama-dawn/` as `.xpi` or load `manifest.json` via `about:debugging` (works in LibreWolf & Waterfox) | [`apps/firefox/`](../apps/firefox/) |
| [**Vivaldi**](https://vivaldi.com/) | Vivaldi Theme JSON | Zip `cyclorama-dawn.json` as `settings.json` and import in Settings → Themes → Open Theme | [`apps/vivaldi/`](../apps/vivaldi/) |
| [**Thunderbird**](https://www.thunderbird.net/) | Thunderbird WebExtension Theme | Zip `cyclorama-dawn/` as `.xpi` and install via Add-ons and Themes → Install Add-on From File | [`apps/thunderbird/`](../apps/thunderbird/) |
| **Discord (Vencord / BetterDiscord)** | `.theme.css` Client Theme | Drop `cyclorama-*.theme.css` into your Vencord / BetterDiscord `themes/` folder | [`apps/discord/`](../apps/discord/) |
| [**Spicetify (Spotify)**](https://spicetify.app/) | Spicetify `color.ini` | Copy `Cyclorama/color.ini` to Spicetify `Themes/` and run `spicetify config color_scheme Dawn` | [`apps/spicetify/`](../apps/spicetify/) |
| **qBittorrent** | QSS Stylesheet + `config.json` | qBittorrent 5.x: Behavior → Use custom UI theme → pick `config.json` (`FolderThemeSource`) | [`apps/qbittorrent/`](../apps/qbittorrent/) |
| **Flow Launcher** | WPF XAML ResourceDictionary | Copy `Cyclorama *.xaml` into `%APPDATA%\FlowLauncher\Themes\` | [`apps/flow-launcher/`](../apps/flow-launcher/) |
| [**Rofi**](https://github.com/davatorium/rofi) | Rofi `.rasi` Theme | Copy `cyclorama-*.rasi` to `~/.config/rofi/themes/` and import via `@theme` | [`apps/rofi/`](../apps/rofi/) |
| [**Waybar**](https://github.com/Alexays/Waybar) | Waybar GTK CSS | Copy `cyclorama-dawn.css` to `~/.config/waybar/style.css` and reload Waybar | [`apps/waybar/`](../apps/waybar/) |
| [**YASB Reborn**](https://github.com/amnweb/yasb) | YASB `styles.css` (Windows 11) | Copy `cyclorama-dawn.css` to `%USERPROFILE%\.config\yasb\styles.css` (hot-reloads live) | [`apps/yasb/`](../apps/yasb/) |

## Security & Analysis (2)

| App | Format | Install Summary | Port |
|---|---|---|---|
| [**Ghidra**](https://ghidra-sre.org/) | Ghidra `.theme` Properties | `Edit → Theme → Import` `Cyclorama_Dawn.theme` (Ghidra 10.3+ / 11+) | [`apps/ghidra/`](../apps/ghidra/) |
| [**Wireshark**](https://www.wireshark.org/) | Wireshark `colorfilters` Profile | Copy `Cyclorama Dawn/` folder into Wireshark `profiles/` directory and switch profile | [`apps/wireshark/`](../apps/wireshark/) |

## Repository Layout

| Path | What it holds |
|---|---|
| `apps/<slug>/` | Self-contained theme port for each application (`themes.json`, native configs/codes, `previews/`, `README.md`) |
| `apps/manifest.json` | Machine-readable registry of all 56 supported apps and 168 variants |
| `brand/rfs.tokens.json` | Canonical Cyclorama Dawn tokens synced from `rfs-brand` `v3.3.0` |
| `brand/rfs-editor.json` | Editor highlights, cursors and diff borders from the [v3.3 manual](https://real-fruit-snacks.github.io/rfs-brand/#editor-colors) |
| `tools/` | Zero-dependency Python palette engine, SVG preview renderers, 13 builders, master orchestrator, and CI validator |
| `docs/` | Interactive Cyclorama Dawn 56-app theme gallery published via GitHub Pages (`docs/assets/catalog.json`) |

## Build & Verify Locally

```sh
python tools/build_all.py
python tools/verify-themes.py
```
