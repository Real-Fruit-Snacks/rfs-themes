"""Render matching 1080p, 4K and preview art from the installed theme palette."""
from __future__ import annotations

from random import Random
import struct
import zlib

from rfs_palette import VARIANTS, hex_to_rgb, rgb_to_hex

# Symmetric 4x4 Bayer ordered dithering offsets in (0, 1) -> +-0.5/255 step
_BAYER4_OFFSETS: tuple[tuple[float, float, float, float], ...] = (
    (0.5 / 16.0, 8.5 / 16.0, 2.5 / 16.0, 10.5 / 16.0),
    (12.5 / 16.0, 4.5 / 16.0, 14.5 / 16.0, 6.5 / 16.0),
    (3.5 / 16.0, 11.5 / 16.0, 1.5 / 16.0, 9.5 / 16.0),
    (15.5 / 16.0, 7.5 / 16.0, 13.5 / 16.0, 5.5 / 16.0),
)


# ---------------------------------------------------------------------------
# Pure-Python sRGB <-> Linear <-> Oklab + Deterministic PNG Encoder
# ---------------------------------------------------------------------------

def _srgb_to_linear(v: float) -> float:
    c = v / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c: float) -> float:
    if c <= 0.0:
        return 0.0
    if c >= 1.0:
        return 255.0
    v = 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055
    return v * 255.0


def _rgb_to_oklab(r: int, g: int, b: int) -> tuple[float, float, float]:
    rl, gl, bl = _srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b)
    l = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
    m = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
    s = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def _oklab_to_srgb(L: float, a: float, b: float) -> tuple[float, float, float]:
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ * l_ * l_, m_ * m_ * m_, s_ * s_ * s_
    return (
        _linear_to_srgb(+4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s),
        _linear_to_srgb(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s),
        _linear_to_srgb(-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s),
    )


def _sample_oklab_stops(
    stops: list[tuple[float, tuple[float, float, float]]],
    t: float,
) -> tuple[float, float, float]:
    for idx in range(len(stops) - 1):
        p0, c0 = stops[idx]
        p1, c1 = stops[idx + 1]
        if t <= p1 or idx == len(stops) - 2:
            u = 0.0 if p1 <= p0 else max(0.0, min(1.0, (t - p0) / (p1 - p0)))
            return _oklab_to_srgb(
                c0[0] + (c1[0] - c0[0]) * u,
                c0[1] + (c1[1] - c0[1]) * u,
                c0[2] + (c1[2] - c0[2]) * u,
            )
    return _oklab_to_srgb(*stops[-1][1])


