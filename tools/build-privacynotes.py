#!/usr/bin/env python3
"""Generate and validate PrivacyNotes pn1: theme codes, SVG workspace previews and logo icons.

Implements PrivacyNotes' exact themeCode.ts resolution and 17-check WCAG contrast
validator using only the Python standard library (zero external dependencies).
Builds the product icons for the custom sidebar slot.

Usage:
    python tools/build-privacynotes.py
"""
from html import escape
import json
import os
import re
import sys

import rfs_palette as pal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
APP_DIR = os.path.join(ROOT, "apps", "privacynotes")
THEMES_JSON = os.path.join(APP_DIR, "themes.json")
CODES_TXT = os.path.join(APP_DIR, "codes.txt")
PREVIEW_DIR = os.path.join(APP_DIR, "previews")
DOCS_PREVIEW_DIR = os.path.join(ROOT, "docs", "assets", "previews", "privacynotes")
ICON_DIR = os.path.join(APP_DIR, "icons")

SEED_KEYS = ("background", "sidebar", "border", "text", "muted", "accent")
MORE_KEYS = (
    "list", "paper", "well", "soft", "hover",
    "fill", "fillhover", "danger", "warning", "success", "label",
)

BLACK = "#000000"
WHITE = "#FFFFFF"
AIM = 4.6

STATUS = {
    "light": {"danger": "#C10007", "warning": "#973C00", "success": "#006045"},
    "dark": {"danger": "#FF6467", "warning": "#FFB900", "success": "#00D492"},
}
PRO = {"light": "#B45309", "dark": "#F5C518"}
LABEL_INKS = {
    "light": ["#5A6168", "#BA1C1C", "#A43F08", "#8D5200", "#206D2F", "#096878", "#1661A7", "#653AE6", "#B52356"],
    "dark": ["#8E969D", "#EA7171", "#F46D24", "#F08C00", "#33AA49", "#0FA4BC", "#469AE7", "#A085F0", "#E36F98"],
}
TINT_RGB = ["#868E96", "#FF6B6B", "#FF922B", "#FACC15", "#40C057", "#12B886", "#339AF0", "#9775FA", "#F06595"]
TINT_ALPHA = {
    "light": [0.12] * 9,
    "dark": [0.1, 0.1, 0.1, 0.08, 0.1, 0.1, 0.1, 0.1, 0.1],
}


def rgb_of(h: str):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def hex_of(rgb):
    return "#" + "".join(f"{max(0, min(255, int(v + 0.5))):02X}" for v in rgb)


def mix(a: str, b: str, t: float) -> str:
    x, y = rgb_of(a), rgb_of(b)
    return hex_of([x[i] * (1.0 - t) + y[i] * t for i in range(3)])


