#!/usr/bin/env python3
"""Reusable 660x390 Cyclorama Dawn SVG preview renderers for rfs-themes.

Every preview shares the exact Cyclorama Dawn telemetry framing (3px Steel->Beacon
horizon beam, crisp 1px outer frame, zero macOS traffic lights, bottom 10-swatch
telemetry ribbon) while depicting the authentic UI of each app archetype:
  - render_editor_preview()   : Code editors & IDEs (VS Code, Neovim, Zed, JetBrains)
  - render_terminal_preview() : Terminal emulators (Windows Terminal, WezTerm, Alacritty, Ghostty, Kitty)
  - render_cli_preview()      : CLI/TUI tools (Starship, Oh My Posh, bat, delta, fzf)
  - render_notes_preview()    : Markdown & knowledge apps (Obsidian)
  - render_browser_preview()  : Chromium / Brave browser chrome
  - render_chat_preview()     : Discord / Vencord / BetterDiscord chat client
  - render_utility_preview()  : Desktop utilities (qBittorrent transfers, Flow Launcher spotlight)
  - render_windows_preview()  : Windows 11 desktop wallpaper stage, Settings Colors, and taskbar
"""
from __future__ import annotations

from html import escape
import os

from rfs_palette import VARIANTS, ansi_list, mix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def write_preview_pair(slug: str, variant_id: str, svg: str) -> tuple[str, str]:
    """Write identical SVG to apps/<slug>/previews/ and docs/assets/previews/<slug>/."""
    p1_dir = os.path.join(ROOT, "apps", slug, "previews")
    p2_dir = os.path.join(ROOT, "docs", "assets", "previews", slug)
    os.makedirs(p1_dir, exist_ok=True)
    os.makedirs(p2_dir, exist_ok=True)
    p1 = os.path.join(p1_dir, f"{variant_id}.svg")
    p2 = os.path.join(p2_dir, f"{variant_id}.svg")
    for p in (p1, p2):
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg)
    return p1, p2


def _frame_shell(variant: dict, badge_tag: str, app_title: str, status_tag: str, body: str, swatches: list[tuple[str, str]]) -> str:
    ui = variant["ui"]
    mode_lbl = "DARK" if variant["mode"] == "dark" else "LIGHT"
    name = escape(variant["name"])
    lx = escape(variant["lx"])
    tag = escape(badge_tag)
    title = escape(app_title)
    st = escape(status_tag)

    sw_svg = []
    sw_w = 56
    for idx, (lbl, hx) in enumerate(swatches[:10]):
        sx = 18 + idx * (sw_w + 6.4)
        sw_svg.append(
            f'<rect x="{sx:.1f}" y="357" width="{sw_w}" height="10" rx="2.5" fill="{hx}" stroke="{ui["border"]}" stroke-width="0.8"/>'
            f'<text x="{sx + sw_w / 2:.1f}" y="378" text-anchor="middle" fill="{ui["mute"]}" '
            f'font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="600">{escape(lbl)}</text>'
        )

    tag_w = max(84, len(badge_tag) * 6.4 + 22)
    title_x = 14 + tag_w + 12

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 390" width="660" height="390" role="img" aria-label="{title} {name} ({lx} {mode_lbl}) theme preview">
  <defs>
    <linearGradient id="hbeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{ui["beam_start"]}"/>
      <stop offset="100%" stop-color="{ui["beam_end"]}"/>
    </linearGradient>
    <clipPath id="frame-clip"><rect x="1" y="1" width="658" height="388" rx="11"/></clipPath>
  </defs>
  <g clip-path="url(#frame-clip)">
    <rect width="660" height="390" fill="{ui["bg"]}"/>
    <rect width="660" height="3" fill="url(#hbeam)"/>

    <!-- Top chrome bar -->
    <rect x="0" y="3" width="660" height="33" fill="{ui["surface"]}"/>
    <line x1="0" y1="36" x2="660" y2="36" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="14" y="10" width="{tag_w:.0f}" height="19" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="23" y="23" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">{tag}</text>
    <text x="{title_x:.0f}" y="23" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11.5" font-weight="700">{name}</text>
    <text x="646" y="23" text-anchor="end" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="600">{lx} · {mode_lbl} · {st}</text>

    {body}

    <!-- Bottom palette telemetry ribbon -->
    <rect x="0" y="346" width="660" height="44" fill="{ui["surface"]}"/>
    <line x1="0" y1="346" x2="660" y2="346" stroke="{ui["border"]}" stroke-width="1"/>
    {''.join(sw_svg)}
  </g>
  <rect x="0.5" y="0.5" width="659" height="389" rx="11.5" fill="none" stroke="{ui["border"]}" stroke-width="1"/>
</svg>
'''


def _standard_swatches(v: dict) -> list[tuple[str, str]]:
    ui, syn = v["ui"], v["syntax"]
    return [
        ("BG", ui["bg"]), ("SURF", ui["surface"]), ("RAISED", ui["raised"]), ("ACCENT", ui["accent"]),
        ("STEEL", ui["accent"] if v["id"] == "cyclorama-steel" else ui["secondary"]),
        ("KW", syn["keyword"]), ("FN", syn["function"]), ("STR", syn["string"]),
        ("OK", ui["signal"]), ("ERR", ui["fault"]),
    ]


def render_editor_preview(app_name: str, slug: str, variant: dict, active_file: str = "palette.rs", footer_left: str = "main  ·  UTF-8") -> str:
    ui, syn = variant["ui"], variant["syntax"]
    sel = mix(ui["surface"], ui["accent"], 0.16 if variant["mode"] == "dark" else 0.12)
    body = f'''
    <!-- Activity rail + File tree (x=0..168) -->
    <rect x="0" y="36" width="32" height="288" fill="{ui["rail"]}"/>
    <line x1="32" y1="36" x2="32" y2="324" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="0" y="50" width="2.5" height="20" fill="{ui["accent"]}"/>
    <rect x="10" y="54" width="12" height="12" rx="2" fill="none" stroke="{ui["accent"]}" stroke-width="1.5"/>
    <circle cx="16" cy="90" r="5.5" fill="none" stroke="{ui["mute"]}" stroke-width="1.4"/>
    <rect x="10" y="114" width="12" height="10" rx="1.5" fill="none" stroke="{ui["mute"]}" stroke-width="1.4"/>

    <rect x="32" y="36" width="136" height="288" fill="{ui["surface"]}"/>
    <line x1="168" y1="36" x2="168" y2="324" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="44" y="55" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700" letter-spacing="0.8">EXPLORER</text>
    <text x="44" y="76" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">v src/</text>
    <rect x="38" y="84" width="124" height="22" rx="4" fill="{sel}"/>
    <rect x="38" y="86" width="2.5" height="18" rx="1" fill="{ui["accent"]}"/>
    <text x="50" y="98.5" fill="{ui["text"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">{escape(active_file)}</text>
    <text x="50" y="120" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">tokens.json</text>
    <text x="50" y="140" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">theme.rs</text>
    <text x="50" y="160" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">contrast.rs  M</text>
    <text x="44" y="186" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700" letter-spacing="0.8">DIAGNOSTICS</text>
    <rect x="44" y="196" width="112" height="20" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="52" y="209.5" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">[ok] 0 errors</text>
    <rect x="44" y="222" width="112" height="20" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="52" y="235.5" fill="{ui["warning"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">[!] 1 warning</text>

    <!-- Editor tab bar (x=168..660, y=36..64) -->
    <rect x="168" y="36" width="492" height="28" fill="{ui["rail"]}"/>
    <line x1="168" y1="64" x2="660" y2="64" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="168" y="36" width="128" height="28" fill="{ui["bg"]}"/>
    <rect x="168" y="36" width="128" height="2" fill="{ui["accent"]}"/>
    <text x="182" y="54" fill="{ui["text"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">{escape(active_file)}</text>
    <text x="312" y="54" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">tokens.json</text>
    <text x="412" y="54" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">contrast.rs</text>

    <!-- Code canvas (x=168..660, y=64..324) -->
    <rect x="168" y="64" width="492" height="260" fill="{ui["bg"]}"/>
    <!-- Active line highlight -->
    <rect x="168" y="138" width="492" height="21" fill="{ui["raised"]}"/>
    <!-- Selection highlight -->
    <rect x="286" y="160" width="136" height="18" rx="2" fill="{ui["selection_active"]}"/>
    <!-- Diff gutter markers -->
    <rect x="200" y="139" width="2.5" height="19" fill="{ui["signal"]}"/>
    <rect x="200" y="223" width="2.5" height="19" fill="{ui["secondary"]}"/>

    <!-- Line numbers -->
    <g fill="{ui["subtle"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" text-anchor="end">
      <text x="194" y="88">01</text><text x="194" y="109">02</text><text x="194" y="130">03</text>
      <text x="194" y="151" fill="{ui["text"]}" font-weight="700">04</text>
      <text x="194" y="172">05</text><text x="194" y="193">06</text><text x="194" y="214">07</text>
      <text x="194" y="235">08</text><text x="194" y="256">09</text><text x="194" y="277">10</text>
      <text x="194" y="298">11</text>
    </g>

    <!-- Syntax highlighted code -->
    <g font-family="ui-monospace,Consolas,monospace" font-size="10.2">
      <text x="212" y="88" fill="{syn["comment"]}">// Cyclorama Dawn v2.1.0 — Steel &amp; Beacon Orange</text>
      <text x="212" y="109"><tspan fill="{syn["keyword"]}" font-weight="700">pub struct </tspan><tspan fill="{syn["type"]}" font-weight="700">StageCue </tspan><tspan fill="{syn["punctuation"]}">&#123; </tspan><tspan fill="{syn["property"]}">lx</tspan><tspan fill="{syn["punctuation"]}">: </tspan><tspan fill="{syn["type"]}">u16</tspan><tspan fill="{syn["punctuation"]}">, </tspan><tspan fill="{syn["property"]}">name</tspan><tspan fill="{syn["punctuation"]}">: &amp;'static </tspan><tspan fill="{syn["type"]}">str </tspan><tspan fill="{syn["punctuation"]}">&#125;</tspan></text>
      <text x="212" y="130"><tspan fill="{syn["keyword"]}" font-weight="700">pub const </tspan><tspan fill="{syn["constant"]}" font-weight="700">DEFAULT_CUE</tspan><tspan fill="{syn["punctuation"]}">: </tspan><tspan fill="{syn["type"]}">StageCue </tspan><tspan fill="{syn["operator"]}">= </tspan><tspan fill="{syn["type"]}">StageCue </tspan><tspan fill="{syn["punctuation"]}">&#123;</tspan></text>
      <text x="212" y="151"><tspan fill="{syn["property"]}">    lx</tspan><tspan fill="{syn["punctuation"]}">: </tspan><tspan fill="{syn["number"]}" font-weight="700">263</tspan><tspan fill="{syn["punctuation"]}">, </tspan><tspan fill="{syn["property"]}">name</tspan><tspan fill="{syn["punctuation"]}">: </tspan><tspan fill="{syn["string"]}">"Beacon Horizon"</tspan><tspan fill="{syn["punctuation"]}">,</tspan></text>
      <text x="212" y="172"><tspan fill="{syn["punctuation"]}">&#125;; </tspan><tspan fill="{syn["keyword"]}" font-weight="700">pub fn </tspan><tspan fill="{syn["function"]}" font-weight="700">verify_wcag</tspan><tspan fill="{syn["punctuation"]}">(</tspan><tspan fill="{syn["parameter"]}">fg</tspan><tspan fill="{syn["punctuation"]}">: &amp;</tspan><tspan fill="{syn["type"]}">str</tspan><tspan fill="{syn["punctuation"]}">, </tspan><tspan fill="{syn["parameter"]}">bg</tspan><tspan fill="{syn["punctuation"]}">: &amp;</tspan><tspan fill="{syn["type"]}">str</tspan><tspan fill="{syn["punctuation"]}">) -&gt; </tspan><tspan fill="{syn["type"]}">f64 </tspan><tspan fill="{syn["punctuation"]}">&#123;</tspan></text>
      <text x="212" y="193"><tspan fill="{syn["keyword"]}" font-weight="700">    let </tspan><tspan fill="{ui["text"]}">ratio </tspan><tspan fill="{syn["operator"]}">= </tspan><tspan fill="{syn["function"]}">contrast_ratio</tspan><tspan fill="{syn["punctuation"]}">(</tspan><tspan fill="{syn["parameter"]}">fg</tspan><tspan fill="{syn["punctuation"]}">, </tspan><tspan fill="{syn["parameter"]}">bg</tspan><tspan fill="{syn["punctuation"]}">);</tspan></text>
      <text x="212" y="214"><tspan fill="{syn["keyword"]}" font-weight="700">    assert!</tspan><tspan fill="{syn["punctuation"]}">(</tspan><tspan fill="{ui["text"]}">ratio </tspan><tspan fill="{syn["operator"]}">&gt;= </tspan><tspan fill="{syn["number"]}" font-weight="700">4.5</tspan><tspan fill="{syn["punctuation"]}">, </tspan><tspan fill="{syn["string"]}">"[x] AA contrast failed"</tspan><tspan fill="{syn["punctuation"]}">);</tspan></text>
      <text x="212" y="235"><tspan fill="{syn["keyword"]}" font-weight="700">    println!</tspan><tspan fill="{syn["punctuation"]}">(</tspan><tspan fill="{syn["string"]}">"[ok] &#123;ratio:.2&#125;:1 calibrated"</tspan><tspan fill="{syn["punctuation"]}">);</tspan></text>
      <text x="212" y="256"><tspan fill="{ui["text"]}">    ratio</tspan></text>
      <text x="212" y="277"><tspan fill="{syn["punctuation"]}">&#125;</tspan></text>
      <text x="212" y="298" fill="{syn["comment"]}">// Built local-first · Real-Fruit-Snacks</text>
    </g>

    <!-- Status bar (y=324..346) -->
    <rect x="0" y="324" width="660" height="22" fill="{ui["accent_fill"]}"/>
    <text x="14" y="338.5" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">{escape(footer_left)}</text>
    <text x="646" y="338.5" text-anchor="end" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="600">{escape(app_name)} · AA PASS</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "AA PASS", body, _standard_swatches(variant))


