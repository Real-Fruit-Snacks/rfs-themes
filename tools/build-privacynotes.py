#!/usr/bin/env python3
"""Generate and validate PrivacyNotes pn1: theme codes, SVG workspace previews and logo icons.

Implements PrivacyNotes' exact themeCode.ts resolution and 17-check WCAG contrast
validator using only the Python standard library (zero external dependencies).
Also copies the RFS brand mark into apps/privacynotes/icons/ for the theme
editor's "Upload or drop a custom icon" slot.

Usage:
    python tools/build-privacynotes.py
"""
from html import escape
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
APP_DIR = os.path.join(ROOT, "apps", "privacynotes")
THEMES_JSON = os.path.join(APP_DIR, "themes.json")
CODES_TXT = os.path.join(APP_DIR, "codes.txt")
PREVIEW_DIR = os.path.join(APP_DIR, "previews")
DOCS_PREVIEW_DIR = os.path.join(ROOT, "docs", "assets", "previews", "privacynotes")
ICON_DIR = os.path.join(APP_DIR, "icons")
# Byte-exact copies of rfs-brand brand/mark/rfs-mark-small-{dark,light}.svg. The brand
# uses its small-size optical variant at 16-48 px, and PrivacyNotes shows the icon at 40 px.
BRAND_MARKS = {
    "dark": os.path.join(ROOT, "brand", "rfs-mark-small-dark.svg"),
    "light": os.path.join(ROOT, "brand", "rfs-mark-small-light.svg"),
}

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
    beam_start = "#74B8E8" if dark else "#18496B"
    beam_end = "#F06E2B" if dark else "#AD3D0A"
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
    <linearGradient id="hbeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{beam_start}"/>
      <stop offset="100%" stop-color="{beam_end}"/>
    </linearGradient>
    <clipPath id="frame-clip"><rect x="1" y="1" width="658" height="388" rx="11"/></clipPath>
  </defs>
  <g clip-path="url(#frame-clip)">
    <rect width="660" height="390" fill="{bg}"/>
    <rect width="660" height="3" fill="url(#hbeam)"/>

    <!-- Top workspace bar -->
    <rect x="0" y="3" width="660" height="33" fill="{sidebar}"/>
    <line x1="0" y1="36" x2="660" y2="36" stroke="{border}" stroke-width="1"/>
    <rect x="14" y="10" width="96" height="19" rx="4" fill="{well}" stroke="{border}" stroke-width="1"/>
    <text x="23" y="23" fill="{accent}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">[privacynotes]</text>
    <text x="122" y="23" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="11.5" font-weight="700">{name}</text>
    <text x="646" y="23" text-anchor="end" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="600">{lx} · {mode_lbl} · 17/17 PASS</text>

    <!-- Pane 1: Sidebar (x=0..154) -->
    <rect x="0" y="36" width="154" height="310" fill="{sidebar}"/>
    <line x1="154" y1="36" x2="154" y2="346" stroke="{border}" stroke-width="1"/>

    <!-- Sidebar search well -->
    <rect x="12" y="48" width="130" height="24" rx="5" fill="{well}" stroke="{border}" stroke-width="1"/>
    <text x="22" y="63.5" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">Ninja...  Ctrl+K</text>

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
    <text x="172" y="94" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="11.5" font-weight="700">Cyclorama Dawn v2.1</text>
    <text x="172" y="110" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">Zero-knowledge notes synced</text>
    <text x="172" y="123" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">with calibrated AA tokens.</text>
    <text x="172" y="136" fill="{accent}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="600">Updated 2m ago</text>

    <!-- Second note card -->
    <rect x="162" y="152" width="162" height="58" rx="6" fill="{paper}" stroke="{border}" stroke-width="1"/>
    <text x="172" y="170" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600">port-sync Checklist</text>
    <text x="172" y="185" fill="{mute}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">Forwarded port 51037 check</text>
    <text x="172" y="199" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">Yesterday · #local</text>

    <!-- Third note card -->
    <rect x="162" y="219" width="162" height="58" rx="6" fill="{paper}" stroke="{border}" stroke-width="1"/>
    <text x="172" y="237" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600">mTLS Cert Store Guide</text>
    <text x="172" y="252" fill="{mute}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">CurrentUser\\My client cert</text>
    <text x="172" y="266" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">Nov 21 · #e2ee</text>

    <!-- Pane 3: Writing Paper (x=332..660) -->
    <rect x="332" y="36" width="328" height="310" fill="{paper}"/>
    <text x="352" y="66" fill="{ink}" font-family="system-ui,-apple-system,sans-serif" font-size="17" font-weight="800">Cyclorama Dawn v2.1</text>
    <text x="352" y="84" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9">Encrypted locally  ·  #local  ·  by Real-Fruit-Snacks</text>
    <line x1="352" y1="95" x2="640" y2="95" stroke="{border}" stroke-width="1"/>

    <text x="352" y="116" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11">Calibrated directly from rfs-brand v2.1.0 tokens.</text>
    <text x="352" y="133" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11">Every surface, tint, and status role passes all 17</text>
    <text x="352" y="150" fill="{soft}" font-family="system-ui,-apple-system,sans-serif" font-size="11">built-in PrivacyNotes contrast checks with zero edits.</text>

    <!-- Code well inside editor -->
    <rect x="352" y="166" width="288" height="58" rx="6" fill="{well}" stroke="{border}" stroke-width="1"/>
    <rect x="352" y="166" width="3" height="58" rx="1.5" fill="{accent}"/>
    <text x="364" y="185" fill="{mute}" font-family="ui-monospace,Consolas,monospace" font-size="9"># Settings -&gt; Design -&gt; Paste theme code</text>
    <text x="364" y="202" fill="{accent}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">pn1:{name}</text>
    <text x="364" y="216" fill="{ink}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">by=Real-Fruit-Snacks</text>

    <!-- Semantic status pills -->
    <rect x="352" y="242" width="84" height="22" rx="4" fill="{well}" stroke="{success}" stroke-width="1"/>
    <text x="394" y="256.5" text-anchor="middle" fill="{success}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">[ok] synced</text>
    <rect x="444" y="242" width="90" height="22" rx="4" fill="{well}" stroke="{warning}" stroke-width="1"/>
    <text x="489" y="256.5" text-anchor="middle" fill="{warning}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">[warn] draft</text>
    <rect x="542" y="242" width="98" height="22" rx="4" fill="{well}" stroke="{danger}" stroke-width="1"/>
    <text x="591" y="256.5" text-anchor="middle" fill="{danger}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">[err] locked</text>

    <!-- Editor footer action row -->
    <text x="352" y="308" fill="{accent}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="600" text-decoration="underline">Open theme repository -&gt;</text>
    <rect x="540" y="292" width="100" height="26" rx="5" fill="{fill}"/>
    <text x="590" y="308.5" text-anchor="middle" fill="#FFFFFF" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="700">Apply Theme</text>

    <!-- Bottom palette telemetry ribbon -->
    <rect x="0" y="346" width="660" height="44" fill="{sidebar}"/>
    <line x1="0" y1="346" x2="660" y2="346" stroke="{border}" stroke-width="1"/>
    {''.join(sw_svg)}
  </g>
  <rect x="0.5" y="0.5" width="659" height="389" rx="11.5" fill="none" stroke="{border}" stroke-width="1"/>