def channel(v: int) -> float:
    s = v / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def luminance(h: str) -> float:
    r, g, b = rgb_of(h)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a: str, b: str) -> float:
    x, y = luminance(a), luminance(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def worst_on(fg: str, bgs) -> float:
    return min(contrast(fg, bg) for bg in bgs)


def walk(start: str, toward: str, ok) -> str:
    for i in range(101):
        c = mix(start, toward, i / 100.0)
        if ok(c):
            return c
    return toward


def serialize_pn1(theme: dict, author: str) -> str:
    seeds = ",".join(theme["seeds"][k][1:].upper() for k in SEED_KEYS)
    ov = theme.get("overrides", {})
    pairs = [f"{k}={ov[k][1:].upper()}" for k in MORE_KEYS if k in ov]
    if author:
        pairs.append(f"by={author}")
    more = ",".join(pairs)
    return f"pn1:{theme['name']}:{seeds}" + (f":{more}" if more else "")


def grounds(theme: dict, mode: str, lst: str, well: str) -> dict:
    s = theme["seeds"]
    paper = theme.get("overrides", {}).get("paper", s["background"])
    tinted = [s["background"]] if paper == s["background"] else [s["background"], paper]
    level = 0.2 if mode == "dark" else 0.15
    surfaces = [s["sidebar"], lst, s["background"], well] + ([] if paper == s["background"] else [paper])
    return {
        "surfaces": surfaces,
        "selectedRow": mix(s["sidebar"], s["accent"], level),
        "accentTints": [mix(p, s["accent"], level) for p in [s["sidebar"], lst] + tinted],
        "tints": [
            mix(ground, TINT_RGB[i], TINT_ALPHA[mode][i])
            for ground in tinted
            for i in range(len(TINT_RGB))
        ],
    }


def resolve_theme(theme: dict) -> dict:
    s = theme["seeds"]
    o = theme.get("overrides", {})
    mode = "dark" if luminance(s["background"]) < luminance(s["text"]) else "light"
    dark = mode == "dark"
    away = WHITE if dark else BLACK

    sug_list = mix(s["sidebar"], s["background"], 0.5)
    apart = lambda c: contrast(c, s["background"]) >= 1.15
    if dark:
        sug_well = walk(s["background"], BLACK, apart) if contrast(BLACK, s["background"]) >= 1.15 else walk(s["background"], s["text"], apart)
    else:
        sug_well = walk(s["background"], s["text"], apart)
    lst = o.get("list", sug_list)
    well = o.get("well", sug_well)
    g = grounds(theme, mode, lst, well)
    passes = lambda c: worst_on(c, g["surfaces"]) >= AIM

    sug_soft = walk(
        mix(s["text"], s["muted"], 0.5),
        s["text"],
        lambda c: passes(c) and contrast(c, g["selectedRow"]) >= AIM and (dark or worst_on(c, g["tints"]) >= AIM),
    )
    sug_hover = walk(
        mix(s["accent"], s["text"], 0.25),
        s["text"],
        lambda c: passes(c) and worst_on(c, g["accentTints"]) >= AIM,
    )
    sug_fill = walk(s["accent"], BLACK, lambda c: contrast(WHITE, c) >= AIM)
    fill = o.get("fill", sug_fill)
    sug_fillhover = mix(fill, BLACK, 0.14)
    sug_label = walk(s["accent"], s["text"], lambda c: worst_on(c, g["surfaces"]) >= 3.2)

    status = lambda k: walk(STATUS[mode][k], away, passes)
    suggested = {
        "list": sug_list, "paper": s["background"], "well": sug_well,
        "soft": sug_soft, "hover": sug_hover, "fill": sug_fill,
        "fillhover": sug_fillhover,
        "danger": status("danger"), "warning": status("warning"), "success": status("success"),
        "label": sug_label,
    }
    val = lambda k: o.get(k, suggested[k])
    return {
        "mode": mode,
        "label": o.get("label", sug_label),
        "paper": o.get("paper", s["background"]),
        "colors": {
            "surface-0": s["sidebar"], "surface-1": lst, "surface-2": s["background"],
            "track": well, "divider": s["border"],
            "text": s["text"], "text-soft": val("soft"), "text-muted": s["muted"],
            "accent": s["accent"], "accent-hover": val("hover"),
            "accent-fill": fill, "accent-fill-hover": val("fillhover"),
            "danger": val("danger"), "warning": val("warning"), "success": val("success"),
        },
    }


def check_theme(theme: dict) -> list:
    r = resolve_theme(theme)
    c = r["colors"]
    dark = r["mode"] == "dark"
    g = grounds(theme, r["mode"], c["surface-1"], c["track"])
    side = lambda h: luminance(h) < luminance(c["text"])
    same_side = side(theme["seeds"]["sidebar"]) == side(theme["seeds"]["background"])

    def txt(cid, fg, bgs=None):
        ratio = worst_on(fg, g["surfaces"] if bgs is None else bgs)
        return (cid, ratio, 4.5, ratio >= 4.5)

    def on_white(cid, bg):
        ratio = contrast(WHITE, bg)
        return (cid, ratio, 4.5, ratio >= 4.5)

    body = c["text"] if dark else c["text-soft"]
    note_ratio = worst_on(body, g["tints"])
    dates_pass = worst_on(c["text-muted"], g["tints"]) >= 3.0
    ink_ratio = min(worst_on(ink, g["surfaces"]) for ink in LABEL_INKS[r["mode"]])
    pro_ratio = worst_on(PRO[r["mode"]], g["surfaces"])
    label_ratio = min(worst_on(r["label"], g["surfaces"]), contrast(c["accent"], g["selectedRow"]))

    return [
        ("sides", None, 0.0, same_side),
        txt("text", c["text"]),
        txt("soft", c["text-soft"]),
        txt("muted", c["text-muted"]),
        txt("accent", c["accent"]),
        txt("hover", c["accent-hover"]),
        txt("accent-tint", c["accent-hover"], g["accentTints"]),
        txt("selected", c["text-soft"], [g["selectedRow"]]),
        on_white("fill", c["accent-fill"]),
        on_white("fill-hover", c["accent-fill-hover"]),
        txt("danger", c["danger"]),
        txt("warning", c["warning"]),
        txt("success", c["success"]),
        ("tinted-notes", note_ratio, 4.5, note_ratio >= 4.5 and dates_pass),
        ("labels", ink_ratio, 3.0, ink_ratio >= 3.0),
        ("label", label_ratio, 3.0, label_ratio >= 3.0),
        ("pro", pro_ratio, 3.0, pro_ratio >= 3.0),
    ]


def render_preview_svg(theme: dict, resolved: dict) -> str:
    """Render a crisp 3-pane PrivacyNotes workspace preview SVG (zero traffic lights)."""
    c = resolved["colors"]
    dark = resolved["mode"] == "dark"
    sidebar = c["surface-0"]
    note_list = c["surface-1"]
    bg = c["surface-2"]
    paper = resolved["paper"]
    well = c["track"]
    border = c["divider"]
    ink = c["text"]
    soft = c["text-soft"]
    mute = c["text-muted"]
    accent = c["accent"]
    fill = c["accent-fill"]
    label = resolved["label"]
    danger = c["danger"]
    warning = c["warning"]
    success = c["success"]
    level = 0.20 if dark else 0.15
    sel_side = mix(sidebar, accent, level)
    sel_list = mix(note_list, accent, level)
    name = escape(theme["name"])
    lx = escape(theme["lx"])
    mode_lbl = "DARK" if dark else "LIGHT"
    swatches = [
        ("BG", bg), ("SIDE", sidebar), ("LIST", note_list), ("WELL", well),
        ("ACCENT", accent), ("FILL", fill), ("LABEL", label),
        ("OK", success), ("WARN", warning), ("ERR", danger),
    ]
    sw_svg = []
    sw_w = 56
    for idx, (lbl, hx) in enumerate(swatches):
        sx = 18 + idx * (sw_w + 6.4)
        sw_svg.append(
            f'<rect x="{sx:.1f}" y="357" width="{sw_w}" height="10" rx="2.5" fill="{hx}" stroke="{border}" stroke-width="0.8"/>'
            f'<text x="{sx + sw_w / 2:.1f}" y="378" text-anchor="middle" fill="{mute}" '
            f'font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="600">{lbl}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 390" width="660" height="390" role="img" aria-label="PrivacyNotes {name} ({lx} {mode_lbl}) workspace preview">
  <defs>
    <clipPath id="frame-clip"><rect x="1" y="1" width="658" height="388" rx="11"/></clipPath>
  </defs>
  <g clip-path="url(#frame-clip)">
    <rect width="660" height="390" fill="{bg}"/>
    <rect width="660" height="36" fill="{sidebar}"/>
    <g transform="translate(14 4) scale(.4375)">{icon_art(theme, "monogram")}</g>
    <g font-family="system-ui,sans-serif" font-weight="650" font-size="13">
      <text x="52" y="23" fill="{ink}">PrivacyNotes</text>
      <text x="646" y="23" text-anchor="end" fill="{accent}">{name}</text>
    </g>

    <!-- Pane 1: Sidebar (x=0..154) -->
    <rect x="0" y="36" width="154" height="310" fill="{sidebar}"/>
    <line x1="154" y1="36" x2="154" y2="346" stroke="{border}" stroke-width="1"/>

    <!-- Sidebar search well -->
    <rect x="12" y="48" width="130" height="24" rx="5" fill="{well}" stroke="{border}" stroke-width="1"/>
    <text x="22" y="63.5" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">Search     Ctrl+K</text>

    <!-- Sidebar folders -->
    <text x="14" y="92" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700" letter-spacing="0.8">FOLDERS</text>
    <rect x="10" y="100" width="134" height="26" rx="5" fill="{sel_side}"/>
    <rect x="10" y="104" width="3" height="18" rx="1.5" fill="{accent}"/>
    <rect x="20" y="109" width="8" height="8" rx="1.5" fill="none" stroke="{accent}" stroke-width="1.5"/>
    <text x="35" y="116.5" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600">Local Tools</text>
    <text x="135" y="116.5" text-anchor="end" fill="{accent}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">12</text>

    <rect x="20" y="135" width="8" height="8" rx="1.5" fill="none" stroke="{label}" stroke-width="1.5"/>
    <text x="35" y="142.5" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11">Brand Notes</text>
    <text x="135" y="142.5" text-anchor="end" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">04</text>

    <rect x="20" y="160" width="8" height="8" rx="1.5" fill="none" stroke="{label}" stroke-width="1.5"/>
    <text x="35" y="167.5" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11">Runbooks</text>
    <text x="135" y="167.5" text-anchor="end" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">09</text>

    <text x="14" y="198" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700" letter-spacing="0.8">TAGS</text>
    <rect x="14" y="206" width="54" height="18" rx="4" fill="{well}" stroke="{border}" stroke-width="1"/>
    <text x="22" y="218" fill="{label}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="600">#local</text>
    <rect x="74" y="206" width="60" height="18" rx="4" fill="{well}" stroke="{border}" stroke-width="1"/>
    <text x="82" y="218" fill="{label}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="600">#e2ee</text>

    <!-- Primary New Note fill button -->
    <rect x="12" y="308" width="130" height="26" rx="5" fill="{fill}"/>
    <text x="77" y="324.5" text-anchor="middle" fill="#FFFFFF" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="700">+ New Note</text>

    <!-- Pane 2: Note List (x=154..332) -->
    <rect x="154" y="36" width="178" height="310" fill="{note_list}"/>
    <line x1="332" y1="36" x2="332" y2="346" stroke="{border}" stroke-width="1"/>
    <text x="166" y="57" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">LOCAL TOOLS  ·  3 NOTES</text>
    <line x1="154" y1="67" x2="332" y2="67" stroke="{border}" stroke-width="1"/>

    <!-- Active note card -->
    <rect x="162" y="75" width="162" height="68" rx="6" fill="{sel_list}" stroke="{accent}" stroke-width="1"/>
    <text x="172" y="94" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="11.5" font-weight="700">{name}</text>
    <text x="172" y="110" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">Compare three color themes</text>
    <text x="172" y="123" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">in the same workspace.</text>
    <text x="172" y="136" fill="{accent}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="600">Updated 2m ago</text>

    <!-- Second note card -->
    <rect x="162" y="152" width="162" height="58" rx="6" fill="{paper}" stroke="{border}" stroke-width="1"/>
    <text x="172" y="170" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600">Weekend checklist</text>
    <text x="172" y="185" fill="{mute}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">Charge camera batteries</text>
    <text x="172" y="199" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">Yesterday · #local</text>

    <!-- Third note card -->
    <rect x="162" y="219" width="162" height="58" rx="6" fill="{paper}" stroke="{border}" stroke-width="1"/>
    <text x="172" y="237" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600">Trail notes</text>
    <text x="172" y="252" fill="{mute}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">Meet by the lake at dawn</text>
    <text x="172" y="266" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">Nov 21 · #e2ee</text>

    <!-- Pane 3: Writing Paper (x=332..660) -->
    <rect x="332" y="36" width="328" height="310" fill="{paper}"/>
    <text x="352" y="66" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="17" font-weight="800">{name}</text>
    <text x="352" y="84" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9">Notebook  ·  #local  ·  Real-Fruit-Snacks</text>
    <line x1="352" y1="95" x2="640" y2="95" stroke="{border}" stroke-width="1"/>

    <text x="352" y="116" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11">Choose a theme for your notebook.</text>
    <text x="352" y="133" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11">Keep a copy of your current theme before you</text>
    <text x="352" y="150" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11">paste the new code in Settings.</text>

    <!-- Code well inside editor -->
    <rect x="352" y="166" width="288" height="58" rx="6" fill="{well}" stroke="{border}" stroke-width="1"/>
    <rect x="352" y="166" width="3" height="58" rx="1.5" fill="{accent}"/>
    <text x="364" y="185" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9"># Settings → Design → Paste theme code</text>
    <text x="364" y="202" fill="{accent}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">pn1:{name}</text>
    <text x="364" y="216" fill="{ink}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">by=Real-Fruit-Snacks</text>

    <!-- Status badges -->
    <rect x="352" y="242" width="84" height="22" rx="4" fill="{well}" stroke="{success}" stroke-width="1"/>
    <text x="394" y="256.5" text-anchor="middle" fill="{success}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">[ok] synced</text>
    <rect x="444" y="242" width="90" height="22" rx="4" fill="{well}" stroke="{warning}" stroke-width="1"/>
    <text x="489" y="256.5" text-anchor="middle" fill="{warning}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">[warn] draft</text>
    <rect x="542" y="242" width="98" height="22" rx="4" fill="{well}" stroke="{danger}" stroke-width="1"/>
    <text x="591" y="256.5" text-anchor="middle" fill="{danger}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">[err] locked</text>

    <!-- Editor footer action row -->
    <text x="352" y="308" fill="{accent}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="600" text-decoration="underline">Browse themes →</text>
    <rect x="540" y="292" width="100" height="26" rx="5" fill="{fill}"/>
    <text x="590" y="308.5" text-anchor="middle" fill="#FFFFFF" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="700">Apply theme</text>

    <!-- Palette key -->
    <rect x="0" y="346" width="660" height="44" fill="{sidebar}"/>
    <line x1="0" y1="346" x2="660" y2="346" stroke="{border}" stroke-width="1"/>
    {''.join(sw_svg)}
  </g>
  <rect x="0.5" y="0.5" width="659" height="389" rx="11.5" fill="none" stroke="{border}" stroke-width="1"/>
</svg>
'''


# Draw once at 64 units. The preview, gallery and uploaded SVG share these paths.
# Only filled geometry goes in the central 44-unit square. Cutouts have enough
# room to survive the sidebar's 40 px render and the smaller gallery previews.
ICON_OPTIONS = {
    "monogram": ("Folded P", [
        ("ink", "M14 54V10H35L50 25V34L41 43H25V54ZM25 20H35L40 25V29L36 33H25Z"),
        ("cool", "M14 54V43L25 33V54Z"),
        ("edge", "M25 43V33H35Z"),
        ("accent", "M35 10L50 25H35Z"),
        ("light", "M35 10L42.5 17.5L35 25Z"),
    ]),
    "pn-monogram": ("PN monogram", [
        ("ink", "M10 50V14H24L30 20V31L24 37H18V50ZM18 21V30H22L24 28V23L22 21Z"),
        ("cool", "M10 50V45L18 37V50Z"),
        ("accent", "M33 50V14H40L47 32V14H54V50H47L40 32V50Z"),
        ("shade", "M33 50V14L40 32V50Z"),
        ("light", "M47 14H54V50L47 32Z"),
    ]),
    "page-lock": ("Page and lock", [
        ("ink", "M12 54V14L16 10H33V25H47V54Z"),
        ("cool", "M36 10L48 22H36Z"),
        ("base", "M18 17H29V21H18ZM18 26H25V30H18Z"),
        ("edge", "M12 54L24 42V54Z"),
        ("base", "M23 54V36H26V34A11.5 11.5 0 0 1 49 34V36H54V54Z"),
        ("ink", "M29 39V34A8.5 8.5 0 0 1 46 34V39H41V34A3.5 3.5 0 0 0 34 34V39Z"),
        ("accent", "M26 38H52V51L49 54H26Z"),
        ("light", "M26 38H43L27 54H26Z"),
        ("base", "M37 42H41V50H37Z"),
    ]),
    "stencil-lock": ("Stencil lock", [
        ("ink", "M17 31V25Q17 10 32 10T47 25V31H40V25Q40 17 32 17T24 25V31Z"),
        ("cool", "M17 28V24L24 19V28Z"),
        ("accent", "M12 28H52V48L46 54H35V45A6 6 0 1 0 29 45V54H18L12 48Z"),
        ("light", "M12 28H32L26 34H12Z"),
        ("shade", "M52 36V48L46 54H35V53Z"),
    ]),
    "shield-note": ("Shield note", [
        ("ink", "M32 10L52 17V29Q52 46 32 54Q12 46 12 29V17Z"),
        ("cool", "M32 54V10L52 17V29Q52 46 32 54Z"),
        ("base", "M32 16L46 21V29Q46 41 32 48Q18 41 18 29V21Z"),
        ("accent", "M22 23H42V27H22Z"),
        ("ink", "M22 31H42V35H22ZM26 39H38L34 43H30Z"),
    ]),
    "vault-book": ("Vault book", [
        ("ink", "M21 10H49V54H21Q13 54 13 46V18Q13 10 21 10Z"),
        ("cool", "M22 10V44H20Q15 44 13 47V18Q13 10 21 10Z"),
        ("base", "M21 42H49V50H21A4 4 0 0 1 21 42Z"),
        ("edge", "M22 45H46V50H22A2.5 2.5 0 0 1 22 45Z"),
        ("base", "M24 10H27V42H24ZM31 16H43V20H31ZM49 23V40H39A8.5 8.5 0 0 1 39 23Z"),
        ("accent", "M40 26H52V37H40A5.5 5.5 0 0 1 40 26Z"),
        ("base", "M38 30H42V34H38Z"),
    ]),
    "folder-vault": ("Folder vault", [
        ("cool", "M10 25V14H25L31 20H51V25Z"),
        ("ink", "M15 25V21H40L44 25Z"),
        ("accent", "M10 28H54V46L50 50H14L10 46Z"),
        ("light", "M10 28H32L14 46H10Z"),
        ("shade", "M54 28V46L50 50H32Z"),
        ("base", "M29 40A5 5 0 1 1 35 40V46H29Z"),
    ]),
    "key-frame": ("Key frame", [
        ("cool", "M10 25V10H25V15H15V25ZM39 54V49H49V39H54V54Z"),
        ("ink", "M10 48L31 27L37 33L32 38L36 42L31 47L27 43L24 46L28 50L24 54L20 50L16 54H10Z"),
        ("edge", "M10 54L34 30L37 33L32 38L36 42L31 47L27 43L24 46L28 50L24 54L20 50L16 54Z"),
        ("accent", "M36 10H47L54 17V28L46 36H34L28 30V18ZM39 17L35 21V26L38 29H43L47 25V20L44 17Z"),
        ("light", "M28 18L36 10H47L40 17H39L35 21V22L28 29Z"),
    ]),
    "pen-nib": ("Pen nib", [
        ("paper", "M17 33L24 17L54 10L47 40L31 47Z"),
        ("fold", "M54 10L47 40L31 47L24 40Z"),
        ("base", "M29 29L54 10L35 35Z"),
        ("base", "M32 26A6 6 0 1 0 32 38A6 6 0 1 0 32 26Z"),
        ("warm", "M10 40L14 36L28 50L24 54H18L10 46Z"),
        ("warm_edge", "M10 40L14 36L21 43L14 50L10 46Z"),
    ]),
    "cipher-eye": ("Cipher eye", [
        ("ink", "M10 32Q20 15 32 15T54 32Q44 49 32 49T10 32ZM17 32Q24 21 32 21T47 32Q40 43 32 43T17 32Z"),
        ("cool", "M32 22A10 10 0 1 0 32 42A10 10 0 1 0 32 22ZM32 27A5 5 0 1 0 32 37A5 5 0 1 0 32 27Z"),
        ("base", "M10 46L46 10H54V18L18 54H10Z"),
        ("accent", "M11 48L48 11L53 16L16 53Z"),
        ("light", "M11 48L32 27V37L16 53Z"),
    ]),
}


def icon_palette(theme: dict) -> dict:
    """Resolve the paper, binding, folded faces and chassis from the shared palette."""
    ui = pal.VARIANTS[theme["id"]]["ui"]
    daylight = theme["mode"] == "light"
    steel = theme["id"] == "cyclorama-steel"
    blue = ui["accent"] if steel else ui["secondary"]
    base = ui["surface"] if daylight else ui["bg"]
    if steel:
        base = pal.mix(base, ui["accent_vivid"], 0.18)
    cool = ui["secondary_vivid"] if daylight or steel else blue
    ink = ui["text"]
    accent = ui["accent"] if steel else ui["accent_vivid"]
    warm = cool if steel else accent
    wash = pal.mix(base, blue, 0.09 if daylight else 0.17)
    backgrounds = [base, wash, theme["seeds"]["sidebar"]]

    def visible(color):
        return walk(color, ink, lambda c: worst_on(c, backgrounds) >= 3.05)

    return {
        "base": base,
        "ink": ink,
        "accent": accent,
        "cool": cool,
        "paper": accent if steel else ink,
        "fold": ink if steel else cool,
        "warm": warm,
        "warm_edge": visible(pal.mix(warm, base if daylight else ink, 0.24)),
        "edge": pal.mix(ink, blue, 0.45),
        "shade": visible(pal.mix(accent, ink if daylight else base, 0.25)),
        "light": visible(pal.mix(accent, base if daylight else ink, 0.24)),
        "rim": visible(pal.mix(base, blue, 0.32 if daylight else 0.42)),
        "wash": wash,
    }


def icon_art(theme: dict, option: str) -> str:
    p = icon_palette(theme)
    parts = [
        '<defs><linearGradient id="rise" x2="0%" y2="100%">'
        f'<stop offset=".5" stop-color="{p["base"]}"/>'
        f'<stop offset="1" stop-color="{p["wash"]}"/></linearGradient></defs>',
        '<rect width="64" height="64" rx="14" fill="url(#rise)"/>',
        f'<rect x=".625" y=".625" width="62.75" height="62.75" rx="13.375" fill="none" '
        f'stroke="{p["rim"]}" stroke-width="1.25"/>',
    ]
    for role, path in ICON_OPTIONS[option][1]:
        parts.append(f'<path fill="{p[role]}" fill-rule="evenodd" d="{path}"/>')
    return "\n".join(parts)


def icon_svg(theme: dict, option: str = "monogram") -> str:
    label = escape(f"PrivacyNotes · {ICON_OPTIONS[option][0]} · {theme['name']}")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" '
        f'width="64" height="64" role="img" aria-label="{label}">\n'
        f'{icon_art(theme, option)}\n</svg>\n'
    )


def main() -> int:
    data = json.load(open(THEMES_JSON, encoding="utf-8"))
    author = data.get("author", "Real-Fruit-Snacks")
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    os.makedirs(DOCS_PREVIEW_DIR, exist_ok=True)
    os.makedirs(ICON_DIR, exist_ok=True)

    code_lines = [
        "# Real-Fruit-Snacks — Cyclorama Dawn themes for PrivacyNotes (https://privacynotes.app/)",
        "# Paste any pn1: line into Settings -> Design -> Paste theme code",
        "",
    ]

    for t in data["themes"]:
        canonical = serialize_pn1(t, author)
        if t.get("code") != canonical:
            print(f"[x] {t['id']}: code mismatch\n  json: {t.get('code')}\n  calc: {canonical}")
            return 1
        checks = check_theme(t)
        fails = [ch for ch in checks if not ch[3]]
        if fails:
            print(f"[x] {t['id']}: failed contrast checks: {fails}")
            return 1
        res = resolve_theme(t)
        svg = render_preview_svg(t, res)
        for out_dir in (PREVIEW_DIR, DOCS_PREVIEW_DIR):
            p = os.path.join(out_dir, f"{t['id']}.svg")
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(svg)
        for option in ICON_OPTIONS:
            os.makedirs(os.path.join(ICON_DIR, option), exist_ok=True)
            with open(os.path.join(ICON_DIR, option, f"{t['id']}.svg"), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(icon_svg(t, option))
        code_lines.append(f"# {t['name']} ({t['lx']} {res['mode'].title()}) — {t['tagline']}")
        code_lines.append(canonical)
        code_lines.append("")
        print(f"[ok] {t['name']:<16} ({res['mode']:<5}, 17/17 checks pass, {len(canonical)} chars)")

    with open(CODES_TXT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(code_lines))
    print(f"[ok] wrote {os.path.relpath(CODES_TXT, ROOT)}, {len(data['themes'])} SVG previews and {len(data['themes']) * len(ICON_OPTIONS)} logo icons")
    return 0


if __name__ == "__main__":
    sys.exit(main())