def render_terminal_preview(app_name: str, slug: str, variant: dict, shell_cmd: str = "rfs-themes verify --all") -> str:
    ui = variant["ui"]
    a = variant["ansi"]
    ansi16 = ansi_list(variant)
    from rfs_palette import contrast as cr
    ansi_bars = []
    for idx, hx in enumerate(ansi16):
        row = idx // 8
        col = idx % 8
        bx = 24 + col * 76
        by = 266 + row * 32
        txt_col = "#050507" if cr("#050507", hx) >= cr("#F4F5F8", hx) else "#F4F5F8"
        ansi_bars.append(
            f'<rect x="{bx}" y="{by}" width="68" height="22" rx="3" fill="{hx}" stroke="{ui["border"]}" stroke-width="0.8"/>'
            f'<text x="{bx + 34}" y="{by + 14}" text-anchor="middle" fill="{txt_col}" '
            f'font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">C{idx:02d}</text>'
        )

    body = f'''
    <!-- Terminal session tab bar -->
    <rect x="0" y="36" width="660" height="26" fill="{ui["rail"]}"/>
    <line x1="0" y1="62" x2="660" y2="62" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="12" y="39" width="166" height="23" rx="4" fill="{ui["bg"]}"/>
    <rect x="12" y="39" width="166" height="2" fill="{ui["accent"]}"/>
    <text x="24" y="54" fill="{ui["text"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.2" font-weight="700">1: pwsh  ~/rfs-themes</text>
    <text x="196" y="54" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.2">2: git log</text>

    <!-- Terminal body -->
    <rect x="0" y="62" width="660" height="284" fill="{ui["bg"]}"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="10.5">
      <text x="24" y="90"><tspan fill="{a["blue"]}" font-weight="700">matt@rfs</tspan><tspan fill="{ui["mute"]}">:</tspan><tspan fill="{a["cyan"]}">~/rfs-themes</tspan><tspan fill="{ui["mute"]}"> (</tspan><tspan fill="{a["magenta"]}">main</tspan><tspan fill="{ui["mute"]}">) </tspan><tspan fill="{a["brightRed"]}" font-weight="700">$</tspan><tspan fill="{ui["text"]}"> {escape(shell_cmd)}</tspan></text>
      <text x="24" y="114"><tspan fill="{a["green"]}" font-weight="700">[ok]</tspan><tspan fill="{ui["text"]}"> loaded brand/rfs.tokens.json </tspan><tspan fill="{a["yellow"]}">v2.1.0</tspan><tspan fill="{ui["mute"]}"> (Cyclorama Dawn)</tspan></text>
      <text x="24" y="136"><tspan fill="{a["cyan"]}" font-weight="700">[i] </tspan><tspan fill="{ui["text_soft"]}"> ANSI 0-15 calibrated · cursor </tspan><tspan fill="{ui["cursor"]}" font-weight="700">{ui["cursor"]}</tspan><tspan fill="{ui["mute"]}"> · selection </tspan><tspan fill="{a["blue"]}">{ui["selection_active"]}</tspan></text>
      <text x="24" y="158"><tspan fill="{a["yellow"]}" font-weight="700">[!] </tspan><tspan fill="{ui["text_soft"]}"> warning token: </tspan><tspan fill="{a["yellow"]}">{a["yellow"]}</tspan><tspan fill="{ui["mute"]}"> · diff-add </tspan><tspan fill="{a["green"]}">+142</tspan><tspan fill="{ui["mute"]}"> / </tspan><tspan fill="{a["red"]}">-18</tspan></text>
      <text x="24" y="180"><tspan fill="{a["red"]}" font-weight="700">[x] </tspan><tspan fill="{ui["text_soft"]}"> fault token: </tspan><tspan fill="{a["red"]}">{a["red"]}</tspan><tspan fill="{ui["mute"]}"> (Signal Crimson · AA verified)</tspan></text>
      <text x="24" y="206"><tspan fill="{a["blue"]}" font-weight="700">matt@rfs</tspan><tspan fill="{ui["mute"]}">:</tspan><tspan fill="{a["cyan"]}">~/rfs-themes</tspan><tspan fill="{ui["mute"]}"> </tspan><tspan fill="{a["brightRed"]}" font-weight="700">$</tspan><tspan fill="{ui["text"]}"> </tspan></text>
      <rect x="200" y="194" width="8" height="15" fill="{ui["cursor"]}"/>
    </g>

    <!-- ANSI 16 palette grid -->
    <text x="24" y="256" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700" letter-spacing="0.8">ANSI 16 PALETTE (00-07 NORMAL · 08-15 BRIGHT)</text>
    {''.join(ansi_bars)}
    '''
    swatches = [
        ("BG", ui["bg"]), ("TEXT", ui["text"]), ("CURSOR", ui["cursor"]), ("SEL", ui["selection_active"]),
        ("RED", a["red"]), ("GRN", a["green"]), ("YLW", a["yellow"]), ("BLU", a["blue"]),
        ("MAG", a["magenta"]), ("CYN", a["cyan"]),
    ]
    return _frame_shell(variant, f"[{slug}]", app_name, "ANSI 16 AA", body, swatches)


def render_cli_preview(app_name: str, slug: str, variant: dict, kind: str) -> str:
    ui, syn, a = variant["ui"], variant["syntax"], variant["ansi"]
    if kind == "prompt":
        body = f'''
        <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
        <!-- Prompt card 1: Segment pills -->
        <rect x="22" y="56" width="616" height="118" rx="8" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="36" y="78" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700" letter-spacing="0.8">PROMPT SEGMENTS · {escape(app_name.upper())}</text>

        <rect x="36" y="92" width="118" height="24" rx="4" fill="{ui["secondary_fill"]}"/>
        <text x="95" y="107.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">~/rfs-themes</text>
        <rect x="160" y="92" width="84" height="24" rx="4" fill="{ui["accent_fill"]}"/>
        <text x="202" y="107.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">git:main</text>
        <rect x="250" y="92" width="76" height="24" rx="4" fill="{ui["raised"]}" stroke="{ui["signal"]}" stroke-width="1"/>
        <text x="288" y="107.5" text-anchor="middle" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">py 3.13</text>
        <rect x="332" y="92" width="76" height="24" rx="4" fill="{ui["raised"]}" stroke="{ui["warning"]}" stroke-width="1"/>
        <text x="370" y="107.5" text-anchor="middle" fill="{ui["warning"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">rs 1.88</text>
        <rect x="540" y="92" width="82" height="24" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="581" y="107.5" text-anchor="middle" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">142ms · ok</text>

        <text x="36" y="146" font-family="ui-monospace,Consolas,monospace" font-size="11"><tspan fill="{ui["accent"]}" font-weight="700">&gt; </tspan><tspan fill="{ui["text"]}">python tools/verify-themes.py --strict</tspan></text>

        <!-- Prompt card 2: Error state + output -->
        <rect x="22" y="192" width="616" height="134" rx="8" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
        <g font-family="ui-monospace,Consolas,monospace" font-size="10">
          <text x="36" y="218"><tspan fill="{ui["signal"]}" font-weight="700">[ok]</tspan><tspan fill="{ui["text"]}"> 28 app ports · 84 variants verified</tspan></text>
          <text x="36" y="242"><tspan fill="{ui["secondary"]}" font-weight="700">[i] </tspan><tspan fill="{ui["text_soft"]}"> palette = "{escape(variant["id"])}" ({escape(variant["lx"])})</tspan></text>
          <text x="36" y="266"><tspan fill="{ui["warning"]}" font-weight="700">[!] </tspan><tspan fill="{ui["text_soft"]}"> git dirty indicator: </tspan><tspan fill="{ui["warning"]}">+3 ~1</tspan><tspan fill="{ui["mute"]}"> · duration threshold 2s</tspan></text>
          <text x="36" y="294"><tspan fill="{ui["fault"]}" font-weight="700">[x] </tspan><tspan fill="{ui["fault"]}">exit 1</tspan><tspan fill="{ui["mute"]}"> prompt glyph turns Signal Crimson ({ui["fault"]})</tspan></text>
        </g>
        '''
    elif kind == "diff":
        body = f'''
        <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
        <rect x="18" y="52" width="624" height="28" rx="5" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="30" y="70" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="10" font-weight="700">src/theme.rs</text>
        <text x="630" y="70" text-anchor="end" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">@@ -42,6 +42,7 @@ fn palette()</text>

        <rect x="18" y="88" width="624" height="240" rx="6" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
        <rect x="19" y="138" width="622" height="24" fill="{ui["diff_del_bg"]}"/>
        <rect x="19" y="162" width="622" height="24" fill="{ui["diff_del_bg"]}"/>
        <rect x="19" y="186" width="622" height="24" fill="{ui["diff_add_bg"]}"/>
        <rect x="19" y="210" width="622" height="24" fill="{ui["diff_add_bg"]}"/>
        <rect x="19" y="234" width="622" height="24" fill="{ui["diff_add_bg"]}"/>

        <g font-family="ui-monospace,Consolas,monospace" font-size="10">
          <text x="32" y="108" fill="{ui["subtle"]}"> 42   <tspan fill="{syn["keyword"]}">pub fn </tspan><tspan fill="{syn["function"]}">cyclorama_tokens</tspan><tspan fill="{syn["punctuation"]}">() -&gt; </tspan><tspan fill="{syn["type"]}">Palette </tspan><tspan fill="{syn["punctuation"]}">&#123;</tspan></text>
          <text x="32" y="130" fill="{ui["subtle"]}"> 43       <tspan fill="{syn["type"]}">Palette </tspan><tspan fill="{syn["punctuation"]}">&#123;</tspan></text>
          <text x="32" y="154"><tspan fill="{ui["fault"]}" font-weight="700">-44</tspan><tspan fill="{ui["text"]}">       danger: </tspan><tspan fill="{syn["string"]}">"#E04E39"</tspan><tspan fill="{syn["punctuation"]}">,</tspan></text>
          <text x="32" y="178"><tspan fill="{ui["fault"]}" font-weight="700">-45</tspan><tspan fill="{ui["text"]}">       border: </tspan><tspan fill="{syn["string"]}">"#1E1E24"</tspan><tspan fill="{syn["punctuation"]}">,</tspan></text>
          <text x="32" y="202"><tspan fill="{ui["signal"]}" font-weight="700">+44</tspan><tspan fill="{ui["text"]}">       danger: </tspan><tspan fill="{syn["string"]}">"{ui["fault"]}"</tspan><tspan fill="{syn["punctuation"]}">,  </tspan><tspan fill="{syn["comment"]}">// Signal Crimson</tspan></text>
          <text x="32" y="226"><tspan fill="{ui["signal"]}" font-weight="700">+45</tspan><tspan fill="{ui["text"]}">       border: </tspan><tspan fill="{syn["string"]}">"{ui["border"]}"</tspan><tspan fill="{syn["punctuation"]}">,  </tspan><tspan fill="{syn["comment"]}">// Calibrated hairline</tspan></text>
          <text x="32" y="250"><tspan fill="{ui["signal"]}" font-weight="700">+46</tspan><tspan fill="{ui["text"]}">       accent: </tspan><tspan fill="{syn["string"]}">"{ui["accent"]}"</tspan><tspan fill="{syn["punctuation"]}">,  </tspan><tspan fill="{syn["comment"]}">// {escape(variant["accentRole"])}</tspan></text>
          <text x="32" y="278" fill="{ui["subtle"]}"> 47       <tspan fill="{syn["punctuation"]}">&#125;</tspan></text>
          <text x="32" y="302" fill="{ui["subtle"]}"> 48   <tspan fill="{syn["punctuation"]}">&#125;</tspan></text>
        </g>
        '''
    else:  # fzf / bat
        body = f'''
        <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
        <!-- Search bar -->
        <rect x="20" y="52" width="620" height="32" rx="6" fill="{ui["raised"]}" stroke="{ui["accent"]}" stroke-width="1.2"/>
        <text x="34" y="72" font-family="ui-monospace,Consolas,monospace" font-size="11"><tspan fill="{ui["accent"]}" font-weight="700">&gt; </tspan><tspan fill="{ui["text"]}">cyclorama </tspan><tspan fill="{ui["mute"]}">28/84</tspan></text>

        <!-- Left match list -->
        <rect x="20" y="94" width="286" height="236" rx="6" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
        <rect x="26" y="102" width="274" height="26" rx="4" fill="{ui["selection_active"]}"/>
        <rect x="26" y="104" width="3" height="22" rx="1" fill="{ui["accent"]}"/>
        <text x="38" y="119" font-family="ui-monospace,Consolas,monospace" font-size="10" font-weight="700"><tspan fill="{ui["accent"]}">&gt; </tspan><tspan fill="{ui["text"]}">apps/vscode/</tspan><tspan fill="{ui["secondary"]}">cyclorama</tspan></text>
        <text x="38" y="148" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="10">  apps/neovim/<tspan fill="{ui["accent"]}">cyclorama</tspan>.lua</text>
        <text x="38" y="174" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="10">  apps/ghostty/<tspan fill="{ui["accent"]}">cyclorama</tspan></text>
        <text x="38" y="200" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="10">  apps/wezterm/<tspan fill="{ui["accent"]}">cyclorama</tspan>.toml</text>
        <text x="38" y="226" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="10">  apps/obsidian/theme.css</text>
        <text x="38" y="252" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="10">  apps/starship/<tspan fill="{ui["accent"]}">cyclorama</tspan>.toml</text>
        <text x="38" y="278" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="10">  apps/delta/<tspan fill="{ui["accent"]}">cyclorama</tspan>.gitconfig</text>
        <text x="38" y="308" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">28 matches · 0.4ms</text>

        <!-- Right preview pane -->
        <rect x="316" y="94" width="324" height="236" rx="6" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="330" y="116" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">PREVIEW · {escape(app_name)}</text>
        <line x1="316" y1="126" x2="640" y2="126" stroke="{ui["border"]}" stroke-width="1"/>
        <g font-family="ui-monospace,Consolas,monospace" font-size="9.5">
          <text x="330" y="148"><tspan fill="{syn["comment"]}"># Cyclorama Dawn v2.1.0</tspan></text>
          <text x="330" y="170"><tspan fill="{syn["keyword"]}">variant </tspan><tspan fill="{syn["operator"]}">= </tspan><tspan fill="{syn["string"]}">"{escape(variant["id"])}"</tspan></text>
          <text x="330" y="192"><tspan fill="{syn["keyword"]}">accent  </tspan><tspan fill="{syn["operator"]}">= </tspan><tspan fill="{syn["function"]}">"{ui["accent"]}"</tspan></text>
          <text x="330" y="214"><tspan fill="{syn["keyword"]}">steel   </tspan><tspan fill="{syn["operator"]}">= </tspan><tspan fill="{syn["type"]}">"{ui["secondary"]}"</tspan></text>
          <text x="330" y="236"><tspan fill="{syn["keyword"]}">signal  </tspan><tspan fill="{syn["operator"]}">= </tspan><tspan fill="{syn["number"]}">"{ui["signal"]}"</tspan></text>
          <text x="330" y="258"><tspan fill="{syn["keyword"]}">fault   </tspan><tspan fill="{syn["operator"]}">= </tspan><tspan fill="{syn["tag"]}">"{ui["fault"]}"</tspan></text>
          <text x="330" y="294"><tspan fill="{ui["signal"]}" font-weight="700">[ok]</tspan><tspan fill="{ui["mute"]}"> WCAG AA calibrated</tspan></text>
        </g>
        '''
    return _frame_shell(variant, f"[{slug}]", app_name, "AA PASS", body, _standard_swatches(variant))