def _png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type)
    crc = zlib.crc32(data, crc) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def _encode_png_rgb(width: int, height: int, raw_scanlines: bytes) -> bytes:
    """Write a deterministic 8-bit Truecolor RGB PNG (no tIME chunk)."""
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(raw_scanlines, level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"sRGB", b"\x00")
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def wallpaper(vid: str, width: int, height: int) -> bytes:
    """A quiet left margin for desktop icons, with the sun over the right third.

    Work in a 1920 by 1080 coordinate system. Render each size from the same
    seed and the actual palette so a small preview also shows the right artwork.
    """
    ui = VARIANTS[vid]["ui"]
    daylight = vid == "cyclorama-day"
    cool = vid == "cyclorama-steel"
    steel = ui["beam_start"]
    accent = ui["accent"]
    base = ui["bg"]
    ink = ui["text"]
    rim = ui["secondary"] if daylight else ui["steel_wash"]
    sx, sy, radius, shore = 1296, 594, 139, 747
    scale = width / 1920
    rng = Random(414)
    rows = [bytearray(1 + width * 3) for _ in range(height)]

    def paint(a, b, weight):
        endpoints = [(0, _rgb_to_oklab(*hex_to_rgb(a))), (1, _rgb_to_oklab(*hex_to_rgb(b)))]
        return rgb_to_hex(_sample_oklab_stops(endpoints, weight))

    def stroke(y, x1, x2, color):
        if not 0 <= y < height:
            return
        left, right = max(0, round(x1 * scale)), min(width, round(x2 * scale))
        if right > left:
            rows[y][1 + 3 * left:1 + 3 * right] = bytes(hex_to_rgb(color)) * (right - left)

    def line(x1, y1, x2, y2, color, size=1):
        count = max(1, round(max(abs(x1 - x2), abs(y1 - y2)) * scale))
        for step in range(count + 1):
            x = x1 + (x2 - x1) * step / count
            y = round((y1 + (y2 - y1) * step / count) * scale)
            stroke(y, x, x + max(1 / scale, size), color)

    def shape(points, color):
        top = max(0, int(min(y for _, y in points) * scale))
        end = min(height, int(max(y for _, y in points) * scale) + 1)
        edges = list(zip(points, points[1:] + points[:1], strict=True))
        for y in range(top, end):
            level = (y + .5) / scale
            cuts = sorted(x + (level - a) * (xx - x) / (b - a)
                          for (x, a), (xx, b) in edges if min(a, b) <= level < max(a, b))
            for x, xx in zip(cuts[::2], cuts[1::2], strict=False):
                stroke(y, x, xx, color)

    # Dither a vertical Oklab sky over a wide horizontal pool of light.
    # Translation tables avoid millions of Python-level pixel operations.
    horizon = paint(steel, accent, .38 if cool else .74)
    upper = paint(rim, steel, .27 if daylight else .16)
    lake = paint(steel, base, .28 if daylight else .45)
    stops = [(0, base), (.15, base), (.55, upper), (.81, horizon), (1, paint(horizon, base, .14))]
    if daylight:
        stops = [(0, base), (.42, paint(steel, base, .6)), (.82, base), (1, ui["beacon_wash"])]
    profile = [(t, _rgb_to_oklab(*hex_to_rgb(c))) for t, c in stops]
    colors = [hex_to_rgb(base), hex_to_rgb(paint(rim, base, .55))]
    powers = [bytes(round(255 / (1 + ((x / scale - sx) / spread) ** 2))
                    for x in range(width)) for spread in (490, 765)]
    for y in range(height):
        fy = y / scale
        water = fy >= shore
        t = (fy - shore) / (1080 - shore) if water else fy / shore
        peak = hex_to_rgb(paint(lake, rim, t)) if water else _sample_oklab_stops(profile, t)
        far = colors[water]
        for channel in range(3):
            lo, hi = far[channel], peak[channel]
            delta = (hi - lo) / 255
            for offset, bias in enumerate(_BAYER4_OFFSETS[y % 4]):
                lut = bytes(max(0, min(255, int(lo + value * delta + bias))) for value in range(256))
                rows[y][1 + 3 * offset + channel::12] = powers[water][offset::4].translate(lut)

    if not daylight:
        for _ in range(165):
            x, y = rng.randrange(510, 1916), rng.randrange(80, 475)
            distance = (x - sx)**2 + (y - sy)**2
            if distance > (radius+8)**2:
                color = paint(upper, ink, rng.uniform(.16, .76))
                stroke(round(y * scale), x, x + rng.uniform(.55, 2.3), color)

    rng.seed(183)
    dawn = VARIANTS["cyclorama-dawn"]["ui"]
    if cool:
        sun_top, sun_edge = paint(accent, ui["on_accent"], .5), accent
    elif daylight:
        sun_top, sun_edge = dawn["accent"], dawn["accent_vivid"]
    else:
        sun_top, sun_edge = paint(accent, ui["warning"], .67), ui["accent_vivid"]
    for y in range(round((sy - radius) * scale), round((sy + radius) * scale)):
        offset = (y + .5) / scale - sy
        if offset >= 0 and offset % 15 < 2.3 + offset / 37:
            continue
        half = max(0, radius**2 - offset**2) ** .5
        color = paint(sun_top, sun_edge, .5 + offset / (2 * radius))
        stroke(y, sx - half, sx + half, color)
    for rad, halo in ((154, .2), (183, .12), (243, .09)):
        for y in range(round((sy-rad) * scale), round((sy+rad) * scale)):
            level = (y+.5) / scale
            offset = level - sy
            if abs(offset) >= rad:
                continue
            half = (rad**2 - offset**2)**.5
            thick = min(4, .8 * rad / max(1, half))
            for sign in (-1, 1):
                x = sx + half * sign
                pos = max(1, round(x * scale) * 3 + 1)
                under = rgb_to_hex(rows[y][pos:pos+3])
                stroke(y, x, x + thick, paint(under, sun_top, halo))

    # Construct each ridge from the same broad peaks at all resolutions.
    # Broken edges and a lighter face toward the sun give the slopes depth.
    def edge(xa, ya, xb, yb):
        if xb - xa <= 5:
            return [(xa, ya)]
        mx = (xa + xb) * .5
        my = (ya + yb) * .5 + rng.uniform(-1, 1) * (xb - xa)**.67 * .7
        return edge(xa, ya, mx, my) + edge(mx, my, xb, yb)

    mountain = paint(steel, base, .6 if daylight else .54)
    nearest = paint(steel, base, .14) if daylight else paint(rim, base, .82)
    for n, (left, right, strength) in enumerate([
        ([(0,590),(441,544),(630,613),(827,472),(978,588),(1044,545),(1168,658),(1223,625),(1300,747)],
         [(1280,747),(1403,632),(1452,665),(1610,480),(1684,526),(1771,470),(1920,525)], .13),
        ([(0,524),(254,576),(414,459),(624,592),(737,551),(852,654),(965,619),(1070,708),(1160,674),(1262,750)],
         [(1314,754),(1430,681),(1515,699),(1609,581),(1708,604),(1861,414),(1920,473)], .32),
        ([(0,625),(290,693),(383,628),(648,440),(759,625),(890,706),(1013,658),(1082,724),(1210,759)],
         [(1400,758),(1535,685),(1641,610),(1747,546),(1822,625),(1920,535)], .51),
        ([(0,701),(278,636),(412,677),(545,588),(790,744),(944,721),(1060,793)],
         [(1503,785),(1654,713),(1756,632),(1818,671),(1920,575)], .79),
        ([(0,575),(88,648),(235,601),(365,752),(565,699),(699,786),(917,822)],
         [(1639,814),(1731,742),(1795,722),(1920,679)], .97),
    ]):
        for side, peaks in enumerate((left, right)):
            floor = peaks[-1 if not side else 0][1]
            shade = paint(mountain, nearest, strength)
            tint = paint(shade, horizon, .32 if n == 0 else .10 if n == 1 else 0)
            ridge = []
            for (x1, y1), (x2, y2) in zip(peaks, peaks[1:], strict=False):
                ridge.extend(edge(x1, y1, x2, y2))
            ridge.append(peaks[-1])
            first, last = peaks[0][0], peaks[-1][0]
            shape(ridge + [(last, floor), (first, floor)], tint)
            towards = -1 if side else 1

            # Follow the contours with long sloping facets, leaving the
            # near shore quiet enough for labels and the taskbar.
            step = 5
            if n < 3:
                for i in range(0, len(ridge)-1, step):
                    a, b = ridge[i], ridge[min(i+step, len(ridge)-1)]
                    light = (b[1] - a[1]) * towards
                    if min(a[1], b[1]) > floor - 19:
                        continue
                    glint = rng.uniform(.04, .23) * (1-strength)
                    facing = light > 0
                    face = paint(tint, base if daylight else steel, glint) if facing else paint(tint, rim, glint)
                    length = min(144, max(0, floor-max(a[1],b[1])))
                    run = rng.uniform(.15, .75)*length*towards
                    tip_y = max(a[1],b[1])+length*rng.uniform(.45,1)
                    tip_x = min(last, max(first, a[0]+run))
                    tip = (tip_x, tip_y)
                    top = ridge[i:i+step+1]
                    shape(top+[tip],face)
                    if min(a[1], b[1]) < (620-18*n) and facing:
                        snow = paint(face, base if daylight else ink, rng.uniform(.16,.46)*(1-strength))
                        tip = (a[0]+(tip_x-a[0])*.54, max(a[1],b[1])+length*rng.uniform(.09,.27))
                        shape(top+[tip], snow)
                pen = paint(tint, base if daylight else steel, .08)
                for i in range(0,len(ridge)-4,2):
                    x1, y1 = ridge[i]
                    x2, y2 = ridge[i+2]
                    if (y2-y1)*towards <= 0 or min(y1, y2) >= floor-24:
                        continue
                    for shift in range(2,11,2):
                        a = (x1 + (x1-sx)*shift*.002, y1+(floor-y1)*shift/14)
                        b = (x2 + (x2-sx)*shift*.002, y2+(floor-y2)*shift/14)
                        line(*a,*b,pen,.85)
            else:
                for x,y in ridge[::2]:
                    if y >= floor-3:
                        continue
                    h = rng.uniform(5,22)*(n-2)
                    width_tree = h*.15
                    for t in (.58,.79,1):
                        shape([(x-t*width_tree,y-h*(1-t)),(x,y-h*t),(x+t*width_tree,y-h*(1-t))],tint)
                    stroke(round(y*scale), x-2,x+2,tint)

            # A wide shadow follows the banks. Draw it for every scanline
            # so the 4K export has the same silhouette as the smaller sizes.
            length = (82, 107, 128, 149, 190)[n]
            spread = [rng.uniform(-.04, .04) * k**.93 for k in range(length+1)]
            for y in range(round(floor * scale), round((floor+length)*scale)):
                t = max(0, (y / scale - floor) / length)
                if t >= 1:
                    break
                inset = (t**.82 + .11*t*t) * (last-first)
                x = first+inset if side else last-inset
                x += spread[int(t*length)] * 5
                color = paint(shade, lake, .1+.63*t)
                stroke(y, x if side else first, last if side else x, color)

    for _ in range(430):
        x = rng.uniform(10, 1900)
        y = round(rng.uniform(832, 1064)*scale)
        pos = round(x*scale)*3+1
        color = rgb_to_hex(rows[y][pos:pos+3])
        stroke(y, x-8, x+rng.uniform(3,66), paint(color, steel, rng.uniform(.02,.17)))

    # A short path of broken gold or blue light across the water.
    for _ in range(620):
        t = rng.random()
        x = sx + rng.uniform(-1,1)**3 * (60 + 197*t)
        y = 753 + 323*t
        length = rng.uniform(5,28) * (1 + t)
        strength = max(.08, 1-abs(sx-x)/(76+t*150)) * (1-.7*t)
        glow = paint(lake, sun_top, rng.uniform(.26,1) * strength)
        for j in range(max(1, round(scale*rng.uniform(.5,1.7)))):
            stroke(round(y*scale)+j, x-length/2, x+length/2, glow)

    for x, y, size in ((1539,422,14),(1589,385,9),(1630,403,7),(1494,458,6)):
        for sign in (-1,1):
            line(x, y, x+sign*size*.44, y-size*.46, rim, 2)
            line(x+sign*size*.44, y-size*.46, x+sign*size, y-size*.59, rim, 1.3)
    return _encode_png_rgb(width, height, b"".join(rows))
