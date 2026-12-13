"""Draw the gallery's three theme cards over the shared Afterglow landscape."""
import importlib.util
import os
from pathlib import Path

from rfs_palette import VARIANTS, VARIANT_ORDER

ROOT = Path(__file__).resolve().parents[1]
BRAND = Path(os.environ.get("RFS_BRAND_DIR", ROOT.parent / "rfs-brand"))
ASSETS = ROOT / "docs" / "assets"


def palette(cover, index):
    variant = VARIANTS[VARIANT_ORDER[index]]
    ui = variant["ui"]
    x = (49, 184, 319)[index]
    y = (303, 284, 303)[index]
    angle = (-9, 0, 9)[index]
    colors = [ui["accent"], ui["secondary"], ui["magenta"] if index == 1 else ui["signal"]]
    label = cover.text_el("mono-semibold", variant["short"], 14, 32, 19, ui["text"])
    chips = "".join(
        f'<rect x="{14 + n * 42}" y="47" width="37" height="36" rx="4" fill="{val}"/>'
        for n, val in enumerate(colors)
    )
    return (
        f'<g transform="translate({x} {y}) rotate({angle} 74 48)">'
        '<rect y="6" width="149" height="98" rx="11" fill="#040912" opacity=".35"/>'
        f'<rect width="149" height="98" rx="11" fill="{ui["surface"]}" stroke="{ui["border_strong"]}"/>'
        f'{label}{chips}</g>'
    )


def main():
    spec = importlib.util.spec_from_file_location("cover", BRAND / "tools" / "make-cover.py")
    cover = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cover)
    cards = "".join(palette(cover, i) for i in (0, 2, 1))
    for mode in ("dark", "light"):
        art = "cover-art-light.svg" if mode == "light" else "cover-art.svg"
        source = (BRAND / "docs" / "assets" / art).read_text(encoding="utf-8")
        dest = ASSETS / f"palettes-{mode}.svg"
        dest.write_text(source.rstrip() + "\n" + cards + "\n", encoding="utf-8", newline="\n")
        print(f"[ok] Wrote {dest.name}")


if __name__ == "__main__":
    main()