def render_notes_preview(
    app_name: str,
    slug: str,
    variant: dict,
    tag_secondary: str = "#obsidian",
    callout_body: str = "Drop theme.css + manifest.json into .obsidian/themes/Cyclorama Dawn/",
    sidebar_title: str = "VAULT · LOCAL-FIRST",
) -> str:
    ui, syn = variant["ui"], variant["syntax"]
    sel = mix(ui["surface"], ui["accent"], 0.16 if variant["mode"] == "dark" else 0.12)
    body = f'''
    <!-- Left vault sidebar (x=0..168) -->
    <rect x="0" y="36" width="168" height="310" fill="{ui["surface"]}"/>
    <line x1="168" y1="36" x2="168" y2="346" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="14" y="58" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700" letter-spacing="0.8">{escape(sidebar_title)}</text>
    <rect x="10" y="68" width="148" height="26" rx="5" fill="{sel}"/>
    <rect x="10" y="72" width="3" height="18" rx="1" fill="{ui["accent"]}"/>
    <text x="22" y="85" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="700">Cyclorama Dawn.md</text>
    <text x="22" y="114" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Architecture.md</text>
    <text x="22" y="138" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Daily Notes / 2026</text>
    <text x="22" y="162" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Release Checklist</text>

    <!-- Mini Graph box inside sidebar -->
    <rect x="12" y="194" width="144" height="136" rx="6" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="22" y="212" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">LOCAL GRAPH</text>
    <line x1="84" y1="264" x2="46" y2="236" stroke="{ui["border_strong"]}" stroke-width="1.2"/>
    <line x1="84" y1="264" x2="128" y2="240" stroke="{ui["border_strong"]}" stroke-width="1.2"/>
    <line x1="84" y1="264" x2="54" y2="302" stroke="{ui["border_strong"]}" stroke-width="1.2"/>
    <line x1="84" y1="264" x2="124" y2="298" stroke="{ui["border_strong"]}" stroke-width="1.2"/>
    <circle cx="84" cy="264" r="7" fill="{ui["accent"]}"/>
    <circle cx="46" cy="236" r="4.5" fill="{ui["secondary"]}"/>
    <circle cx="128" cy="240" r="4.5" fill="{ui["signal"]}"/>
    <circle cx="54" cy="302" r="4.5" fill="{ui["warning"]}"/>
    <circle cx="124" cy="298" r="4.5" fill="{ui["secondary"]}"/>

    <!-- Markdown Note pane (x=168..660) -->
    <rect x="168" y="36" width="492" height="310" fill="{ui["bg"]}"/>
    <text x="194" y="72" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="20" font-weight="800">Cyclorama Dawn Knowledge Base</text>
    <rect x="194" y="84" width="66" height="19" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="227" y="96.5" text-anchor="middle" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">#brand</text>
    <rect x="268" y="84" width="76" height="19" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="306" y="96.5" text-anchor="middle" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">{escape(tag_secondary)}</text>

    <text x="194" y="128" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11.5">Linked to <tspan fill="{ui["accent"]}" font-weight="700" text-decoration="underline">[[rfs-brand v2.1.0]]</tspan> and <tspan fill="{ui["secondary"]}" font-weight="700" text-decoration="underline">[[LX 263 Lighting Cues]]</tspan>.</text>
    <text x="194" y="148" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11.5">Every heading, callout, code fence, and graph node stays AA crisp.</text>

    <!-- Callout block -->
    <rect x="194" y="166" width="440" height="58" rx="6" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="194" y="166" width="3.5" height="58" rx="1.5" fill="{ui["secondary"]}"/>
    <text x="208" y="186" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">[!note] Zero External Dependencies</text>
    <text x="208" y="206" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">{escape(callout_body)}</text>

    <!-- Inline markdown code block -->
    <rect x="194" y="240" width="440" height="84" rx="6" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.5">
      <text x="208" y="262"><tspan fill="{syn["comment"]}">```css</tspan></text>
      <text x="208" y="282"><tspan fill="{syn["keyword"]}">--background-primary</tspan><tspan fill="{syn["punctuation"]}">: </tspan><tspan fill="{syn["string"]}">{ui["bg"]}</tspan><tspan fill="{syn["punctuation"]}">;</tspan></text>
      <text x="208" y="302"><tspan fill="{syn["keyword"]}">--text-accent</tspan><tspan fill="{syn["punctuation"]}">:        </tspan><tspan fill="{syn["function"]}">{ui["accent"]}</tspan><tspan fill="{syn["punctuation"]}">;</tspan></text>
    </g>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "AA PASS", body, _standard_swatches(variant))


def render_browser_preview(
    app_name: str,
    slug: str,
    variant: dict,
    badge: str = "MV3 THEME",
    subtitle: str = "Chromium MV3 Theme · Brave · Chrome · Edge",
    pill: str = "RFS MV3",
) -> str:
    ui = variant["ui"]
    body = f'''
    <!-- Browser tab strip -->
    <rect x="0" y="36" width="660" height="32" fill="{ui["rail"]}"/>
    <path d="M 14 68 L 14 45 Q 14 40 19 40 L 182 40 Q 187 40 187 45 L 187 68 Z" fill="{ui["surface"]}"/>
    <rect x="14" y="40" width="173" height="2" fill="{ui["accent"]}"/>
    <text x="28" y="57" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10" font-weight="700">rfs-themes · Gallery</text>
    <text x="204" y="57" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">Real-Fruit-Snacks / GitHub</text>
    <text x="380" y="57" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">rfs.tools</text>

    <!-- Omnibox toolbar -->
    <rect x="0" y="68" width="660" height="38" fill="{ui["surface"]}"/>
    <line x1="0" y1="106" x2="660" y2="106" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="18" y="91" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="11">&lt;  &gt;  @</text>
    <rect x="86" y="75" width="470" height="24" rx="12" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="102" y="90.5" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">https://</text>
    <text x="152" y="90.5" fill="{ui["text"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">real-fruit-snacks.github.io/rfs-themes/</text>
    <rect x="570" y="77" width="72" height="20" rx="4" fill="{ui["accent_fill"]}"/>
    <text x="606" y="90" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">{escape(pill)}</text>

    <!-- Bookmarks bar -->
    <rect x="0" y="106" width="660" height="26" fill="{ui["surface"]}"/>
    <line x1="0" y1="132" x2="660" y2="132" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="18" y="122" fill="{ui["secondary"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5" font-weight="600">Brand Kit</text>
    <text x="86" y="122" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">GitHub</text>
    <text x="140" y="122" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">rfs.tools</text>
    <text x="200" y="122" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">PrivacyNotes</text>

    <!-- New Tab Page canvas -->
    <rect x="0" y="132" width="660" height="214" fill="{ui["bg"]}"/>
    <text x="330" y="190" text-anchor="middle" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="24" font-weight="800" letter-spacing="2">CYCLORAMA DAWN</text>
    <rect x="235" y="200" width="190" height="3" rx="1.5" fill="url(#hbeam)"/>
    <text x="330" y="224" text-anchor="middle" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="10">{escape(subtitle)}</text>

    <rect x="134" y="248" width="116" height="58" rx="8" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="192" y="274" text-anchor="middle" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="10" font-weight="700">frame</text>
    <text x="192" y="292" text-anchor="middle" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">{ui["rail"]}</text>

    <rect x="272" y="248" width="116" height="58" rx="8" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="330" y="274" text-anchor="middle" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="10" font-weight="700">toolbar</text>
    <text x="330" y="292" text-anchor="middle" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">{ui["surface"]}</text>

    <rect x="410" y="248" width="116" height="58" rx="8" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="468" y="274" text-anchor="middle" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="10" font-weight="700">ntp_bg</text>
    <text x="468" y="292" text-anchor="middle" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">{ui["bg"]}</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, badge, body, _standard_swatches(variant))


