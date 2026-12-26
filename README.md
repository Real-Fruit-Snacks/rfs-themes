# rfs-themes

Dark and light themes for 56 editors, terminals and apps

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: light)" srcset="docs/assets/cover-light.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/cover-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-light.svg">
  <img src="docs/assets/cover-dark.svg" width="100%" alt="RFS Themes. Dawn and Day color samples fan out from a miniature lake scene drawn in the Steel palette.">
</picture>

[Browse the gallery](https://real-fruit-snacks.github.io/rfs-themes/) · [Install guides](docs/PORTS.md) · [Release notes](CHANGELOG.md)

## Install a theme

1. In the gallery, press `/` to search by app or file format. Compare **Dawn**, **Steel** and **Day**.
2. Download the app ZIP, extract it and open the README inside `apps/<app>/`.
3. Back up any settings you intend to change. Follow the steps for your app.

For the whole collection, download the [complete release ZIP](https://github.com/Real-Fruit-Snacks/rfs-themes/releases/latest). From 1.3.4 on, `gh attestation verify <file> --repo Real-Fruit-Snacks/rfs-themes` shows that the ZIP was built here.
Each folder in [apps](apps/) contains all three themes and its own instructions.
To browse offline, run `python -m http.server 8000 --bind 127.0.0.1 --directory docs` from the extracted folder and open `http://127.0.0.1:8000/`.

## Choose a palette

| Theme | Background | Highlights |
| --- | --- | --- |
| Dawn | Dark | Beacon Orange |
| Steel | Dark | Steel Blue |
| Day | Light | Deep orange and steel |

- Preview the same colors in [VS Code](apps/vscode/), [Neovim](apps/neovim/) and [Windows Terminal](apps/windows-terminal/).
- Copy settings snippets or individual color values directly from the gallery.
- Compare [ten PrivacyNotes sidebar icons](https://real-fruit-snacks.github.io/rfs-themes/#app=privacynotes&variant=cyclorama-dawn&icon=monogram) and save an SVG for your theme.
- Check [selections, searches and diffs](https://real-fruit-snacks.github.io/rfs-brand/#editor-colors) or use the [source colors](brand/rfs.tokens.json) in your own tools.

## Build locally

The theme generators use Python 3.11 or newer and its standard library.

```sh
python tools/build_all.py
python tools/verify-themes.py
```

See [Contributing](CONTRIBUTING.md) for local previews and checks.

## License

[MIT](LICENSE) for the themes, tools and artwork. The site's fonts use the [SIL Open Font License](docs/assets/fonts/OFL.txt). The RFS name and logo are not covered.
