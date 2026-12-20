"""Draw the three bound palette cards over the shared Afterglow landscape."""
import importlib.util
import os
from pathlib import Path

from rfs_palette import VARIANTS, VARIANT_ORDER

ROOT = Path(__file__).resolve().parents[1]
BRAND = Path(os.environ.get("RFS_BRAND_DIR", ROOT.parent / "rfs-brand"))
ASSETS = ROOT / "docs" / "assets"


def steel_landscape(ui):
    """Cut a ridge and a reflected sunrise into the blue sample strip."""
    return f"""
    <g transform="translate(-45 -232)">
      <path d="M0 0H90V179H0Z" fill="{ui['accent_vivid']}"/>
      <path d="M0 0H90V123H0Z" fill="{ui['accent_hover']}"/>
      <path d="M0 5H90V46L0 104Z" fill="{ui['accent']}"/>
      <path d="M1 19L33 18L37 20ZM59 34L88 33L82 35ZM9 40L3 42H38Z" fill="#F5FAFE"/>
      <circle cx="49" cy="60" r="26" fill="{ui['warning']}"/>
      <path d="M23 60H75Q72 86 49 86Q25 86 23 60Z" fill="{ui['secondary_vivid']}"/>
      <path d="M23 60H75M23 64H75M25 69H73M27 75H71" fill="none" stroke="#FFDA8B" stroke-width="2"/>
      <path d="M0 82L16 58L39 88L46 79L55 88L82 49L90 61V115H0Z" fill="{ui['accent_vivid']}"/>
      <path d="M6 78L16 58L39 88L26 81L23 73L21 78L16 68ZM55 88L82 49L90 61V74L81 57L78 68L75 66Z"
            fill="{ui['text']}"/>
      <path d="M0 65L12 88L17 80L40 108H47L63 88L67 92L90 62V121H0Z" fill="{ui['accent_fill_hover']}"/>
      <path d="M0 101L27 107L53 106L90 101V179H0Z" fill="{ui['accent_fill']}"/>
      <path d="M0 87L23 110L38 115L19 118L0 120ZM90 73L69 103L54 114L77 116L90 113Z"
            fill="{ui['bg']}"/>
      <path d="M31 107H61L46 111L55 112L36 114L54 117L28 118L48 120L40 123L59 120L53 118
               L64 116L51 115L57 113L49 111L63 109Z" fill="{ui['warning']}"/>
      <path d="M14 123L37 122L20 125ZM54 125L83 123L74 126ZM6 129L49 130L22 131Z"
            fill="{ui['accent_hover']}"/>
      <path d="M39 124H53L37 127ZM29 132L61 129L45 133L53 135L25 136L46 134Z" fill="{ui['secondary']}"/>
      <path d="M0 109L10 114L16 137L26 142L48 151L75 132L90 125V179H0Z" fill="{ui['steel_wash']}"/>
      <path d="M0 143L5 131L7 135L11 114L17 139L20 131L24 151L30 142L36 158L52 165
               L63 144L69 149L76 123L80 139L86 114L90 135V179H0Z" fill="{ui['bg']}"/>
      <path d="M0 0H90L0 9Z" fill="#FFF" opacity=".22"/>
    </g>"""


def hardware():
    """A brushed nickel binding with a countersunk brass screw."""
    return """
    <defs>
      <linearGradient id="folio-edge" x2=".86" y2=".42">
        <stop stop-color="#DFEFFF"/><stop offset=".3" stop-color="#618DAF"/>
        <stop offset=".46" stop-color="#2F597B"/><stop offset=".83" stop-color="#EDF8FF"/>
        <stop offset="1" stop-color="#B58358"/>
      </linearGradient>
      <linearGradient id="folio-pin" x2=".68" y2="1">
        <stop stop-color="#A65C2B"/><stop offset=".35" stop-color="#FFF1A9"/>
        <stop offset=".8" stop-color="#FFAA43"/><stop offset="1" stop-color="#A43B0A"/>
      </linearGradient>
      <radialGradient id="folio-shade">
        <stop stop-color="#020814" stop-opacity=".84"/>
        <stop offset="1" stop-color="#020814" stop-opacity="0"/>
      </radialGradient>
      <path id="folio-star" d="M0-15Q1-1 12 0Q1 1 0 15Q-1 1-12 0Q-1-1 0-15Z" fill="#FFFCE7"/>
      <path id="folio-tab" d="M-55-273Q-55-286-42-286H42Q55-286 55-273V16L27 44H-27L-55 16Z"/>
      <g id="folio-binding">
        <circle r="25" cy="2" fill="#020611"/>
        <circle r="23" fill="url(#folio-edge)"/>
        <circle r="19" fill="#112D46"/>
        <circle r="15" fill="url(#folio-pin)"/>
        <path d="M-8 7L8-7" stroke="#603719" stroke-width="4"/>
        <path d="M-6 9L10-5" stroke="#FFE1AC" stroke-width="1.4"/>
        <use href="#folio-star" x="15" y="-16" class="folio-spark"/>
      </g>
    </defs>
    <style>
    @media (prefers-reduced-motion:no-preference){
      .folio-dawn{animation:folio-left 1460ms cubic-bezier(.18,.84,.26,1) 110ms backwards}
      .folio-day{animation:folio-right 1530ms cubic-bezier(.18,.84,.26,1) 240ms backwards}
      .folio-spark{animation:folio-polish 2550ms ease-in-out 400ms backwards}
      @keyframes folio-left{from{transform:rotate(36deg)}}
      @keyframes folio-right{from{transform:rotate(-36deg)}}
      @keyframes folio-polish{0%,57%{opacity:0}42%,100%{opacity:1}}
    }
    </style>
    <ellipse cx="259" cy="396" rx="155" ry="20" fill="url(#folio-shade)"/>"""