def render_chat_preview(app_name: str, slug: str, variant: dict) -> str:
    ui = variant["ui"]
    sel = mix(ui["surface"], ui["accent"], 0.16 if variant["mode"] == "dark" else 0.12)
    body = f'''
    <!-- Server rail (x=0..46) -->
    <rect x="0" y="36" width="46" height="310" fill="{ui["rail"]}"/>
    <line x1="46" y1="36" x2="46" y2="346" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="0" y="54" width="3" height="24" rx="1.5" fill="{ui["accent"]}"/>
    <rect x="11" y="52" width="24" height="24" rx="6" fill="{ui["accent_fill"]}"/>
    <text x="23" y="67.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">RFS</text>
    <circle cx="23" cy="98" r="12" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <circle cx="23" cy="130" r="12" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>

    <!-- Channel list (x=46..190) -->
    <rect x="46" y="36" width="144" height="310" fill="{ui["surface"]}"/>
    <line x1="190" y1="36" x2="190" y2="346" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="58" y="56" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="700">Real-Fruit-Snacks</text>
    <line x1="46" y1="66" x2="190" y2="66" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="58" y="84" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">CHANNELS</text>
    <rect x="52" y="92" width="132" height="24" rx="4" fill="{sel}"/>
    <text x="62" y="108" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="700"><tspan fill="{ui["accent"]}"># </tspan>themes-lab</text>
    <text x="62" y="132" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5"># releases</text>
    <text x="62" y="154" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5"># brand-tokens</text>
    <text x="62" y="176" fill="{ui["secondary"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5"># build-status</text>

    <!-- User status footer in channel rail -->
    <rect x="46" y="308" width="144" height="38" fill="{ui["rail"]}"/>
    <line x1="46" y1="308" x2="190" y2="308" stroke="{ui["border"]}" stroke-width="1"/>
    <circle cx="64" cy="327" r="9" fill="{ui["secondary_fill"]}"/>
    <circle cx="71" cy="334" r="3.5" fill="{ui["signal"]}"/>
    <text x="80" y="325" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5" font-weight="700">matt</text>
    <text x="80" y="337" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8">Online · LX 263</text>

    <!-- Chat area (x=190..660) -->
    <rect x="190" y="36" width="470" height="310" fill="{ui["bg"]}"/>
    <rect x="190" y="36" width="470" height="30" fill="{ui["surface"]}"/>
    <line x1="190" y1="66" x2="660" y2="66" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="206" y="55" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="700"><tspan fill="{ui["accent"]}"># </tspan>themes-lab</text>

    <!-- Message 1 -->
    <circle cx="216" cy="96" r="13" fill="{ui["accent_fill"]}"/>
    <text x="238" y="92" font-family="system-ui,-apple-system,sans-serif" font-size="10.5"><tspan fill="{ui["accent"]}" font-weight="700">RFS-Bot</tspan><tspan fill="{ui["mute"]}" font-size="8.5">  Today at 20:55</tspan></text>
    <text x="238" y="109" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Shipped <tspan fill="{ui["secondary"]}" font-weight="600">Cyclorama Dawn v2.1.0</tspan> for Vencord &amp; BetterDiscord.</text>

    <!-- Embed card -->
    <rect x="238" y="122" width="390" height="72" rx="6" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="238" y="122" width="3.5" height="72" rx="1.5" fill="{ui["accent"]}"/>
    <text x="252" y="142" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="700">rfs-themes · {escape(variant["name"])}</text>
    <text x="252" y="160" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">bg: {ui["bg"]}  ·  accent: {ui["accent"]}  ·  status: AA PASS</text>
    <rect x="252" y="170" width="76" height="16" rx="3" fill="{ui["raised"]}" stroke="{ui["signal"]}" stroke-width="0.9"/>
    <text x="290" y="181" text-anchor="middle" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">[ok] verified</text>

    <!-- Message 2 -->
    <circle cx="216" cy="226" r="13" fill="{ui["secondary_fill"]}"/>
    <text x="238" y="222" font-family="system-ui,-apple-system,sans-serif" font-size="10.5"><tspan fill="{ui["secondary"]}" font-weight="700">matt</tspan><tspan fill="{ui["mute"]}" font-size="8.5">  Today at 20:56</tspan></text>
    <text x="238" y="239" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Clean contrast on every panel — zero washed-out grays.</text>

    <!-- Chat composer -->
    <rect x="206" y="294" width="434" height="34" rx="7" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="222" y="315" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Message #themes-lab</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "CSS THEME", body, _standard_swatches(variant))


def render_utility_preview(
    app_name: str,
    slug: str,
    variant: dict,
    kind: str,
    launcher_shortcut: str = "Alt+Space",
    launcher_format: str = "WPF XAML",
) -> str:
    ui = variant["ui"]
    sel = mix(ui["surface"], ui["accent"], 0.16 if variant["mode"] == "dark" else 0.12)
    if kind == "launcher":
        body = f'''
        <!-- Desktop stage backdrop -->
        <rect x="0" y="36" width="660" height="310" fill="{ui["rail"]}"/>
        <!-- Centered Flow Launcher spotlight window -->
        <rect x="70" y="64" width="520" height="252" rx="10" fill="{ui["bg"]}" stroke="{ui["border_strong"]}" stroke-width="1.2"/>
        <rect x="70" y="64" width="520" height="3" rx="1" fill="url(#hbeam)"/>
        <!-- Query input -->
        <rect x="86" y="80" width="488" height="38" rx="6" fill="{ui["raised"]}" stroke="{ui["accent"]}" stroke-width="1.2"/>
        <text x="104" y="104" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="15" font-weight="600">rfs-themes</text>
        <rect x="190" y="90" width="2" height="18" fill="{ui["accent"]}"/>
        <text x="560" y="103" text-anchor="end" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">{escape(launcher_shortcut)}</text>

        <!-- Selected result -->
        <rect x="86" y="130" width="488" height="44" rx="6" fill="{sel}"/>
        <rect x="86" y="135" width="3.5" height="34" rx="1.5" fill="{ui["accent"]}"/>
        <rect x="102" y="140" width="24" height="24" rx="5" fill="{ui["accent_fill"]}"/>
        <text x="114" y="155.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">RFS</text>
        <text x="138" y="149" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11.5" font-weight="700">Cyclorama Dawn Theme Gallery</text>
        <text x="138" y="165" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">https://real-fruit-snacks.github.io/rfs-themes/</text>
        <text x="562" y="156" text-anchor="end" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Enter</text>

        <!-- Result 2 -->
        <rect x="102" y="188" width="24" height="24" rx="5" fill="{ui["secondary_fill"]}"/>
        <text x="138" y="198" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600">Windows Terminal — settings.json</text>
        <text x="138" y="213" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">apps/windows-terminal/schemes.json</text>

        <!-- Result 3 -->
        <rect x="102" y="236" width="24" height="24" rx="5" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="138" y="246" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600">Screen Mark — Capture Region</text>
        <text x="138" y="261" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">Local app · Cyclorama Dawn v2.1.0</text>

        <!-- Footer hint -->
        <line x1="70" y1="286" x2="590" y2="286" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="86" y="304" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">{escape(launcher_format)} · {escape(variant["name"])}</text>
        <text x="574" y="304" text-anchor="end" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">[ok] AA PASS</text>
        '''
    else:  # qbittorrent
        body = f'''
        <!-- Sidebar filters (x=0..150) -->
        <rect x="0" y="36" width="150" height="286" fill="{ui["surface"]}"/>
        <line x1="150" y1="36" x2="150" y2="322" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="14" y="56" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">STATUS</text>
        <rect x="10" y="64" width="130" height="24" rx="4" fill="{sel}"/>
        <text x="20" y="80" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="700">All (4)</text>
        <text x="20" y="106" fill="{ui["signal"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Seeding (2)</text>
        <text x="20" y="128" fill="{ui["secondary"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Downloading (1)</text>
        <text x="20" y="150" fill="{ui["warning"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">Paused (1)</text>
        <text x="14" y="184" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">PORT SYNC</text>
        <rect x="12" y="194" width="126" height="22" rx="4" fill="{ui["raised"]}" stroke="{ui["signal"]}" stroke-width="1"/>
        <text x="75" y="208.5" text-anchor="middle" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">Port 51037 OK</text>

        <!-- Transfer table (x=150..660) -->
        <rect x="150" y="36" width="510" height="286" fill="{ui["bg"]}"/>
        <rect x="150" y="36" width="510" height="26" fill="{ui["rail"]}"/>
        <line x1="150" y1="62" x2="660" y2="62" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="164" y="53" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">NAME</text>
        <text x="410" y="53" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">PROGRESS</text>
        <text x="560" y="53" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">STATUS</text>

        <!-- Row 1 selected -->
        <rect x="150" y="62" width="510" height="34" fill="{sel}"/>
        <text x="164" y="83" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="600">ubuntu-24.04.2-desktop-amd64.iso</text>
        <rect x="410" y="74" width="126" height="10" rx="3" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.8"/>
        <rect x="410" y="74" width="126" height="10" rx="3" fill="{ui["signal"]}"/>
        <text x="560" y="83" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Seeding</text>

        <!-- Row 2 -->
        <rect x="150" y="96" width="510" height="34" fill="{ui["bg"]}"/>
        <text x="164" y="117" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">debian-12.9.0-amd64-netinst.iso</text>
        <rect x="410" y="108" width="126" height="10" rx="3" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.8"/>
        <rect x="410" y="108" width="84" height="10" rx="3" fill="{ui["accent"]}"/>
        <text x="560" y="117" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">66.7%</text>

        <!-- Row 3 -->
        <rect x="150" y="130" width="510" height="34" fill="{ui["surface"]}"/>
        <text x="164" y="151" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">archlinux-2026.11.01-x86_64.iso</text>
        <rect x="410" y="142" width="126" height="10" rx="3" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.8"/>
        <rect x="410" y="142" width="126" height="10" rx="3" fill="{ui["signal"]}"/>
        <text x="560" y="151" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Seeding</text>

        <!-- Row 4 -->
        <rect x="150" y="164" width="510" height="34" fill="{ui["bg"]}"/>
        <text x="164" y="185" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5">fedora-workstation-live-43.iso</text>
        <rect x="410" y="176" width="126" height="10" rx="3" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.8"/>
        <rect x="410" y="176" width="42" height="10" rx="3" fill="{ui["warning"]}"/>
        <text x="560" y="185" fill="{ui["warning"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Paused</text>

        <!-- Bottom transfer status bar -->
        <rect x="0" y="322" width="660" height="24" fill="{ui["rail"]}"/>
        <line x1="0" y1="322" x2="660" y2="322" stroke="{ui["border"]}" stroke-width="1"/>
        <text x="14" y="337" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">DHT: 312 nodes</text>
        <text x="646" y="337" text-anchor="end" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">DL 18.4 MiB/s  ·  UL 6.2 MiB/s</text>
        '''
    return _frame_shell(variant, f"[{slug}]", app_name, "AA PASS", body, _standard_swatches(variant))


def render_windows_preview(
    app_name: str,
    slug: str,
    variant: dict,
    accent_palette: list[str] | None = None,
    colorization_hex: str | None = None,
) -> str:
    ui = variant["ui"]
    vid = variant["id"]
    is_dark = variant["mode"] == "dark"
    mode_text = "Dark" if is_dark else "Light"
    sel = mix(ui["surface"], ui["accent"], 0.16 if is_dark else 0.12)

    if accent_palette is None:
        accent_palette = [
            ui["accent_hover"], ui["accent"], ui["accent_vivid"], ui["accent_fill"],
            ui["accent_fill_hover"], ui["secondary"], ui["secondary_vivid"], ui["secondary_fill"],
        ]
    active_hex = (colorization_hex or ui["accent_vivid"]).upper()

    if vid == "cyclorama-dawn":
        floor_stops = (
            f'<stop offset="0%" stop-color="{ui["secondary_vivid"]}"/>'
            f'<stop offset="24%" stop-color="{ui["steel_wash"]}"/>'
            f'<stop offset="50%" stop-color="{ui["bg"]}"/>'
            f'<stop offset="76%" stop-color="{ui["beacon_wash"]}"/>'
            f'<stop offset="100%" stop-color="{ui["accent_vivid"]}"/>'
        )
        floor_opacity = "0.52"
    elif vid == "cyclorama-steel":
        floor_stops = (
            f'<stop offset="0%" stop-color="{ui["steel_wash"]}"/>'
            f'<stop offset="50%" stop-color="{ui["accent_vivid"]}"/>'
            f'<stop offset="100%" stop-color="{ui["accent_fill"]}"/>'
        )
        floor_opacity = "0.52"
    else:
        floor_stops = (
            f'<stop offset="0%" stop-color="{ui["steel_wash"]}"/>'
            f'<stop offset="50%" stop-color="{ui["bg"]}"/>'
            f'<stop offset="100%" stop-color="{ui["beacon_wash"]}"/>'
        )
        floor_opacity = "0.92"

    slot_labels = ("L3", "L2", "L1", "ACC", "D1", "D2", "D3", "CMP")
    pal_cells = []
    for idx, hx in enumerate(accent_palette[:8]):
        px = 216 + idx * 42
        pal_cells.append(
            f'<rect x="{px}" y="226" width="36" height="18" rx="3" fill="{hx}" stroke="{ui["border"]}" stroke-width="0.8"/>'
            f'<text x="{px + 18}" y="256" text-anchor="middle" fill="{ui["mute"]}" '
            f'font-family="ui-monospace,Consolas,monospace" font-size="7.5" font-weight="700">{slot_labels[idx]}</text>'
        )

    toggle_x = 516 if is_dark else 532
    taskbar_bg = ui["rail"]
    taskbar_icon_bg = ui["surface"] if is_dark else ui["raised"]

    body = f'''
    <defs>
      <linearGradient id="win-floor-h" x1="0%" y1="0%" x2="100%" y2="0%">
        {floor_stops}
      </linearGradient>
      <linearGradient id="win-floor-v" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
        <stop offset="45%" stop-color="#FFFFFF" stop-opacity="0.18"/>
        <stop offset="100%" stop-color="#FFFFFF" stop-opacity="1"/>
      </linearGradient>
      <mask id="win-floor-mask">
        <rect x="0" y="178" width="660" height="134" fill="url(#win-floor-v)"/>
      </mask>
      <clipPath id="win-settings-clip">
        <rect x="84" y="52" width="492" height="244" rx="8"/>
      </clipPath>
    </defs>

    <!-- Desktop Cyclorama wallpaper stage (y=36..312) -->
    <rect x="0" y="36" width="660" height="276" fill="{ui["bg"]}"/>
    <rect x="0" y="178" width="660" height="134" fill="url(#win-floor-h)" fill-opacity="{floor_opacity}" mask="url(#win-floor-mask)"/>
    <rect x="0" y="310" width="660" height="2" fill="url(#hbeam)" fill-opacity="0.45"/>

    <!-- Windows 11 Settings: Personalization > Colors window (clipped to rx=8) -->
    <g clip-path="url(#win-settings-clip)">
      <rect x="84" y="52" width="492" height="244" fill="{ui["surface"]}"/>
      <!-- Settings title bar -->
      <rect x="84" y="52" width="492" height="26" fill="{ui["rail"]}"/>
      <line x1="84" y1="78" x2="576" y2="78" stroke="{ui["border"]}" stroke-width="1"/>
      <text x="98" y="69" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5" font-weight="600">Settings  &gt;  Personalization  &gt;  Colors</text>
      <!-- Win11 window controls (minimize, maximize, close) -->
      <line x1="518" y1="65" x2="526" y2="65" stroke="{ui["mute"]}" stroke-width="1.2"/>
      <rect x="537" y="61" width="7" height="7" fill="none" stroke="{ui["mute"]}" stroke-width="1.1"/>
      <path d="M 556 61 L 563 68 M 563 61 L 556 68" stroke="{ui["mute"]}" stroke-width="1.2"/>

      <!-- Settings left navigation rail -->
      <rect x="84" y="78" width="117" height="218" fill="{ui["rail"]}"/>
      <line x1="201" y1="78" x2="201" y2="296" stroke="{ui["border"]}" stroke-width="1"/>
      <text x="98" y="100" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">Background</text>
      <rect x="92" y="109" width="102" height="24" rx="4" fill="{sel}"/>
      <rect x="92" y="114" width="3" height="14" rx="1.5" fill="{ui["accent"]}"/>
      <text x="103" y="124.5" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5" font-weight="700">Colors</text>
      <text x="98" y="149" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">Themes</text>
      <text x="98" y="171" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.5">Taskbar</text>
      <rect x="94" y="256" width="96" height="24" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
      <text x="142" y="271.5" text-anchor="middle" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">backup.reg OK</text>

      <!-- Settings right pane: Mode & Active Accent -->
      <rect x="216" y="90" width="346" height="44" rx="6" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
      <text x="228" y="108" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10" font-weight="700">Choose your mode</text>
      <text x="228" y="123" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">{escape(variant["name"])} · {mode_text} · Transparency ON</text>
      <rect x="512" y="103" width="36" height="18" rx="9" fill="{ui["accent_fill"]}"/>
      <circle cx="{toggle_x + 5}" cy="112" r="6" fill="#FFFFFF"/>

      <!-- Active Accent Color pill card -->
      <rect x="216" y="142" width="346" height="54" rx="6" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
      <rect x="228" y="153" width="32" height="32" rx="6" fill="{active_hex}" stroke="{ui["border_strong"]}" stroke-width="0.9"/>
      <text x="270" y="166" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10" font-weight="700">Accent color  ·  {escape(variant["accentRole"])}</text>
      <text x="270" y="182" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">Colorization {active_hex} · Oklab 1080p + 4K</text>
      <rect x="488" y="158" width="62" height="22" rx="4" fill="{ui["accent_fill"]}"/>
      <text x="519" y="172.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">ACTIVE</text>

      <!-- 8-slot Windows 11 AccentPalette strip -->
      <text x="216" y="216" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700" letter-spacing="0.6">EXPLORER ACCENTPALETTE (8 SLOTS · 32 BYTES)</text>
      {''.join(pal_cells)}
      <text x="216" y="278" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">Theme: {escape(variant["name"])}.theme  ·  Taskbar: Matte {mode_text}</text>
    </g>
    <rect x="84" y="52" width="492" height="244" rx="8" fill="none" stroke="{ui["border_strong"]}" stroke-width="1"/>

    <!-- Matte Windows 11 Centered Taskbar (y=312..346) -->
    <rect x="0" y="312" width="660" height="34" fill="{taskbar_bg}"/>
    <line x1="0" y1="312" x2="660" y2="312" stroke="{ui["border"]}" stroke-width="1"/>

    <!-- Centered Taskbar App Icons -->
    <!-- Start 4-pane logo -->
    <rect x="242" y="318" width="22" height="22" rx="4" fill="{taskbar_icon_bg}" stroke="{ui["border"]}" stroke-width="0.8"/>
    <rect x="248" y="324" width="4.5" height="4.5" rx="0.6" fill="{ui["secondary"]}"/>
    <rect x="253.5" y="324" width="4.5" height="4.5" rx="0.6" fill="{ui["secondary"]}"/>
    <rect x="248" y="329.5" width="4.5" height="4.5" rx="0.6" fill="{ui["secondary"]}"/>
    <rect x="253.5" y="329.5" width="4.5" height="4.5" rx="0.6" fill="{ui["secondary"]}"/>

    <!-- Terminal icon (running dot) -->
    <rect x="272" y="318" width="22" height="22" rx="4" fill="{taskbar_icon_bg}" stroke="{ui["border"]}" stroke-width="0.8"/>
    <text x="283" y="332" text-anchor="middle" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">&gt;_</text>
    <rect x="280" y="341.5" width="6" height="2" rx="1" fill="{ui["secondary"]}"/>

    <!-- Code editor icon (running dot) -->
    <rect x="302" y="318" width="22" height="22" rx="4" fill="{taskbar_icon_bg}" stroke="{ui["border"]}" stroke-width="0.8"/>
    <text x="313" y="332" text-anchor="middle" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">&#123;&#125;</text>
    <rect x="310" y="341.5" width="6" height="2" rx="1" fill="{ui["secondary"]}"/>

    <!-- Settings icon (ACTIVE with wide Accent underline pill!) -->
    <rect x="332" y="317" width="24" height="24" rx="4" fill="{ui["raised"]}" stroke="{ui["border_strong"]}" stroke-width="0.9"/>
    <circle cx="344" cy="329" r="5" fill="none" stroke="{ui["accent"]}" stroke-width="1.8"/>
    <circle cx="344" cy="329" r="1.8" fill="{ui["accent"]}"/>
    <rect x="337" y="341.5" width="14" height="2.4" rx="1.2" fill="{ui["accent"]}"/>

    <!-- Browser icon -->
    <rect x="364" y="318" width="22" height="22" rx="4" fill="{taskbar_icon_bg}" stroke="{ui["border"]}" stroke-width="0.8"/>
    <circle cx="375" cy="329" r="5" fill="none" stroke="{ui["mute"]}" stroke-width="1.3"/>
    <rect x="372" y="341.5" width="6" height="2" rx="1" fill="{ui["mute"]}"/>

    <!-- Explorer icon -->
    <rect x="394" y="318" width="22" height="22" rx="4" fill="{taskbar_icon_bg}" stroke="{ui["border"]}" stroke-width="0.8"/>
    <rect x="399" y="325" width="12" height="8" rx="1.5" fill="none" stroke="{ui["warning"]}" stroke-width="1.3"/>

    <!-- System tray right -->
    <text x="646" y="328" text-anchor="end" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">21:00</text>
    <text x="646" y="339" text-anchor="end" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="7.5">{escape(variant["lx"])} · WIN11</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "WIN11 26H2", body, _standard_swatches(variant))


def render_multiplexer_preview(app_name: str, slug: str, variant: dict) -> str:
    """Split-pane terminal multiplexer preview (tmux, Zellij)."""
    ui, syn, a = variant["ui"], variant["syntax"], variant["ansi"]
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <!-- Left active pane (x=14..382, y=46..314) -->
    <rect x="14" y="46" width="368" height="268" rx="6" fill="{ui["code_bg"]}" stroke="{ui["accent"]}" stroke-width="1.6"/>
    <rect x="24" y="39" width="122" height="14" rx="3" fill="{ui["accent_fill"]}"/>
    <text x="85" y="49" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">pane 0 · active</text>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.5">
      <text x="26" y="74"><tspan fill="{a["blue"]}" font-weight="700">kali@lab</tspan><tspan fill="{ui["mute"]}">:</tspan><tspan fill="{a["cyan"]}">~/rfs-themes</tspan><tspan fill="{a["brightRed"]}" font-weight="700"> $</tspan><tspan fill="{ui["text"]}"> cargo test</tspan></text>
      <text x="26" y="96"><tspan fill="{syn["comment"]}">   Compiling cyclorama-core v2.3.2</tspan></text>
      <text x="26" y="118"><tspan fill="{a["green"]}" font-weight="700">[ok]</tspan><tspan fill="{ui["text"]}"> test contrast::wcag_aa ... </tspan><tspan fill="{a["green"]}">ok</tspan></text>
      <text x="26" y="140"><tspan fill="{a["green"]}" font-weight="700">[ok]</tspan><tspan fill="{ui["text"]}"> test tokens::oklab_sync ... </tspan><tspan fill="{a["green"]}">ok</tspan></text>
      <text x="26" y="162"><tspan fill="{a["yellow"]}" font-weight="700">[i] </tspan><tspan fill="{ui["text_soft"]}"> 168 variants · 0 warnings</tspan></text>
      <rect x="24" y="182" width="348" height="22" rx="3" fill="{ui["selection_active"]}"/>
      <text x="30" y="196.5" fill="{ui["text"]}" font-weight="700">COPY MODE  [42/128]  selection active</text>
      <text x="26" y="228"><tspan fill="{a["blue"]}" font-weight="700">kali@lab</tspan><tspan fill="{ui["mute"]}">:</tspan><tspan fill="{a["cyan"]}">~/rfs-themes</tspan><tspan fill="{a["brightRed"]}" font-weight="700"> $</tspan></text>
      <rect x="172" y="217" width="7" height="14" fill="{ui["cursor"]}"/>
    </g>

    <!-- Right top inactive pane (x=392..646, y=46..176) -->
    <rect x="392" y="46" width="254" height="130" rx="6" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="404" y="64" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">pane 1 · git status</text>
    <line x1="392" y1="72" x2="646" y2="72" stroke="{ui["border"]}" stroke-width="1"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.2">
      <text x="404" y="92" fill="{a["blue"]}">On branch main</text>
      <text x="404" y="112"><tspan fill="{a["green"]}" font-weight="700">M </tspan><tspan fill="{ui["text_soft"]}">tools/build_all.py</tspan></text>
      <text x="404" y="132"><tspan fill="{a["green"]}" font-weight="700">A </tspan><tspan fill="{ui["text_soft"]}">apps/{escape(slug)}/themes.json</tspan></text>
      <text x="404" y="152"><tspan fill="{a["yellow"]}" font-weight="700">?? </tspan><tspan fill="{ui["mute"]}">CHANGELOG.md</tspan></text>
    </g>

    <!-- Right bottom inactive pane (x=392..646, y=184..314) -->
    <rect x="392" y="184" width="254" height="130" rx="6" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="404" y="202" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">pane 2 · system log</text>
    <line x1="392" y1="210" x2="646" y2="210" stroke="{ui["border"]}" stroke-width="1"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9">
      <text x="404" y="230"><tspan fill="{ui["subtle"]}">21:02</tspan> <tspan fill="{a["green"]}">OK</tspan> <tspan fill="{ui["text_soft"]}">ssh tunnel ready</tspan></text>
      <text x="404" y="250"><tspan fill="{ui["subtle"]}">21:03</tspan> <tspan fill="{a["cyan"]}">RX</tspan> <tspan fill="{ui["text_soft"]}">12.4 MB/s · 0 drop</tspan></text>
      <text x="404" y="270"><tspan fill="{ui["subtle"]}">21:04</tspan> <tspan fill="{a["yellow"]}">WARN</tspan> <tspan fill="{ui["text_soft"]}">cert expires 14d</tspan></text>
      <text x="404" y="290"><tspan fill="{ui["subtle"]}">21:05</tspan> <tspan fill="{a["red"]}">ERR</tspan> <tspan fill="{ui["mute"]}">retry queued</tspan></text>
    </g>

    <!-- Bottom multiplexer status bar (y=322..346) -->
    <rect x="0" y="322" width="660" height="24" fill="{ui["rail"]}"/>
    <line x1="0" y1="322" x2="660" y2="322" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="0" y="322" width="84" height="24" fill="{ui["accent_fill"]}"/>
    <text x="42" y="337.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">{escape(slug.upper())}</text>
    <rect x="90" y="325" width="96" height="18" rx="3" fill="{ui["secondary_fill"]}"/>
    <text x="138" y="337" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8.8" font-weight="700">1:workspace*</text>
    <text x="200" y="337" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.8">2:build</text>
    <text x="256" y="337" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.8">3:ssh</text>
    <text x="646" y="337" text-anchor="end" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.8"><tspan fill="{ui["signal"]}">rfs-lab</tspan> · {escape(variant["lx"])}</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "MUX AA", body, _standard_swatches(variant))


