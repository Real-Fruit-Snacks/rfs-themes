# rfs-themes

Cyclorama Dawn themes and ports for everyday apps

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-dark.svg">
  <img alt="rfs-themes: Cyclorama Dawn themes and ports for everyday apps" src="docs/assets/cover-light.svg" width="100%">
</picture>

```sh
git clone https://github.com/Real-Fruit-Snacks/rfs-themes.git
cd rfs-themes && python tools/build_all.py && python tools/verify-themes.py
```

- **56 apps · 168 verified variants:** Editors & IDEs (12), Terminals (13), CLI & TUI (14), Notes & Writing (3), Browsers & Desktop (12), and Security & Analysis (2) — including Windows 11, VS Code, Neovim, Zed, JetBrains, Firefox, tmux, btop++, Yazi, Ghidra, Wireshark, and PrivacyNotes.
- **Three standard variants:** **Cyclorama Dawn** (`LX 263` dark, Beacon Orange `#FF9254` focus), **Cyclorama Steel** (`LX 263` dark, Steel Blue `#74B8E8` focus), and **Cyclorama Day** (`LX 512` light, `#F5F7F9`).
- **Calibrated & verified:** Built deterministically from [`rfs-brand`](https://github.com/Real-Fruit-Snacks/rfs-brand) (`v2.3.2`) with zero external Python dependencies and automated WCAG AA contrast checks.
- **Interactive gallery:** Preview, filter, copy snippets, or download native configs directly in your browser.

## Documentation

- [Interactive Theme Gallery](https://real-fruit-snacks.github.io/rfs-themes/)
- [All 56 Application Ports & Install Matrix](docs/PORTS.md)
- [Changelog](CHANGELOG.md)
- [Contributor & Automation Contract](AGENTS.md)

## License

MIT