def palette(cover, index):
    """Paint each leaf with the same colour values used to build the theme files."""
    variant = VARIANTS[VARIANT_ORDER[index]]
    ui, name = variant["ui"], variant["short"]
    angle = (-36, 0, 36)[index]
    samples = (
        ("warning", "accent", "accent_vivid", "accent_fill", "fault"),
        (),  # Steel shows its colours in the central landscape.
        ("magenta", "secondary", "cyan", "signal", "warning"),
    )[index]
    label = cover.text_el("mono-semibold", name, 0, -247, 23, ui["text"], anchor="middle")
    out = [
        f'<g transform="rotate({angle})"><g class="folio-{name.lower()}">',
        '<use href="#folio-tab" y="15" fill="#030B1B" stroke="#061324" stroke-width="4" opacity=".62"/>',
        '<use href="#folio-tab" y="10" fill="#244460" stroke="#061324" stroke-width="3"/>',
        '<use href="#folio-tab" y="6" fill="#C6DEF0" stroke="#102840" stroke-width="2"/>',
        '<use href="#folio-tab" fill="url(#folio-edge)" stroke="#0B1F35" stroke-width="3"/>',
        f'<path fill="{ui["surface"]}" d="M-51-273Q-51-282-42-282H42Q51-282 51-273V14L25 40H-25L-51 14Z"/>',
        f'<path fill="{ui["accent"]}" d="M-38-272H38V-268H-38Z"/>',
        label,
    ]
    if index == 1:
        out.append(steel_landscape(ui))
    for i, token in enumerate(samples):
        y = -232 + i * 36
        out.extend([
            f'<rect x="-45" y="{y}" width="90" height="35" fill="{ui[token]}"/>',
            f'<path d="M-45 {y}h90l-90 5Z" fill="#FFF" opacity=".14"/>',
            f'<path d="M-45 {y + 34}h90l-90-3Z" fill="#0C1521" opacity=".12"/>',
        ])
    out.extend([
        f'<path d="M-45-52H45V-46H-45Z" fill="{ui["accent"]}"/>',
        f'<path d="M-40 6V-32H-3L13-14H40V5L18 28H-21Z" fill="{ui["raised"]}"/>',
        f'<path d="M-39 13L-23 29H-9M39 13L23 29H9" stroke="{ui["accent"]}" stroke-width="2" fill="none"/>',
        '</g></g>',
    ])
    return "\n".join(out)


def main():
    spec = importlib.util.spec_from_file_location("cover", BRAND / "tools" / "make-cover.py")
    cover = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cover)
    cards = "\n".join([
        hardware(), '<g transform="translate(256 342)">',
        *(palette(cover, i) for i in (0, 2, 1)),
        '<use href="#folio-binding"/></g>',
    ])
    for mode in ("dark", "light"):
        art = "cover-art-light.svg" if mode == "light" else "cover-art.svg"
        source = (BRAND / "docs" / "assets" / art).read_text(encoding="utf-8")
        # Keep the birds clear of the Day card in both crops.
        if source.count('<g class="birds"') != 1:
            raise ValueError(f"Expected one flock in {art}. Check the matching RFS Brand checkout.")
        source = source.replace('<g class="birds"', '<g class="birds" transform="translate(-70 -81)"')
        dest = ASSETS / f"palettes-{mode}.svg"
        dest.write_text(source.rstrip() + "\n" + cards + "\n", encoding="utf-8", newline="\n")
        print(f"[ok] Wrote {dest.name}")


if __name__ == "__main__":
    main()