def render_btop_preview(app_name: str, slug: str, variant: dict) -> str:
    """btop++ system monitor preview with CPU/MEM/NET/PROC boxes."""
    ui = variant["ui"]
    sel = mix(ui["surface"], ui["accent"], 0.18 if variant["mode"] == "dark" else 0.13)
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <!-- CPU Box (top full width) -->
    <rect x="14" y="48" width="632" height="104" rx="5" fill="{ui["surface"]}" stroke="{ui["accent"]}" stroke-width="1.2"/>
    <rect x="26" y="42" width="76" height="13" fill="{ui["bg"]}"/>
    <text x="30" y="51.5" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">cpu · 38%</text>
    <text x="634" y="66" text-anchor="end" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">54°C · 4.2 GHz · load 1.18</text>
    <!-- CPU sparkline polyline -->
    <polyline fill="none" stroke="{ui["signal"]}" stroke-width="1.8" points="26,136 52,124 78,128 104,110 130,118 156,96 182,102 208,86 234,94 260,78 286,92 312,104 338,88 364,74 390,90 416,108 442,96 468,84"/>
    <polyline fill="none" stroke="{ui["accent"]}" stroke-width="1.4" stroke-dasharray="3,2" points="26,142 78,136 130,130 182,120 234,114 286,118 338,106 390,112 442,108 468,98"/>
    <!-- Core meters on right of CPU box -->
    <g font-family="ui-monospace,Consolas,monospace" font-size="8.2">
      <text x="488" y="84" fill="{ui["text_soft"]}">C0</text><rect x="506" y="77" width="122" height="8" rx="2" fill="{ui["raised"]}"/><rect x="506" y="77" width="72" height="8" rx="2" fill="{ui["signal"]}"/>
      <text x="488" y="102" fill="{ui["text_soft"]}">C1</text><rect x="506" y="95" width="122" height="8" rx="2" fill="{ui["raised"]}"/><rect x="506" y="95" width="92" height="8" rx="2" fill="{ui["warning"]}"/>
      <text x="488" y="120" fill="{ui["text_soft"]}">C2</text><rect x="506" y="113" width="122" height="8" rx="2" fill="{ui["raised"]}"/><rect x="506" y="113" width="54" height="8" rx="2" fill="{ui["secondary"]}"/>
      <text x="488" y="138" fill="{ui["text_soft"]}">C3</text><rect x="506" y="131" width="122" height="8" rx="2" fill="{ui["raised"]}"/><rect x="506" y="131" width="104" height="8" rx="2" fill="{ui["fault"]}"/>
    </g>

    <!-- MEM Box (bottom left top) -->
    <rect x="14" y="162" width="260" height="84" rx="5" fill="{ui["surface"]}" stroke="{ui["signal"]}" stroke-width="1.1"/>
    <rect x="26" y="156" width="84" height="13" fill="{ui["bg"]}"/>
    <text x="30" y="165.5" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">mem · 32 GiB</text>
    <g font-family="ui-monospace,Consolas,monospace" font-size="8.5">
      <text x="26" y="185" fill="{ui["text_soft"]}">Used   14.2G</text><rect x="114" y="178" width="146" height="8" rx="2" fill="{ui["raised"]}"/><rect x="114" y="178" width="84" height="8" rx="2" fill="{ui["accent"]}"/>
      <text x="26" y="205" fill="{ui["text_soft"]}">Cache   8.6G</text><rect x="114" y="198" width="146" height="8" rx="2" fill="{ui["raised"]}"/><rect x="114" y="198" width="56" height="8" rx="2" fill="{ui["secondary"]}"/>
      <text x="26" y="225" fill="{ui["text_soft"]}">Free    9.2G</text><rect x="114" y="218" width="146" height="8" rx="2" fill="{ui["raised"]}"/><rect x="114" y="218" width="64" height="8" rx="2" fill="{ui["signal"]}"/>
    </g>

    <!-- NET Box (bottom left bottom) -->
    <rect x="14" y="256" width="260" height="80" rx="5" fill="{ui["surface"]}" stroke="{ui["secondary"]}" stroke-width="1.1"/>
    <rect x="26" y="250" width="90" height="13" fill="{ui["bg"]}"/>
    <text x="30" y="259.5" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">net · eth0</text>
    <text x="26" y="280" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">DN  42.8 MiB/s</text>
    <polyline fill="none" stroke="{ui["secondary"]}" stroke-width="1.5" points="128,284 150,276 172,280 194,268 216,274 238,266 260,272"/>
    <text x="26" y="314" fill="{ui["magenta"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">UP   8.4 MiB/s</text>
    <polyline fill="none" stroke="{ui["magenta"]}" stroke-width="1.5" points="128,318 150,312 172,315 194,306 216,310 238,308 260,312"/>

    <!-- PROC Box (bottom right) -->
    <rect x="284" y="162" width="362" height="174" rx="5" fill="{ui["surface"]}" stroke="{ui["cyan"]}" stroke-width="1.1"/>
    <rect x="296" y="156" width="84" height="13" fill="{ui["bg"]}"/>
    <text x="300" y="165.5" fill="{ui["cyan"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">proc · filter</text>
    <g font-family="ui-monospace,Consolas,monospace">
      <text x="296" y="185" fill="{ui["mute"]}" font-size="8.2" font-weight="700">PID</text>
      <text x="342" y="185" fill="{ui["mute"]}" font-size="8.2" font-weight="700">PROGRAM</text>
      <text x="536" y="185" text-anchor="end" fill="{ui["mute"]}" font-size="8.2" font-weight="700">MEM</text>
      <text x="634" y="185" text-anchor="end" fill="{ui["mute"]}" font-size="8.2" font-weight="700">CPU%</text>
      <rect x="290" y="193" width="350" height="22" rx="3" fill="{sel}"/>
      <text x="296" y="207.5" fill="{ui["text"]}" font-size="9" font-weight="700">4102</text><text x="342" y="207.5" fill="{ui["text"]}" font-size="9" font-weight="700">rust-analyzer</text><text x="536" y="207.5" text-anchor="end" fill="{ui["text"]}" font-size="9" font-weight="700">1.8G</text><text x="634" y="207.5" text-anchor="end" fill="{ui["accent"]}" font-size="9" font-weight="700">18.4%</text>
      <text x="296" y="232" fill="{ui["text_soft"]}" font-size="9">3819</text><text x="342" y="232" fill="{ui["text_soft"]}" font-size="9">nvim</text><text x="536" y="232" text-anchor="end" fill="{ui["text_soft"]}" font-size="9">142M</text><text x="634" y="232" text-anchor="end" fill="{ui["signal"]}" font-size="9">4.2%</text>
      <text x="296" y="254" fill="{ui["text_soft"]}" font-size="9">2044</text><text x="342" y="254" fill="{ui["text_soft"]}" font-size="9">ghostty</text><text x="536" y="254" text-anchor="end" fill="{ui["text_soft"]}" font-size="9">210M</text><text x="634" y="254" text-anchor="end" fill="{ui["text_soft"]}" font-size="9">2.1%</text>
      <text x="296" y="276" fill="{ui["mute"]}" font-size="9">1892</text><text x="342" y="276" fill="{ui["mute"]}" font-size="9">wireshark</text><text x="536" y="276" text-anchor="end" fill="{ui["mute"]}" font-size="9">384M</text><text x="634" y="276" text-anchor="end" fill="{ui["mute"]}" font-size="9">1.6%</text>
      <text x="296" y="298" fill="{ui["mute"]}" font-size="9">0914</text><text x="342" y="298" fill="{ui["mute"]}" font-size="9">tmux: server</text><text x="536" y="298" text-anchor="end" fill="{ui["mute"]}" font-size="9">24M</text><text x="634" y="298" text-anchor="end" fill="{ui["mute"]}" font-size="9">0.3%</text>
      <text x="296" y="324" fill="{ui["accent"]}" font-size="8.2">[m]em · [c]pu · [t]ree · [f]ilter · [q]uit</text>
    </g>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "BTOP THEME", body, _standard_swatches(variant))