</svg>
'''


# Logo icon options.
# - "monogram" uses the canonical rfs-brand master RFS stencil path (rfs-mark-dark.svg,
#   [dwg] rfs-01 optical proportions: x 9.82..54.18) on the shared 64x64 rx 14 Cyclorama
#   chassis with variant-calibrated Dawn (Steel->Beacon), Steel (Beacon->Steel + Steel-first
#   wash), and Day (Alabaster Light) floor washes and horizon rule bars.
# - "page-lock", "stencil-lock", and "shield-note" follow the rfs-brand [dwg] rfs-06
#   Product Icon contract: bar-free 64x64 rx 14 Cyclorama rising-wash chassis, crisp
#   square/miter silkscreen geometry filling the centered 44x44u slot (x 10..54, y 10..54),
#   and distinct Dawn (Beacon-first), Steel (Steel-first), and Day (Alabaster Light) palettes.
RFS_MASTER_PATH = (
    "M18.54 40 16.22 31.46H16.07V27.65H16.19Q17.17 27.65 17.67 27.21Q18.17 26.78 18.21 25.95"
    "Q18.26 25.09 18.27 24.21Q18.29 23.33 18.28 22.45Q18.26 21.57 18.21 20.71Q18.16 19.87 17.67 19.44"
    "Q17.17 19.01 16.19 19.01H16.05V15.2H16.19Q19.49 15.2 20.96 16.53Q22.42 17.86 22.53 20.94"
    "Q22.56 21.89 22.57 22.63Q22.58 23.36 22.57 24.09Q22.56 24.81 22.53 25.73Q22.39 29.44 20.18 30.66"
    "L23.03 40ZM9.82 40V15.2H14.13V40Z M27.02 40V15.2H31.34V40ZM33.3 29.31V25.5H37.57V29.31Z"
    "M33.3 19.01V15.2H37.88V19.01Z M46.67 40.26Q43.87 40.07 42.6 38.69Q41.32 37.31 41.2 34.36"
    "Q41.19 33.81 41.19 33.18Q41.19 32.56 41.22 31.93Q41.24 31.31 41.32 30.75H45.38Q45.32 31.92 45.31 33.04"
    "Q45.29 34.17 45.38 35.14Q45.43 35.73 45.75 36.11Q46.07 36.48 46.67 36.64ZM48.62 40.26V36.63"
    "Q49.15 36.46 49.44 36.09Q49.74 35.72 49.81 35.14Q49.87 34.59 49.89 34.03Q49.91 33.48 49.89 32.92"
    "Q49.86 32.36 49.81 31.81Q49.75 31.07 49.27 30.51Q48.8 29.96 48.01 29.79L45.34 29.17"
    "Q43.76 28.81 42.85 28.05Q41.94 27.29 41.54 26.13Q41.14 24.98 41.09 23.43Q41.08 22.7 41.08 22.08"
    "Q41.08 21.46 41.1 20.81Q41.21 17.87 42.51 16.49Q43.82 15.12 46.67 14.94V18.56Q46.09 18.72 45.79 19.09"
    "Q45.48 19.45 45.41 20.03Q45.32 20.88 45.33 21.73Q45.33 22.58 45.41 23.43Q45.48 24.16 45.84 24.7"
    "Q46.19 25.23 46.99 25.41L49.35 25.91Q51.04 26.28 52.08 27.06Q53.12 27.84 53.61 29.04"
    "Q54.1 30.23 54.16 31.81Q54.18 32.21 54.18 32.65Q54.18 33.09 54.17 33.52Q54.15 33.96 54.14 34.36"
    "Q54.02 37.29 52.73 38.69Q51.44 40.08 48.62 40.26ZM49.83 24.39Q49.87 23.27 49.89 22.19"
    "Q49.9 21.11 49.85 20.03Q49.84 19.44 49.52 19.07Q49.21 18.7 48.62 18.55V14.94Q51.39 15.13 52.66 16.51"
    "Q53.93 17.89 54.04 20.81Q54.07 21.52 54.05 22.51Q54.03 23.5 53.99 24.39Z"
)

ICON_PALETTES = {
    "cyclorama-dawn": {
        "mode": "dark",
        "border": "rgba(255,255,255,0.22)",
        "border_w": "1.25",
        "wash_op": "0.78",
        "stops": (("#133954", "0%"), ("#1F547A", "44%"), ("#CC5016", "76%"), ("#F06E2B", "100%")),
        "rule": (("#74B8E8", "0%"), ("#E06424", "55%"), ("#F06E2B", "100%")),
        "ink": "#F4F5F8",
        "primary": "#F06E2B",
        "secondary": "#74B8E8",
        "cutout": "#050507",
    },
    "cyclorama-steel": {
        "mode": "dark",
        "border": "rgba(255,255,255,0.22)",
        "border_w": "1.25",
        "wash_op": "0.78",
        "stops": (("#0E2A40", "0%"), ("#18496B", "46%"), ("#2C6F9E", "78%"), ("#CC5016", "100%")),
        "rule": (("#F06E2B", "0%"), ("#3B85B8", "42%"), ("#74B8E8", "100%")),
        "ink": "#F4F5F8",
        "primary": "#74B8E8",
        "secondary": "#F06E2B",
        "cutout": "#050507",
    },
    "cyclorama-day": {
        "mode": "light",
        "border": "#CFD5DC",
        "border_w": "1.5",
        "wash_op": "0.34",
        "stops": (("#133954", "0%"), ("#1F547A", "44%"), ("#CC5016", "76%"), ("#F06E2B", "100%")),
        "rule": (("#18496B", "0%"), ("#1F547A", "48%"), ("#AD3D0A", "100%")),
        "ink": "#0D1016",
        "primary": "#AD3D0A",
        "secondary": "#18496B",
        "cutout": "#FFFFFF",
    },
}

ICON_OPTIONS = {
    "monogram": (
        "RFS",
        f'<path d="{RFS_MASTER_PATH}" fill="{{INK}}"/>'
        '<rect x="9.82" y="45.26" width="44.36" height="3.60" rx="1.80" fill="url(#rule-g)"/>',
    ),
    "pn-monogram": (
        "PrivacyNotes · PN monogram",
        '<g fill="{INK}">'
        '<path d="M12.5 40V15.2H17.6V40Z M19.9 29.8V25.2H22.2Q24.4 25.2 24.4 22.5Q24.4 19.8 22.2 19.8H19.9V15.2H22.6Q29.5 15.2 29.5 22.5Q29.5 29.8 22.6 29.8Z"/>'
        '<path d="M34.2 40V15.2H39.1V40Z M46.4 40V15.2H51.5V40Z M40.9 15.2L44.8 31.2V40L40.9 24Z"/>'
        '</g>'
        '<rect x="12.5" y="45.26" width="39" height="3.60" rx="1.80" fill="url(#rule-g)"/>',
    ),
    "page-lock": (
        "PrivacyNotes · page and lock",
        '<g fill="none" stroke-linecap="square" stroke-linejoin="miter">'
        '<path stroke="{SEC}" stroke-width="3.2" d="M38 13V23H48 M21.5 20H31"/>'
        '<path stroke="{INK}" stroke-width="3.6" d="M14.5 11.5H38L49.5 23V52.5H14.5Z"/>'
        '<path stroke="{INK}" stroke-width="3.4" d="M27.2 36V32.2A4.8 4.8 0 0 1 36.8 32.2V36"/>'
        '<rect x="23" y="35" width="18" height="12" rx="1.5" fill="{PRI}"/>'
        '<rect x="30.6" y="38.4" width="2.8" height="5.2" rx="1" fill="{CUT}"/>'
        '</g>',
    ),
    "stencil-lock": (
        "PrivacyNotes · stencil lock",
        '<g fill="none" stroke-linecap="square" stroke-linejoin="miter">'
        '<path stroke="{PRI}" stroke-width="4" stroke-linecap="butt" d="M22 27.5V19.5Q22 13 28.5 13H30.2 M42 27.5V19.5Q42 13 35.5 13H33.8"/>'
        '<rect x="14.5" y="27.5" width="35" height="24" rx="2" stroke="{INK}" stroke-width="3.8"/>'
        '<rect x="20.5" y="34.2" width="4.2" height="10.6" rx="1" fill="{SEC}"/>'
        '<path stroke="{INK}" stroke-width="3.4" d="M29.5 36.5H43 M29.5 42.5H38.5"/>'
        '</g>',
    ),
    "shield-note": (
        "PrivacyNotes · shield note",
        '<g fill="none" stroke-linecap="square" stroke-linejoin="miter">'
        '<path stroke="{INK}" stroke-width="3.8" d="M32 11.5L50 17.5V32C50 42.8 42.2 49.6 32 53C21.8 49.6 14 42.8 14 32V17.5Z"/>'
        '<path stroke="{PRI}" stroke-width="4.2" d="M23 24H41"/>'
        '<path stroke="{INK}" stroke-width="3.4" d="M23 31.5H39"/>'
        '<path stroke="{SEC}" stroke-width="3.4" d="M23 38.5H33.5"/>'
        '</g>',
    ),
    "vault-book": (
        "PrivacyNotes · vault book",
        '<g fill="none" stroke-linecap="square" stroke-linejoin="miter">'
        '<path stroke="{SEC}" stroke-width="3.6" d="M21 13V51"/>'
        '<rect x="14.5" y="12" width="33.5" height="40" rx="2" stroke="{INK}" stroke-width="3.8"/>'
        '<rect x="37" y="26.5" width="14.5" height="11" rx="1.5" fill="{PRI}"/>'
        '<rect x="40.5" y="30.2" width="3.6" height="3.6" rx="0.8" fill="{CUT}"/>'
        '<path stroke="{INK}" stroke-width="3.2" d="M26.5 21H39 M26.5 43H36"/>'
        '</g>',
    ),
    "folder-vault": (
        "PrivacyNotes · folder vault",
        '<g fill="none" stroke-linecap="square" stroke-linejoin="miter">'
        '<path stroke="{SEC}" stroke-width="3.6" d="M14.3 18V14.2H27.5L31.3 18"/>'
        '<path stroke="{INK}" stroke-width="3.8" d="M12.5 19.5H51.5V49.5H12.5Z"/>'
        '<path stroke="{INK}" stroke-width="3.2" d="M27.8 33.5V30A4.2 4.2 0 0 1 36.2 30V33.5"/>'
        '<rect x="24" y="32.5" width="16" height="11" rx="1.5" fill="{PRI}"/>'
        '<rect x="30.7" y="35.6" width="2.6" height="4.8" rx="0.8" fill="{CUT}"/>'
        '</g>',
    ),
    "key-frame": (
        "PrivacyNotes · key frame",
        '<g fill="none" stroke-linecap="square" stroke-linejoin="miter">'
        '<path stroke="{SEC}" stroke-width="3.2" d="M12.5 21V12.5H21 M43 51.5H51.5V43"/>'
        '<rect x="15.5" y="24" width="15" height="16" rx="2" fill="{PRI}"/>'
        '<rect x="20.2" y="29.2" width="5.6" height="5.6" rx="1" fill="{CUT}"/>'
        '<path stroke="{INK}" stroke-width="4" d="M31.5 32H49.5 M42 32V39 M48.5 32V37.5"/>'
        '</g>',
    ),
    "pen-nib": (
        "PrivacyNotes · pen nib",
        '<g fill="none" stroke-linecap="square" stroke-linejoin="miter">'
        '<path stroke="{INK}" stroke-width="3.8" d="M32 11.5L47 31.5L41.5 42.5H22.5L17 31.5Z"/>'
        '<path stroke="{PRI}" stroke-width="3.6" d="M32 14V27.5"/>'
        '<rect x="28.6" y="27" width="6.8" height="6.8" rx="1" fill="{PRI}"/>'
        '<rect x="20.5" y="46.5" width="23" height="5.5" rx="1.2" fill="{SEC}"/>'
        '</g>',
    ),
    "cipher-eye": (
        "PrivacyNotes · cipher eye",
        '<g fill="none" stroke-linecap="square" stroke-linejoin="miter">'
        '<g mask="url(#eye-cut)">'
        '<path stroke="{INK}" stroke-width="3.8" d="M11.5 32L21.5 20.5H42.5L52.5 32L42.5 43.5H21.5Z"/>'
        '<rect x="26.5" y="26.5" width="11" height="11" rx="1.5" fill="{SEC}"/>'
        '</g>'
        '<line x1="14.5" y1="49.5" x2="49.5" y2="14.5" stroke="{PRI}" stroke-width="4.2" stroke-linecap="square"/>'
        '</g>',
    ),
}


def icon_svg(theme: dict, option: str = "monogram") -> str:
    """One logo icon option for this theme's PrivacyNotes logo slot.

    "monogram" and "pn-monogram" pair stencil lettering with variant-calibrated Dawn,
    Steel, and Day floor washes and horizon rule bars. The eight PrivacyNotes product
    icons use the bar-free [dwg] rfs-06 tile chassis with variant-specific accents.
    """
    label, glyph = ICON_OPTIONS[option]
    p = ICON_PALETTES[theme["id"]]
    stops = "".join(f'<stop offset="{off}" stop-color="{col}"/>' for col, off in p["stops"])
    extra_defs = []
    if "url(#rule-g)" in glyph:
        r_stops = "".join(f'<stop offset="{off}" stop-color="{col}"/>' for col, off in p["rule"])
        extra_defs.append(f'<linearGradient id="rule-g" x1="0" y1="0" x2="1" y2="0">{r_stops}</linearGradient>')
    if "url(#eye-cut)" in glyph:
        extra_defs.append(
            '<mask id="eye-cut"><rect width="64" height="64" fill="#FFFFFF"/>'
            '<line x1="14" y1="50" x2="50" y2="14" stroke="#000000" stroke-width="8.6" stroke-linecap="butt"/></mask>'
        )
    bg_rect = (
        '<rect x="0.75" y="0.75" width="62.5" height="62.5" rx="13.25" fill="#FFFFFF"/>'
        if p["mode"] == "light"
        else '<rect width="64" height="64" rx="14" fill="#050507"/>'
    )
    body = (
        glyph.replace("{INK}", p["ink"])
        .replace("{PRI}", p["primary"])
        .replace("{SEC}", p["secondary"])
        .replace("{CUT}", p["cutout"])
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" role="img" aria-label="{label}">'
        f'<defs>'
        f'<linearGradient id="cyc-h" x1="0%" y1="0%" x2="100%" y2="0%">{stops}</linearGradient>'
        f'<linearGradient id="cyc-f" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="42%" stop-color="#FFFFFF" stop-opacity="0.07"/>'
        f'<stop offset="76%" stop-color="#FFFFFF" stop-opacity="0.54"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.96"/>'
        f'</linearGradient>'
        f'<mask id="cyc-m" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#cyc-f)"/></mask>'
        f'{"".join(extra_defs)}'
        f'</defs>'
        f'{bg_rect}'
        f'<rect width="64" height="64" rx="14" fill="url(#cyc-h)" opacity="{p["wash_op"]}" mask="url(#cyc-m)"/>'
        f'<rect x="0.75" y="0.75" width="62.5" height="62.5" rx="13.25" fill="none" stroke="{p["border"]}" stroke-width="{p["border_w"]}"/>'
        f'{body}'
        f'</svg>\n'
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
