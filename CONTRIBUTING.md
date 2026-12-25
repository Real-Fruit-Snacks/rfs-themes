# Contributing to RFS Themes

Each app has a folder under `apps/` with its settings, three previews, a README and a `themes.json` record. The [installation directory](docs/PORTS.md) links to all 56 folders.

## Change a theme

Keep the web selection ink and fill paired. Editors that preserve syntax colors use the separate editor highlights in <code>brand/rfs-editor.json</code>. The checks composite the actual exported layers over normal lines, active lines and diffs before measuring contrast.

1. Locate the app in `CATEGORY_SPEC` in `tools/build_all.py`. Find its generator under `tools/`. Most app files, guides and previews are generated, so make the change at the source.
2. Use the roles in `tools/rfs_palette.py`. The shared color source is [rfs.tokens.json](brand/rfs.tokens.json). Check all three variants against their actual backgrounds.
3. Keep installation steps specific. Explain how to preserve existing settings. Where a theme needs several files, list them in the app record so the ZIP contains all of them.
4. Update the directory for new ports. Check the affected app with a disposable profile before submitting.

## Rebuild and verify

Run these commands from the repository root with Python 3.11 or newer. The theme generators use only the standard library.

```sh
python tools/build_all.py
python tools/verify-themes.py
python -m http.server 8080 --bind 127.0.0.1 --directory docs
```

While you work on one app, check only its files, previews and download. Run the full check before submitting.

```sh
python tools/verify-themes.py --app vscode
```

Open the local site in a browser. Search for your app, switch among Dawn, Steel and Day, download the ZIP and compare it with the files in the app folder. Check keyboard navigation, narrow screens, site themes and reduced motion. Verify the copied snippet separately from the full package.

For gallery changes, try all seven pages with and without a filter. Check a search with one result, a search with no matches and Clear filters. Previous and Next should stay in place for pointer users. Keyboard paging should focus the first matching card. At 320 px and 200% text, compare the dialog for VS Code, Discord and Windows. Switch between Desktop and Wallpaper, try the PrivacyNotes icons and confirm that the shared controls stay put.

After changing how previews open in `docs/app.js`, run the browser tests. They cover slow and failed connections.

```sh
python -m pip install -r tools/requirements.txt
python -m playwright install chromium
python tools/test_gallery.py
```

Run the build a second time. The output should be identical. The gallery and each standalone package need their own copy of the previews. Keep these copies in sync with the generator. Files use UTF-8 and LF line endings.

The PrivacyNotes builder reads the hand-maintained themes in [themes.json](apps/privacynotes/themes.json). When updating the shared tokens, check its three sidebar palettes and contrast results before updating its `brandVersion` to match.

The Windows gallery preview and both wallpaper sizes use the same drawing in `tools/windows_landscape.py`. To preview an installation without changing Windows, run a script from `apps/windows/` with `-WhatIf`. The Notepad++ and PowerShell ISE scripts accept it too. After changing any installer, preview all of them on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File tools/test-installers.ps1
```

Add `-App notepad-plus-plus` to check one folder. The Notepad++ scripts also run for real in a temporary profile.

## Package a release

Add the version to the top of the changelog and push a matching `vX.Y.Z` tag. The release workflow builds `rfs-themes-vX.Y.Z.zip` and `SHA256SUMS.txt` from that commit, rebuilds and verifies the themes from the extracted ZIP and keeps both files with the run. Download them, then publish the release by hand.

```sh
gh run download <run-id> --dir dist
gh release create vX.Y.Z dist/*/* --verify-tag --title "RFS Themes vX.Y.Z" --notes-file notes.md
```

## Shared artwork

The optional cover build uses [rfs-brand](https://github.com/Real-Fruit-Snacks/rfs-brand) v3.3.2 and its graphics dependencies in a sibling checkout. These commands prepare the artwork and export the README images and social preview.

```sh
python tools/cover.py
python ../rfs-brand/tools/make-cover.py docs/assets/cover.toml
```

Keep the light and dark SVG covers, their still PNGs and the dark social image. The light social preview and intermediate palette drawings are local working files.

The gallery pairs each palette with a 1920 × 1080 WebP still from the [Afterglow collection](https://github.com/Real-Fruit-Snacks/rfs-brand/blob/main/docs/LANDSCAPES.md). These generated stills illustrate the palettes. Most screens load the 1280 px copy of each still. Export it again at WebP quality 85 when a still changes. The Windows pack includes the separate illustrated wallpapers shown in its preview.

The three swatches in docs/icon.svg identify the gallery. Rebuild the browser icon family with the v3.3 generator.

~~~sh
python ../rfs-brand/tools/make-app-icon.py --svg docs/icon.svg --out docs --favicon-pngs
~~~