def render_lazygit_preview(app_name: str, slug: str, variant: dict) -> str:
    """lazygit multi-panel Git TUI preview."""
    ui, syn = variant["ui"], variant["syntax"]
    sel = mix(ui["surface"], ui["accent"], 0.16 if variant["mode"] == "dark" else 0.12)
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <!-- Left column panels (x=14..232) -->
    <!-- Files panel (ACTIVE) -->
    <rect x="14" y="48" width="218" height="128" rx="5" fill="{ui["surface"]}" stroke="{ui["accent"]}" stroke-width="1.6"/>
    <rect x="24" y="41" width="66" height="13" fill="{ui["bg"]}"/>
    <text x="28" y="51" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">[2]-Files</text>
    <rect x="20" y="60" width="206" height="22" rx="3" fill="{sel}"/>
    <text x="28" y="74.5" font-family="ui-monospace,Consolas,monospace" font-size="9.2" font-weight="700"><tspan fill="{ui["signal"]}">M </tspan><tspan fill="{ui["text"]}">tools/build_all.py</tspan></text>
    <text x="28" y="98" font-family="ui-monospace,Consolas,monospace" font-size="9.2"><tspan fill="{ui["fault"]}"> M</tspan><tspan fill="{ui["text_soft"]}"> docs/PORTS.md</tspan></text>
    <text x="28" y="120" font-family="ui-monospace,Consolas,monospace" font-size="9.2"><tspan fill="{ui["signal"]}">A </tspan><tspan fill="{ui["text_soft"]}">apps/lazygit/config.yml</tspan></text>
    <text x="28" y="142" font-family="ui-monospace,Consolas,monospace" font-size="9.2"><tspan fill="{ui["warning"]}">??</tspan><tspan fill="{ui["mute"]}"> CHANGELOG.md</tspan></text>

    <!-- Local branches -->
    <rect x="14" y="186" width="218" height="66" rx="5" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="24" y="179" width="84" height="13" fill="{ui["bg"]}"/>
    <text x="28" y="189" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">[3]-Branches</text>
    <text x="26" y="210" font-family="ui-monospace,Consolas,monospace" font-size="9.2"><tspan fill="{ui["signal"]}" font-weight="700">* </tspan><tspan fill="{ui["text"]}">main</tspan> <tspan fill="{ui["secondary"]}">↑2</tspan></text>
    <text x="26" y="232" font-family="ui-monospace,Consolas,monospace" font-size="9.2" fill="{ui["mute"]}">  feat/v1.1-ports</text>

    <!-- Commits -->
    <rect x="14" y="262" width="218" height="62" rx="5" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="24" y="255" width="76" height="13" fill="{ui["bg"]}"/>
    <text x="28" y="265" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">[4]-Commits</text>
    <text x="26" y="286" font-family="ui-monospace,Consolas,monospace" font-size="8.8"><tspan fill="{ui["accent"]}">ba233c0</tspan> <tspan fill="{ui["text_soft"]}">Add 28 new ports</tspan></text>
    <text x="26" y="306" font-family="ui-monospace,Consolas,monospace" font-size="8.8"><tspan fill="{ui["secondary"]}">79c227e</tspan> <tspan fill="{ui["mute"]}">Sync brand v2.3.2</tspan></text>

    <!-- Right diff pane (x=242..646) -->
    <rect x="242" y="48" width="404" height="276" rx="5" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="254" y="41" width="136" height="13" fill="{ui["bg"]}"/>
    <text x="258" y="51" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">Unstaged · diff</text>
    <rect x="244" y="106" width="400" height="22" fill="{ui["diff_del_bg"]}"/>
    <rect x="244" y="130" width="400" height="22" fill="{ui["diff_add_bg"]}"/>
    <rect x="244" y="154" width="400" height="22" fill="{ui["diff_add_bg"]}"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.4">
      <text x="254" y="78" fill="{ui["secondary"]}">@@ -32,4 +32,6 @@ CATEGORY_SPEC = [</text>
      <text x="254" y="98" fill="{ui["subtle"]}">   ("CLI &amp; TUI", "cli-tui", [</text>
      <text x="254" y="121"><tspan fill="{ui["fault"]}" font-weight="700">-    "starship", "bat", "delta", "fzf"</tspan></text>
      <text x="254" y="145"><tspan fill="{ui["signal"]}" font-weight="700">+    "starship", "bat", "delta", "fzf",</tspan></text>
      <text x="254" y="169"><tspan fill="{ui["signal"]}" font-weight="700">+    "tmux", "btop", "lazygit", "yazi"</tspan></text>
      <text x="254" y="196" fill="{ui["subtle"]}">   ]),</text>
      <text x="254" y="226" fill="{syn["comment"]}"># activeBorderColor: ["{ui["accent"]}", "bold"]</text>
      <text x="254" y="248" fill="{syn["comment"]}"># selectedLineBgColor: ["{ui["selection_active"]}"]</text>
      <text x="254" y="270" fill="{syn["comment"]}"># unstagedChangesColor: ["{ui["fault"]}"]</text>
    </g>

    <!-- Bottom keybind hints bar -->
    <text x="16" y="339" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">space: stage  ·  c: commit  ·  P: push  ·  /: search  ·  ?: help</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "GIT TUI", body, _standard_swatches(variant))


def render_yazi_preview(app_name: str, slug: str, variant: dict) -> str:
    """Yazi 3-column terminal file manager preview."""
    ui, syn = variant["ui"], variant["syntax"]
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <!-- Header cwd + tabs -->
    <rect x="0" y="36" width="660" height="24" fill="{ui["rail"]}"/>
    <line x1="0" y1="60" x2="660" y2="60" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="14" y="51.5" fill="{ui["cyan"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">~/rfs-themes/apps</text>
    <rect x="540" y="39" width="50" height="18" rx="3" fill="{ui["accent_fill"]}"/>
    <text x="565" y="51" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">1:apps</text>
    <rect x="596" y="39" width="50" height="18" rx="3" fill="{ui["raised"]}"/>
    <text x="621" y="51" text-anchor="middle" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">2:docs</text>

    <!-- Col 1: Parent (x=10..146) -->
    <rect x="10" y="68" width="136" height="248" rx="4" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="14" y="76" width="128" height="22" rx="3" fill="{ui["selection_bg"]}"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.2">
      <text x="22" y="91" fill="{ui["secondary"]}" font-weight="700">apps/</text>
      <text x="22" y="115" fill="{ui["secondary"]}">brand/</text>
      <text x="22" y="137" fill="{ui["secondary"]}">docs/</text>
      <text x="22" y="159" fill="{ui["secondary"]}">tools/</text>
      <text x="22" y="181" fill="{ui["text_soft"]}">README.md</text>
      <text x="22" y="203" fill="{ui["mute"]}">CHANGELOG.md</text>
    </g>

    <!-- Col 2: Current directory (x=154..382) -->
    <rect x="154" y="68" width="228" height="248" rx="4" fill="{ui["surface"]}" stroke="{ui["accent"]}" stroke-width="1.2"/>
    <rect x="158" y="76" width="220" height="24" rx="3" fill="{ui["accent_fill"]}"/>
    <rect x="158" y="106" width="3" height="18" fill="{ui["signal"]}"/>
    <rect x="158" y="128" width="3" height="18" fill="{ui["warning"]}"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.2">
      <text x="168" y="92" fill="#FFFFFF" font-weight="700">yazi/</text><text x="370" y="92" text-anchor="end" fill="#FFFFFF" font-weight="700">4 items</text>
      <text x="168" y="119" fill="{ui["secondary"]}" font-weight="700">neovim/</text><text x="370" y="119" text-anchor="end" fill="{ui["mute"]}">10 items</text>
      <text x="168" y="141" fill="{ui["secondary"]}">vscode/</text><text x="370" y="141" text-anchor="end" fill="{ui["mute"]}">7 items</text>
      <text x="168" y="163" fill="{ui["secondary"]}">ghidra/</text><text x="370" y="163" text-anchor="end" fill="{ui["mute"]}">5 items</text>
      <text x="168" y="185" fill="{ui["text_soft"]}">manifest.json</text><text x="370" y="185" text-anchor="end" fill="{ui["mute"]}">42 KB</text>
      <text x="168" y="207" fill="{ui["signal"]}">verify.sh*</text><text x="370" y="207" text-anchor="end" fill="{ui["mute"]}">1.8 KB</text>
      <text x="168" y="229" fill="{ui["warning"]}">cover-dark.svg</text><text x="370" y="229" text-anchor="end" fill="{ui["mute"]}">14 KB</text>
      <text x="168" y="251" fill="{ui["magenta"]}">archive.zip</text><text x="370" y="251" text-anchor="end" fill="{ui["mute"]}">812 KB</text>
    </g>

    <!-- Col 3: Preview pane (x=390..650) -->
    <rect x="390" y="68" width="260" height="248" rx="4" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="402" y="88" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">theme.toml · preview</text>
    <line x1="390" y1="96" x2="650" y2="96" stroke="{ui["border"]}" stroke-width="1"/>
    <g fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">
      <text x="402" y="116" fill="{syn["function"]}" font-weight="700">[mgr]</text>
      <text x="402" y="136"><tspan fill="{syn["keyword"]}">cwd</tspan> = &#123; fg = <tspan fill="{syn["string"]}">"{ui["cyan"]}"</tspan> &#125;</text>
      <text x="402" y="156"><tspan fill="{syn["keyword"]}">hovered</tspan> = &#123; bg = <tspan fill="{syn["string"]}">"{ui["accent_fill"]}"</tspan> &#125;</text>
      <text x="402" y="182" fill="{syn["function"]}" font-weight="700">[mode]</text>
      <text x="402" y="202"><tspan fill="{syn["keyword"]}">normal_main</tspan> = <tspan fill="{syn["string"]}">"{ui["accent_fill"]}"</tspan></text>
      <text x="402" y="222"><tspan fill="{syn["keyword"]}">select_main</tspan> = <tspan fill="{syn["string"]}">"{ui["secondary_fill"]}"</tspan></text>
      <text x="402" y="252" fill="{ui["signal"]}" font-weight="700">[ok] TOML v25+ verified</text>
    </g>

    <!-- Bottom mode/status bar (y=322..346) -->
    <rect x="0" y="322" width="660" height="24" fill="{ui["rail"]}"/>
    <rect x="0" y="322" width="76" height="24" fill="{ui["accent_fill"]}"/>
    <text x="38" y="337.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">NOR</text>
    <text x="88" y="337.5" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">yazi/theme.toml  ·  3.4 KB</text>
    <text x="646" y="337.5" text-anchor="end" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">rw-r--r--  1/56</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "YAZI TOML", body, _standard_swatches(variant))


def render_ls_preview(app_name: str, slug: str, variant: dict) -> str:
    """Colored directory listing preview for eza and lsd."""
    ui, a = variant["ui"], variant["ansi"]
    cmd = "eza -la --git --icons=never" if slug == "eza" else "lsd -la --blocks permission,user,size,date,name"
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <rect x="16" y="48" width="628" height="284" rx="6" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.4">
      <text x="28" y="74"><tspan fill="{a["blue"]}" font-weight="700">matt@rfs</tspan><tspan fill="{ui["mute"]}">:~/rfs-themes </tspan><tspan fill="{a["brightRed"]}" font-weight="700">$</tspan><tspan fill="{ui["text"]}"> {escape(cmd)}</tspan></text>
      <text x="28" y="100" fill="{ui["mute"]}" font-weight="700">Permissions</text>
      <text x="148" y="100" text-anchor="end" fill="{ui["mute"]}" font-weight="700">Size</text>
      <text x="164" y="100" fill="{ui["mute"]}" font-weight="700">User</text>
      <text x="212" y="100" fill="{ui["mute"]}" font-weight="700">Date Modified</text>
      <text x="312" y="100" fill="{ui["mute"]}" font-weight="700">Git</text>
      <text x="348" y="100" fill="{ui["mute"]}" font-weight="700">Name</text>
      <line x1="28" y1="108" x2="632" y2="108" stroke="{ui["border"]}" stroke-width="1"/>
      <text x="28" y="130"><tspan fill="{a["blue"]}">d</tspan><tspan fill="{a["green"]}">r</tspan><tspan fill="{a["yellow"]}">w</tspan><tspan fill="{a["red"]}">x</tspan><tspan fill="{ui["subtle"]}">r-xr-x</tspan></text><text x="148" y="130" text-anchor="end" fill="{ui["mute"]}">-</text><text x="164" y="130" fill="{ui["warning"]}">matt</text><text x="212" y="130" fill="{a["cyan"]}">04 Dec 21:00</text><text x="312" y="130" fill="{a["green"]}" font-weight="700">-M</text><text x="348" y="130" fill="{a["blue"]}" font-weight="700">apps/</text>
      <text x="28" y="154"><tspan fill="{a["blue"]}">d</tspan><tspan fill="{a["green"]}">r</tspan><tspan fill="{a["yellow"]}">w</tspan><tspan fill="{a["red"]}">x</tspan><tspan fill="{ui["subtle"]}">r-xr-x</tspan></text><text x="148" y="154" text-anchor="end" fill="{ui["mute"]}">-</text><text x="164" y="154" fill="{ui["warning"]}">matt</text><text x="212" y="154" fill="{a["cyan"]}">04 Dec 20:54</text><text x="312" y="154" fill="{ui["subtle"]}">--</text><text x="348" y="154" fill="{a["blue"]}" font-weight="700">tools/</text>
      <text x="28" y="178"><tspan fill="{ui["mute"]}">.</tspan><tspan fill="{a["green"]}">r</tspan><tspan fill="{a["yellow"]}">w</tspan><tspan fill="{a["red"]}">x</tspan><tspan fill="{ui["subtle"]}">r-xr-x</tspan></text><text x="148" y="178" text-anchor="end" fill="{a["green"]}">14k</text><text x="164" y="178" fill="{ui["warning"]}">matt</text><text x="212" y="178" fill="{a["cyan"]}">04 Dec 21:01</text><text x="312" y="178" fill="{a["green"]}" font-weight="700">-N</text><text x="348" y="178" fill="{a["green"]}" font-weight="700">build_all.py*</text>
      <text x="28" y="202"><tspan fill="{a["cyan"]}">l</tspan><tspan fill="{a["green"]}">r</tspan><tspan fill="{a["yellow"]}">w</tspan><tspan fill="{a["red"]}">x</tspan><tspan fill="{ui["subtle"]}">rwxrwx</tspan></text><text x="148" y="202" text-anchor="end" fill="{ui["mute"]}">24</text><text x="164" y="202" fill="{ui["warning"]}">matt</text><text x="212" y="202" fill="{ui["subtle"]}">01 Dec 14:12</text><text x="312" y="202" fill="{ui["subtle"]}">--</text><text x="348" y="202" fill="{a["cyan"]}">theme.yml -&gt; cyclorama-dawn.yml</text>
      <text x="28" y="226"><tspan fill="{ui["mute"]}">.</tspan><tspan fill="{a["green"]}">r</tspan><tspan fill="{a["yellow"]}">w</tspan><tspan fill="{ui["subtle"]}">-r--r--</tspan></text><text x="148" y="226" text-anchor="end" fill="{a["yellow"]}">1.2M</text><text x="164" y="226" fill="{ui["warning"]}">matt</text><text x="212" y="226" fill="{ui["subtle"]}">30 Nov 09:40</text><text x="312" y="226" fill="{a["yellow"]}" font-weight="700">-M</text><text x="348" y="226" fill="{ui["text"]}">catalog.json</text>
      <text x="28" y="250"><tspan fill="{ui["mute"]}">.</tspan><tspan fill="{a["green"]}">r</tspan><tspan fill="{a["yellow"]}">w</tspan><tspan fill="{ui["subtle"]}">-r--r--</tspan></text><text x="148" y="250" text-anchor="end" fill="{a["magenta"]}">8.4M</text><text x="164" y="250" fill="{ui["warning"]}">matt</text><text x="212" y="250" fill="{ui["subtle"]}">28 Nov 18:22</text><text x="312" y="250" fill="{a["red"]}" font-weight="700">-D</text><text x="348" y="250" fill="{a["magenta"]}">rfs-themes-v1.1.0.zip</text>
      <text x="28" y="274"><tspan fill="{ui["mute"]}">.</tspan><tspan fill="{a["green"]}">r</tspan><tspan fill="{a["yellow"]}">w</tspan><tspan fill="{ui["subtle"]}">-r--r--</tspan></text><text x="148" y="274" text-anchor="end" fill="{ui["subtle"]}">620</text><text x="164" y="274" fill="{ui["warning"]}">matt</text><text x="212" y="274" fill="{ui["subtle"]}">25 Nov 11:05</text><text x="312" y="274" fill="{ui["subtle"]}">I-</text><text x="348" y="274" fill="{ui["subtle"]}">.gitignore</text>
      <text x="28" y="310"><tspan fill="{ui["signal"]}" font-weight="700">[ok]</tspan><tspan fill="{ui["mute"]}"> Semantic permissions, filekinds, sizes, dates &amp; git status</tspan></text>
    </g>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "LS THEME", body, _standard_swatches(variant))


def render_k9s_preview(app_name: str, slug: str, variant: dict) -> str:
    """k9s Kubernetes TUI skin preview."""
    ui = variant["ui"]
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <!-- Header cluster info + keybinds -->
    <g font-family="ui-monospace,Consolas,monospace" font-size="8.8">
      <text x="18" y="56"><tspan fill="{ui["secondary"]}" font-weight="700">Context:  </tspan><tspan fill="{ui["text"]}">rfs-prod-01</tspan></text>
      <text x="18" y="72"><tspan fill="{ui["secondary"]}" font-weight="700">Cluster:  </tspan><tspan fill="{ui["text_soft"]}">k3s-cyclorama</tspan></text>
      <text x="18" y="88"><tspan fill="{ui["secondary"]}" font-weight="700">K9s Rev:  </tspan><tspan fill="{ui["signal"]}">v0.50.x</tspan></text>
      <text x="220" y="56"><tspan fill="{ui["accent"]}" font-weight="700">&lt;0&gt;</tspan><tspan fill="{ui["mute"]}"> all-ns</tspan>    <tspan fill="{ui["accent"]}" font-weight="700">&lt;l&gt;</tspan><tspan fill="{ui["mute"]}"> logs</tspan></text>
      <text x="220" y="72"><tspan fill="{ui["accent"]}" font-weight="700">&lt;d&gt;</tspan><tspan fill="{ui["mute"]}"> describe</tspan>  <tspan fill="{ui["accent"]}" font-weight="700">&lt;s&gt;</tspan><tspan fill="{ui["mute"]}"> shell</tspan></text>
      <text x="220" y="88"><tspan fill="{ui["accent"]}" font-weight="700">&lt;y&gt;</tspan><tspan fill="{ui["mute"]}"> yaml</tspan>      <tspan fill="{ui["accent"]}" font-weight="700">&lt;ctrl-d&gt;</tspan><tspan fill="{ui["mute"]}"> delete</tspan></text>
      <text x="642" y="72" text-anchor="end" fill="{ui["accent"]}" font-size="16" font-weight="700">K9S</text>
    </g>

    <!-- Main Pods Table Frame -->
    <rect x="14" y="102" width="632" height="214" rx="5" fill="{ui["surface"]}" stroke="{ui["accent"]}" stroke-width="1.3"/>
    <rect x="268" y="95" width="124" height="14" fill="{ui["bg"]}"/>
    <text x="330" y="105.5" text-anchor="middle" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Pods(default)[5]</text>

    <g font-family="ui-monospace,Consolas,monospace" font-size="9">
      <text x="26" y="126" fill="{ui["mute"]}" font-weight="700">NAME</text>
      <text x="268" y="126" fill="{ui["mute"]}" font-weight="700">READY</text>
      <text x="334" y="126" fill="{ui["mute"]}" font-weight="700">STATUS</text>
      <text x="506" y="126" fill="{ui["mute"]}" font-weight="700">RESTARTS</text>
      <text x="632" y="126" text-anchor="end" fill="{ui["mute"]}" font-weight="700">AGE</text>
      <line x1="20" y1="134" x2="640" y2="134" stroke="{ui["border"]}" stroke-width="1"/>
      <rect x="20" y="140" width="620" height="24" rx="3" fill="{ui["accent_fill"]}"/>
      <text x="26" y="156" fill="#FFFFFF" font-weight="700">api-gateway-7d8f9b4c-k2x9p</text><text x="268" y="156" fill="#FFFFFF" font-weight="700">1/1</text><text x="334" y="156" fill="#FFFFFF" font-weight="700">Running</text><text x="506" y="156" fill="#FFFFFF" font-weight="700">0</text><text x="632" y="156" text-anchor="end" fill="#FFFFFF" font-weight="700">14d</text>
      <text x="26" y="184" fill="{ui["text"]}">auth-worker-6c9a2f1d-m7q4w</text><text x="268" y="184" fill="{ui["text_soft"]}">1/1</text><text x="334" y="184" fill="{ui["signal"]}" font-weight="700">Running</text><text x="506" y="184" fill="{ui["text_soft"]}">0</text><text x="632" y="184" text-anchor="end" fill="{ui["text_soft"]}">14d</text>
      <text x="26" y="210" fill="{ui["text"]}">telemetry-sync-8b4e1-p9r2t</text><text x="268" y="210" fill="{ui["text_soft"]}">0/1</text><text x="334" y="210" fill="{ui["warning"]}" font-weight="700">Pending</text><text x="506" y="210" fill="{ui["text_soft"]}">1</text><text x="632" y="210" text-anchor="end" fill="{ui["text_soft"]}">4m</text>
      <text x="26" y="236" fill="{ui["text"]}">legacy-cron-5f2a9c0e-z3k8n</text><text x="268" y="236" fill="{ui["text_soft"]}">0/1</text><text x="334" y="236" fill="{ui["fault"]}" font-weight="700">CrashLoopBackOff</text><text x="506" y="236" fill="{ui["text_soft"]}">4</text><text x="632" y="236" text-anchor="end" fill="{ui["text_soft"]}">9m</text>
      <text x="26" y="262" fill="{ui["mute"]}">db-migrate-01928374a-b4c1v</text><text x="268" y="262" fill="{ui["mute"]}">0/1</text><text x="334" y="262" fill="{ui["mute"]}">Completed</text><text x="506" y="262" fill="{ui["mute"]}">0</text><text x="632" y="262" text-anchor="end" fill="{ui["mute"]}">2d</text>
      <text x="26" y="298" fill="{ui["secondary"]}">:pods  ·  skin: {escape(variant["id"])}.yaml</text>
    </g>

    <!-- Bottom crumbs -->
    <rect x="14" y="322" width="54" height="18" rx="3" fill="{ui["accent_fill"]}"/>
    <text x="41" y="334" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">&lt;pods&gt;</text>
    <rect x="74" y="322" width="66" height="18" rx="3" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="107" y="334" text-anchor="middle" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">&lt;deploy&gt;</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "K9S SKIN", body, _standard_swatches(variant))


def render_glow_preview(app_name: str, slug: str, variant: dict) -> str:
    """Glow / Glamour terminal Markdown renderer preview."""
    ui, syn = variant["ui"], variant["syntax"]
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <rect x="18" y="48" width="624" height="284" rx="6" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <!-- H1 pill -->
    <rect x="36" y="64" width="248" height="26" rx="4" fill="{ui["accent_fill"]}"/>
    <text x="48" y="81" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="11.5" font-weight="700"># Cyclorama Dawn Spec</text>
    <text x="36" y="114" fill="{ui["text"]}" font-family="ui-monospace,Consolas,monospace" font-size="10">Glamour JSON style for <tspan fill="{ui["accent"]}" font-weight="700">glow</tspan> with inline <tspan fill="{ui["secondary"]}" text-decoration="underline">https://rfs.tools</tspan> links.</text>

    <!-- Blockquote -->
    <rect x="36" y="128" width="3" height="26" fill="{ui["secondary"]}"/>
    <text x="48" y="145" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.6" font-style="italic">&gt; Matte #050507 dark stage, Steel Blue &amp; Beacon Orange contrast.</text>

    <!-- H2 + Checklist -->
    <text x="36" y="178" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="10.5" font-weight="700">## Verification Checklist</text>
    <text x="48" y="198" font-family="ui-monospace,Consolas,monospace" font-size="9.5"><tspan fill="{ui["signal"]}" font-weight="700">[x]</tspan> <tspan fill="{ui["text_soft"]}">WCAG AA contrast (&gt;= 4.5:1) across all surfaces</tspan></text>
    <text x="48" y="216" font-family="ui-monospace,Consolas,monospace" font-size="9.5"><tspan fill="{ui["signal"]}" font-weight="700">[x]</tspan> <tspan fill="{ui["text_soft"]}">Embedded Chroma syntax token palette</tspan></text>

    <!-- Fenced Code Block -->
    <rect x="36" y="232" width="588" height="84" rx="5" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.5">
      <text x="48" y="254"><tspan fill="{syn["comment"]}"># Render README with Cyclorama Dawn Glamour style</tspan></text>
      <text x="48" y="276"><tspan fill="{syn["function"]}" font-weight="700">glow</tspan> <tspan fill="{syn["keyword"]}">-s</tspan> <tspan fill="{syn["string"]}">apps/glow/{escape(variant["id"])}.json</tspan> <tspan fill="{ui["text"]}">README.md</tspan></text>
      <text x="48" y="298"><tspan fill="{ui["signal"]}" font-weight="700">[ok]</tspan> <tspan fill="{ui["mute"]}">zero external theme dependencies</tspan></text>
    </g>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "GLAMOUR", body, _standard_swatches(variant))


def render_mail_preview(app_name: str, slug: str, variant: dict) -> str:
    """Thunderbird desktop email client preview."""
    ui = variant["ui"]
    sel = mix(ui["surface"], ui["accent"], 0.16 if variant["mode"] == "dark" else 0.12)
    body = f'''
    <!-- Mail toolbar -->
    <rect x="0" y="36" width="660" height="30" fill="{ui["rail"]}"/>
    <line x1="0" y1="66" x2="660" y2="66" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="12" y="42" width="76" height="19" rx="4" fill="{ui["accent_fill"]}"/>
    <text x="50" y="54.5" text-anchor="middle" fill="#FFFFFF" font-family="system-ui,-apple-system,sans-serif" font-size="9" font-weight="700">+ New Mail</text>
    <rect x="98" y="42" width="220" height="19" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="108" y="54.5" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">Filter messages... (Ctrl+K)</text>

    <!-- Left folder pane (x=0..136) -->
    <rect x="0" y="66" width="136" height="280" fill="{ui["surface"]}"/>
    <line x1="136" y1="66" x2="136" y2="346" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="8" y="76" width="120" height="24" rx="4" fill="{sel}"/>
    <rect x="8" y="79" width="3" height="18" rx="1" fill="{ui["accent"]}"/>
    <text x="18" y="92" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10" font-weight="700">Inbox</text>
    <text x="120" y="92" text-anchor="end" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">3</text>
    <text x="18" y="118" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">Sent</text>
    <text x="18" y="140" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">Drafts</text>
    <text x="18" y="162" fill="{ui["secondary"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">Releases</text>
    <text x="18" y="184" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">Security</text>

    <!-- Middle message list (x=136..346) -->
    <rect x="136" y="66" width="210" height="280" fill="{ui["list"]}"/>
    <line x1="346" y1="66" x2="346" y2="346" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="142" y="74" width="198" height="54" rx="5" fill="{sel}"/>
    <text x="152" y="92" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10" font-weight="700">rfs-themes v1.1.0 ready</text>
    <text x="152" y="108" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">CI Bot · 21:04</text>
    <text x="152" y="121" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="8.5">All 168 variants passed AA checks</text>

    <text x="152" y="150" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.8" font-weight="600">PGP Key Verification</text>
    <text x="152" y="164" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.2">security@rfs.tools · 19:40</text>
    <line x1="146" y1="176" x2="336" y2="176" stroke="{ui["border"]}" stroke-width="0.8"/>
    <text x="152" y="196" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="9.8">Brand Token Sync v2.3.2</text>
    <text x="152" y="210" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.2">releases · Yesterday</text>

    <!-- Right reading pane (x=346..660) -->
    <rect x="346" y="66" width="314" height="280" fill="{ui["bg"]}"/>
    <text x="364" y="94" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="13.5" font-weight="700">rfs-themes v1.1.0 ready</text>
    <text x="364" y="112" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">From: Real-Fruit-Snacks · Signed PGP</text>
    <rect x="364" y="122" width="76" height="16" rx="3" fill="{ui["raised"]}" stroke="{ui["signal"]}" stroke-width="0.9"/>
    <text x="402" y="133" text-anchor="middle" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">OpenPGP OK</text>
    <line x1="364" y1="148" x2="642" y2="148" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="364" y="172" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.2">Thunderbird WebExtension theme active.</text>
    <text x="364" y="192" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.2">Folder rail, thread pane, and toolbar chrome</text>
    <text x="364" y="212" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.2">calibrated to {escape(variant["name"])}.</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "MAIL THEME", body, _standard_swatches(variant))


def render_music_preview(app_name: str, slug: str, variant: dict) -> str:
    """Spicetify / Spotify desktop music player preview."""
    ui = variant["ui"]
    sel = mix(ui["surface"], ui["accent"], 0.16 if variant["mode"] == "dark" else 0.12)
    body = f'''
    <!-- Left sidebar (x=0..162) -->
    <rect x="0" y="36" width="162" height="256" fill="{ui["rail"]}"/>
    <line x1="162" y1="36" x2="162" y2="292" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="14" y="58" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">YOUR LIBRARY</text>
    <rect x="10" y="68" width="142" height="24" rx="4" fill="{sel}"/>
    <text x="20" y="84" fill="{ui["accent"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="700">Cyclorama Focus</text>
    <text x="20" y="110" fill="{ui["text_soft"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">Late Night Synth</text>
    <text x="20" y="132" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">Compile &amp; Ship</text>
    <text x="20" y="154" fill="{ui["mute"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10">Ambient Stage</text>

    <!-- Main album/playlist view (x=162..660) -->
    <rect x="162" y="36" width="498" height="256" fill="{ui["bg"]}"/>
    <rect x="180" y="52" width="72" height="72" rx="6" fill="{ui["surface"]}" stroke="{ui["border_strong"]}" stroke-width="1"/>
    <rect x="180" y="52" width="72" height="4" rx="1" fill="url(#hbeam)"/>
    <text x="216" y="95" text-anchor="middle" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="16" font-weight="700">LX</text>
    <text x="268" y="72" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">PLAYLIST · SPICETIFY</text>
    <text x="268" y="96" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="19" font-weight="800">Cyclorama Focus</text>
    <rect x="268" y="106" width="74" height="22" rx="11" fill="{ui["accent_fill"]}"/>
    <text x="305" y="120.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">PLAY</text>

    <!-- Track list -->
    <rect x="180" y="144" width="462" height="28" rx="4" fill="{ui["raised"]}"/>
    <text x="192" y="162" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5" font-weight="700">01  Beacon Horizon (LX 263)</text>
    <text x="630" y="162" text-anchor="end" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">4:12</text>
    <text x="192" y="192" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">02  Steel Wash Interlude</text>
    <text x="630" y="192" text-anchor="end" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">3:48</text>
    <text x="192" y="218" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">03  Alabaster Daybreak</text>
    <text x="630" y="218" text-anchor="end" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">5:04</text>
    <text x="192" y="244" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">04  Zero Dependency Dub</text>
    <text x="630" y="244" text-anchor="end" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">3:31</text>

    <!-- Bottom player bar (y=292..346) -->
    <rect x="0" y="292" width="660" height="54" fill="{ui["surface"]}"/>
    <line x1="0" y1="292" x2="660" y2="292" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="18" y="315" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" font-weight="700">Beacon Horizon</text>
    <text x="18" y="330" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">Real-Fruit-Snacks</text>
    <circle cx="330" cy="310" r="10" fill="{ui["accent_fill"]}"/>
    <text x="330" y="313.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="8" font-weight="700">II</text>
    <rect x="210" y="328" width="240" height="5" rx="2.5" fill="{ui["raised"]}"/>
    <rect x="210" y="328" width="154" height="5" rx="2.5" fill="{ui["accent"]}"/>
    <rect x="556" y="317" width="84" height="5" rx="2.5" fill="{ui["raised"]}"/>
    <rect x="556" y="317" width="62" height="5" rx="2.5" fill="{ui["secondary"]}"/>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "COLOR.INI", body, _standard_swatches(variant))


def render_bar_preview(app_name: str, slug: str, variant: dict, platform: str = "WAYLAND") -> str:
    """Desktop top status bar preview for Waybar (Linux) and YASB Reborn (Windows 11)."""
    ui = variant["ui"]
    ws_label = "1:term" if platform == "WAYLAND" else "1"
    bar_label = "Waybar GTK CSS" if platform == "WAYLAND" else "YASB Reborn · Windows 11"
    body = f'''
    <!-- Desktop wallpaper stage -->
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <!-- Top bar container (y=52..86) -->
    <rect x="14" y="52" width="632" height="34" rx="7" fill="{ui["surface"]}" stroke="{ui["border_strong"]}" stroke-width="1"/>
    <!-- Left workspaces -->
    <rect x="22" y="58" width="54" height="22" rx="4" fill="{ui["accent_fill"]}"/>
    <text x="49" y="72.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">{ws_label}</text>
    <rect x="82" y="58" width="32" height="22" rx="4" fill="{ui["raised"]}"/>
    <text x="98" y="72.5" text-anchor="middle" fill="{ui["text_soft"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">2</text>
    <rect x="120" y="58" width="32" height="22" rx="4" fill="{ui["raised"]}"/>
    <text x="136" y="72.5" text-anchor="middle" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9">3</text>
    <rect x="158" y="58" width="32" height="22" rx="4" fill="{ui["fault_fill"]}"/>
    <text x="174" y="72.5" text-anchor="middle" fill="#FFFFFF" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">4!</text>

    <!-- Center clock pill -->
    <rect x="276" y="58" width="116" height="22" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="334" y="72.5" text-anchor="middle" fill="{ui["text"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.2" font-weight="700">Fri 21:05</text>

    <!-- Right telemetry pills -->
    <rect x="444" y="58" width="62" height="22" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="475" y="72.5" text-anchor="middle" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">CPU 18%</text>
    <rect x="512" y="58" width="60" height="22" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="542" y="72.5" text-anchor="middle" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">NET OK</text>
    <rect x="578" y="58" width="60" height="22" rx="4" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="608" y="72.5" text-anchor="middle" fill="{ui["warning"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5" font-weight="700">VOL 72%</text>

    <!-- Desktop preview card below bar -->
    <rect x="46" y="114" width="568" height="202" rx="8" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="46" y="114" width="568" height="3" rx="1" fill="url(#hbeam)"/>
    <text x="68" y="148" fill="{ui["text"]}" font-family="system-ui,-apple-system,sans-serif" font-size="15" font-weight="800">{escape(bar_label)}</text>
    <text x="68" y="170" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="9.5">{escape(variant["name"])} · {escape(variant["lx"])} · Zero external assets</text>
    <rect x="68" y="192" width="166" height="48" rx="6" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="82" y="212" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Active Pill</text>
    <text x="82" y="229" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">fill {ui["accent_fill"]}</text>
    <rect x="246" y="192" width="166" height="48" rx="6" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="260" y="212" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Bar Surface</text>
    <text x="260" y="229" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">bg {ui["surface"]}</text>
    <rect x="424" y="192" width="168" height="48" rx="6" fill="{ui["raised"]}" stroke="{ui["border"]}" stroke-width="0.9"/>
    <text x="438" y="212" fill="{ui["fault"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Urgent State</text>
    <text x="438" y="229" fill="{ui["mute"]}" font-family="ui-monospace,Consolas,monospace" font-size="8.5">fill {ui["fault_fill"]}</text>
    <text x="68" y="286" fill="{ui["signal"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">[ok] WCAG AA text, pill, and icon contrast verified</text>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, platform, body, _standard_swatches(variant))


def render_ghidra_preview(app_name: str, slug: str, variant: dict) -> str:
    """Ghidra CodeBrowser Listing + Decompiler split preview."""
    ui, syn = variant["ui"], variant["syntax"]
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <!-- Left Listing (Disassembly) Pane (x=10..336) -->
    <rect x="10" y="46" width="326" height="290" rx="5" fill="{ui["code_bg"]}" stroke="{ui["accent"]}" stroke-width="1.2"/>
    <rect x="10" y="46" width="326" height="24" rx="5" fill="{ui["surface"]}"/>
    <line x1="10" y1="70" x2="336" y2="70" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="22" y="61.5" fill="{ui["accent"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Listing: verify_sig.elf</text>
    <rect x="12" y="128" width="322" height="21" fill="{ui["selection_active"]}"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="8.8">
      <text x="18" y="92"><tspan fill="{syn["comment"]}">; FUN_001011a0 (XREF: main+0x1c)</tspan></text>
      <text x="18" y="114"><tspan fill="{ui["subtle"]}">001011a0</tspan> <tspan fill="{ui["mute"]}">55</tspan>          <tspan fill="{syn["keyword"]}" font-weight="700">PUSH</tspan>   <tspan fill="{syn["parameter"]}">RBP</tspan></text>
      <text x="18" y="142"><tspan fill="{ui["accent"]}" font-weight="700">001011a1</tspan> <tspan fill="{ui["mute"]}">48 89 e5</tspan>    <tspan fill="{syn["keyword"]}" font-weight="700">MOV</tspan>    <tspan fill="{syn["parameter"]}">RBP,RSP</tspan></text>
      <text x="18" y="166"><tspan fill="{ui["subtle"]}">001011a4</tspan> <tspan fill="{ui["mute"]}">48 83 ec 20</tspan> <tspan fill="{syn["keyword"]}" font-weight="700">SUB</tspan>    <tspan fill="{syn["parameter"]}">RSP,</tspan><tspan fill="{syn["number"]}">0x20</tspan></text>
      <text x="18" y="190"><tspan fill="{ui["subtle"]}">001011a8</tspan> <tspan fill="{ui["mute"]}">e8 43 fe ff</tspan> <tspan fill="{syn["function"]}" font-weight="700">CALL</tspan>   <tspan fill="{syn["function"]}">sha256_init</tspan></text>
      <text x="18" y="214"><tspan fill="{ui["subtle"]}">001011ad</tspan> <tspan fill="{ui["mute"]}">85 c0</tspan>       <tspan fill="{syn["keyword"]}" font-weight="700">TEST</tspan>   <tspan fill="{syn["parameter"]}">EAX,EAX</tspan></text>
      <text x="18" y="238"><tspan fill="{ui["subtle"]}">001011af</tspan> <tspan fill="{ui["mute"]}">74 12</tspan>       <tspan fill="{ui["fault"]}" font-weight="700">JZ</tspan>     <tspan fill="{syn["constant"]}">LAB_001011c3</tspan></text>
      <text x="18" y="262"><tspan fill="{ui["subtle"]}">001011b1</tspan> <tspan fill="{ui["mute"]}">b8 01 00 00</tspan> <tspan fill="{syn["keyword"]}" font-weight="700">MOV</tspan>    <tspan fill="{syn["parameter"]}">EAX,</tspan><tspan fill="{syn["number"]}">0x1</tspan></text>
      <text x="18" y="286"><tspan fill="{ui["subtle"]}">001011b6</tspan> <tspan fill="{ui["mute"]}">c9 c3</tspan>       <tspan fill="{syn["keyword"]}" font-weight="700">LEAVE</tspan>; <tspan fill="{syn["keyword"]}" font-weight="700">RET</tspan></text>
      <text x="18" y="318" fill="{ui["signal"]}">[ok] FlatLaf + GColor AA calibrated</text>
    </g>

    <!-- Right Decompiler Pane (x=344..650) -->
    <rect x="344" y="46" width="306" height="290" rx="5" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="344" y="46" width="306" height="24" rx="5" fill="{ui["surface"]}"/>
    <line x1="344" y1="70" x2="650" y2="70" stroke="{ui["border"]}" stroke-width="1"/>
    <text x="356" y="61.5" fill="{ui["secondary"]}" font-family="ui-monospace,Consolas,monospace" font-size="9" font-weight="700">Decompile: verify_sig</text>
    <rect x="346" y="152" width="302" height="20" fill="{ui["selection_bg"]}"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="9.2">
      <text x="356" y="96"><tspan fill="{syn["type"]}">bool </tspan><tspan fill="{syn["function"]}" font-weight="700">verify_sig</tspan><tspan fill="{syn["punctuation"]}">(</tspan><tspan fill="{syn["type"]}">byte *</tspan><tspan fill="{syn["parameter"]}">buf</tspan><tspan fill="{syn["punctuation"]}">, </tspan><tspan fill="{syn["type"]}">size_t </tspan><tspan fill="{syn["parameter"]}">len</tspan><tspan fill="{syn["punctuation"]}">)</tspan></text>
      <text x="356" y="118" fill="{syn["punctuation"]}">&#123;</text>
      <text x="356" y="140"><tspan fill="{syn["type"]}">  int </tspan><tspan fill="{ui["text"]}">rc</tspan><tspan fill="{syn["punctuation"]}">;</tspan></text>
      <text x="356" y="166"><tspan fill="{ui["text"]}">  rc = </tspan><tspan fill="{syn["function"]}">sha256_init</tspan><tspan fill="{syn["punctuation"]}">(</tspan><tspan fill="{syn["parameter"]}">buf</tspan><tspan fill="{syn["punctuation"]}">, </tspan><tspan fill="{syn["parameter"]}">len</tspan><tspan fill="{syn["punctuation"]}">);</tspan></text>
      <text x="356" y="190"><tspan fill="{syn["keyword"]}" font-weight="700">  if </tspan><tspan fill="{syn["punctuation"]}">(</tspan><tspan fill="{ui["text"]}">rc == </tspan><tspan fill="{syn["number"]}">0</tspan><tspan fill="{syn["punctuation"]}">) &#123;</tspan></text>
      <text x="356" y="214"><tspan fill="{syn["keyword"]}" font-weight="700">    return </tspan><tspan fill="{syn["constant"]}">false</tspan><tspan fill="{syn["punctuation"]}">;</tspan></text>
      <text x="356" y="238" fill="{syn["punctuation"]}">  &#125;</text>
      <text x="356" y="262"><tspan fill="{syn["keyword"]}" font-weight="700">  return </tspan><tspan fill="{syn["constant"]}">true</tspan><tspan fill="{syn["punctuation"]}">; </tspan><tspan fill="{syn["comment"]}">// valid</tspan></text>
      <text x="356" y="286" fill="{syn["punctuation"]}">&#125;</text>
    </g>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "GHIDRA 11", body, _standard_swatches(variant))


def render_wireshark_preview(app_name: str, slug: str, variant: dict) -> str:
    """Wireshark colorfilters packet list + hex bytes preview."""
    ui = variant["ui"]
    is_dark = variant["mode"] == "dark"
    # Protocol row tinted backgrounds calibrated to Dawn/Steel/Day
    row_http = mix(ui["bg"], ui["signal"], 0.14 if is_dark else 0.12)
    row_tls = mix(ui["bg"], ui["secondary"], 0.16 if is_dark else 0.12)
    row_dns = mix(ui["bg"], ui["cyan"], 0.14 if is_dark else 0.11)
    row_bad = mix(ui["bg"], ui["fault"], 0.22 if is_dark else 0.16)
    row_arp = mix(ui["bg"], ui["warning"], 0.16 if is_dark else 0.13)
    row_tcp = ui["surface"]
    body = f'''
    <rect x="0" y="36" width="660" height="310" fill="{ui["bg"]}"/>
    <!-- Display filter bar -->
    <rect x="12" y="44" width="636" height="24" rx="4" fill="{ui["raised"]}" stroke="{ui["signal"]}" stroke-width="1"/>
    <text x="22" y="59.5" font-family="ui-monospace,Consolas,monospace" font-size="9"><tspan fill="{ui["signal"]}" font-weight="700">Filter: </tspan><tspan fill="{ui["text"]}">tcp || tls || dns || http || arp</tspan></text>

    <!-- Packet list table -->
    <rect x="12" y="74" width="636" height="168" rx="4" fill="{ui["surface"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <rect x="12" y="74" width="636" height="20" rx="4" fill="{ui["rail"]}"/>
    <g font-family="ui-monospace,Consolas,monospace">
      <text x="20" y="87" fill="{ui["mute"]}" font-size="8.2" font-weight="700">NO.</text>
      <text x="52" y="87" fill="{ui["mute"]}" font-size="8.2" font-weight="700">TIME</text>
      <text x="116" y="87" fill="{ui["mute"]}" font-size="8.2" font-weight="700">SOURCE</text>
      <text x="224" y="87" fill="{ui["mute"]}" font-size="8.2" font-weight="700">DESTINATION</text>
      <text x="330" y="87" fill="{ui["mute"]}" font-size="8.2" font-weight="700">PROTO</text>
      <text x="394" y="87" fill="{ui["mute"]}" font-size="8.2" font-weight="700">INFO</text>

      <rect x="13" y="95" width="634" height="23" fill="{row_tcp}"/>
      <text x="20" y="110" fill="{ui["text"]}" font-size="8.6">101</text><text x="52" y="110" fill="{ui["mute"]}" font-size="8.6">0.00012</text><text x="116" y="110" fill="{ui["text"]}" font-size="8.6">10.0.4.12</text><text x="224" y="110" fill="{ui["text"]}" font-size="8.6">10.0.4.1</text><text x="330" y="110" fill="{ui["text_soft"]}" font-size="8.6">TCP</text><text x="394" y="110" fill="{ui["text"]}" font-size="8.6">54218 -&gt; 443 [SYN]</text>

      <rect x="13" y="118" width="634" height="23" fill="{row_tls}"/>
      <text x="20" y="133" fill="{ui["text"]}" font-size="8.6">102</text><text x="52" y="133" fill="{ui["mute"]}" font-size="8.6">0.00418</text><text x="116" y="133" fill="{ui["text"]}" font-size="8.6">10.0.4.12</text><text x="224" y="133" fill="{ui["text"]}" font-size="8.6">10.0.4.1</text><text x="330" y="133" fill="{ui["secondary"]}" font-size="8.6" font-weight="700">TLSv1.3</text><text x="394" y="133" fill="{ui["text"]}" font-size="8.6">Client Hello (SNI)</text>

      <rect x="13" y="141" width="634" height="23" fill="{row_http}"/>
      <text x="20" y="156" fill="{ui["text"]}" font-size="8.6">103</text><text x="52" y="156" fill="{ui["mute"]}" font-size="8.6">0.01102</text><text x="116" y="156" fill="{ui["text"]}" font-size="8.6">10.0.4.12</text><text x="224" y="156" fill="{ui["text"]}" font-size="8.6">10.0.4.20</text><text x="330" y="156" fill="{ui["signal"]}" font-size="8.6" font-weight="700">HTTP</text><text x="394" y="156" fill="{ui["text"]}" font-size="8.6">GET /api/v1/status 200</text>

      <rect x="13" y="164" width="634" height="23" fill="{row_dns}"/>
      <text x="20" y="179" fill="{ui["text"]}" font-size="8.6">104</text><text x="52" y="179" fill="{ui["mute"]}" font-size="8.6">0.01894</text><text x="116" y="179" fill="{ui["text"]}" font-size="8.6">10.0.4.12</text><text x="224" y="179" fill="{ui["text"]}" font-size="8.6">1.1.1.1</text><text x="330" y="179" fill="{ui["cyan"]}" font-size="8.6" font-weight="700">DNS</text><text x="394" y="179" fill="{ui["text"]}" font-size="8.6">Standard query A rfs.tools</text>

      <rect x="13" y="187" width="634" height="23" fill="{row_bad}"/>
      <text x="20" y="202" fill="{ui["fault"]}" font-size="8.6" font-weight="700">105</text><text x="52" y="202" fill="{ui["fault"]}" font-size="8.6">0.02411</text><text x="116" y="202" fill="{ui["fault"]}" font-size="8.6">10.0.4.88</text><text x="224" y="202" fill="{ui["fault"]}" font-size="8.6">10.0.4.12</text><text x="330" y="202" fill="{ui["fault"]}" font-size="8.6" font-weight="700">TCP</text><text x="394" y="202" fill="{ui["fault"]}" font-size="8.6" font-weight="700">[TCP Retransmission] RST</text>

      <rect x="13" y="210" width="634" height="23" fill="{row_arp}"/>
      <text x="20" y="225" fill="{ui["text"]}" font-size="8.6">106</text><text x="52" y="225" fill="{ui["mute"]}" font-size="8.6">0.03105</text><text x="116" y="225" fill="{ui["text"]}" font-size="8.6">Real-Fru_01</text><text x="224" y="225" fill="{ui["text"]}" font-size="8.6">Broadcast</text><text x="330" y="225" fill="{ui["warning"]}" font-size="8.6" font-weight="700">ARP</text><text x="394" y="225" fill="{ui["text"]}" font-size="8.6">Who has 10.0.4.1?</text>
    </g>

    <!-- Bottom Packet Details + Hex pane -->
    <rect x="12" y="250" width="316" height="86" rx="4" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="8.5">
      <text x="22" y="268" fill="{ui["secondary"]}" font-weight="700">&gt; Frame 105: 60 bytes on wire</text>
      <text x="22" y="286" fill="{ui["text_soft"]}">&gt; Internet Protocol v4, Src: 10.0.4.88</text>
      <text x="22" y="304" fill="{ui["fault"]}">&gt; [SEQ/ACK analysis: Retransmission]</text>
      <text x="22" y="322" fill="{ui["mute"]}">  16-bit RGB colorfilters · AA contrast</text>
    </g>

    <rect x="336" y="250" width="312" height="86" rx="4" fill="{ui["code_bg"]}" stroke="{ui["border"]}" stroke-width="1"/>
    <g font-family="ui-monospace,Consolas,monospace" font-size="8.5">
      <text x="346" y="268"><tspan fill="{ui["subtle"]}">0000</tspan>  <tspan fill="{ui["text_soft"]}">ff ff ff ff ff ff 00 1b</tspan>  <tspan fill="{ui["accent"]}">21 a4 08 00</tspan></text>
      <text x="346" y="286"><tspan fill="{ui["subtle"]}">0010</tspan>  <tspan fill="{ui["text_soft"]}">45 00 00 3c 1c 46 40 00</tspan>  <tspan fill="{ui["secondary"]}">40 06 b1 e6</tspan></text>
      <text x="346" y="304"><tspan fill="{ui["subtle"]}">0020</tspan>  <tspan fill="{ui["text_soft"]}">0a 00 04 58 0a 00 04 0c</tspan>  <tspan fill="{ui["signal"]}">d3 ca 01 bb</tspan></text>
      <text x="346" y="322"><tspan fill="{ui["subtle"]}">0030</tspan>  <tspan fill="{ui["mute"]}">..E..&lt;.F@.@.....X......</tspan></text>
    </g>
    '''
    return _frame_shell(variant, f"[{slug}]", app_name, "COLORFILTERS", body, _standard_swatches(variant))
