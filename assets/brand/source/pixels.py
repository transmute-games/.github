"""Pixel drawing helpers: colors, outlines, dithering, lettering and image export."""

import math
import subprocess

from PIL import Image, ImageDraw

INK = "#141D18"
SCALE = 4

# Ordered-dither thresholds, matching the engine banner's Kit.java.
BAYER = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)

# Transmute Core's banner font. Each glyph is a character followed by one hex byte per row.
FONT_ROWS = """
A0E11111F111111 B1E11111E11111E C0E11101010110E D1E11111111111E E1F10101E10101F
F1F10101E101010 G0E11101711110F H1111111F111111 I1C08080808081C J0F02020202120C
K11121418141211 L1010101010101F M111B1515111111 N11191513111111 O0E11111111110E
P1E11111E101010 Q0E11111115120D R1E11111E141211 S0F10100E01011E T1F040404040404
U1111111111110E V11111111110A04 W11111115151B11 X11110A040A1111 Y11110A04040404
Z1F01020408101F a00000E010F110F b10101E1111111E c00000E1110110E d01010F1111110F
e00000E111F100E f0C101810101010 g00000F1111110F010E h10101E11111111
i10001010101010 k10101214181412 l10101010101010 m00001A15151515 n00001E11111111
o00000E1111110E p00001E1111111E1010 q00000F1111110F0101 r00001618101010
s00000F100E011E u0000111111110F v000011110A0A04 w0000111515150A
x0000110A040A11 y0000111111110F010E z00001F0204081F 00E11131519110E
20E11010204081F 31F02040201110E 402060A121F0202 51F101E0101110E 60608101E11110E
71F010204080808 80E11110E11110E 90E11110F01020C ,0000000000080810 .00000000000010
"""
FONT = {
    entry[0]: tuple(int(entry[i : i + 2], 16) for i in range(1, len(entry), 2))
    for entry in FONT_ROWS.split()
}
FONT |= {
    "1": (8, 24, 8, 8, 8, 8, 28),
    "j": (8, 0, 8, 8, 8, 8, 8, 8, 16),
    "t": (8, 8, 28, 8, 8, 8, 12),
}
GLYPH_COLUMNS = 5
SPACE_WIDTH = 3

# Heavy 7 x 9 capitals drawn for the Transmute Games name.
CAPITALS = {
    letter: rows.split()
    for letter, rows in {
        "T": "####### ####### ..###.. ..###.. ..###.. ..###.. ..###.. ..###.. ..###..",
        "R": "######. ####### ##...## ##...## ######. #####.. ##.###. ##..### ##...##",
        "A": "..###.. .#####. ###.### ##...## ##...## ####### ####### ##...## ##...##",
        "N": "##...## ###..## ####.## ####### ##.#### ##..### ##...## ##...## ##...##",
        "S": ".###### ####### ##..... ######. ####### .###### .....## ####### ######.",
        "M": "##...## ###.### ####### ####### ##.#.## ##...## ##...## ##...## ##...##",
        "U": "##...## ##...## ##...## ##...## ##...## ##...## ###.### ####### .#####.",
        "E": "####### ####### ##..... ######. ######. ##..... ##..... ####### #######",
        "G": ".#####. ####### ##...## ##..... ##.#### ##.#### ##...## ####### .#####.",
    }.items()
}
CAPITAL_WIDTH, CAPITAL_HEIGHT = 7, 9

# The name wears the hero's three bands: cream hat, sage face, green coat.
NAME_BANDS = (("#F3EFD0", "#D9D3A6"), ("#C6D1AF", "#A9B78E"), ("#8FBF6A", "#6C9A4E"))
NAME_SHADOW = "#33463A"


def rgb(color):
    return tuple(int(color[i : i + 2], 16) for i in (1, 3, 5))


def mix(first, second, amount):
    return tuple(round(a + (b - a) * amount) for a, b in zip(rgb(first), rgb(second)))


def canvas(width, height, color=INK):
    return Image.new("RGB", (width, height), color)


def outline(sprite, color=INK):
    """Fill every transparent pixel that touches the sprite."""
    source = sprite.load()
    result = sprite.copy()
    target = result.load()
    for y in range(sprite.height):
        for x in range(sprite.width):
            if source[x, y][3]:
                continue
            neighbors = ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if any(
                0 <= i < sprite.width and 0 <= j < sprite.height and source[i, j][3]
                for i, j in neighbors
            ):
                target[x, y] = rgb(color) + (255,)
    return result


def sprite_from_rows(rows, palette, width, height, left, top):
    """Turn rows of palette keys into an outlined sprite. A dot is transparent."""
    sprite = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    pixels = sprite.load()
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key != ".":
                pixels[x + left, y + top] = rgb(palette[key]) + (255,)
    return outline(sprite)


def disc(draw, center_x, center_y, radius, color):
    for y in range(int(center_y - radius) - 1, int(center_y + radius) + 2):
        for x in range(int(center_x - radius) - 1, int(center_x + radius) + 2):
            if (x - center_x) ** 2 + (y - center_y) ** 2 <= radius * radius:
                draw.point((x, y), fill=color)


def dithered_sky(image, top, bottom, colors, steps=12):
    """Dither a vertical gradient through three colors, as the engine banner does."""
    pixels = image.load()
    for y in range(max(0, top), min(image.height, bottom)):
        position = (y - top) / (bottom - top) * steps
        for x in range(image.width):
            step = math.floor(position + (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16)
            blend = min(1, step / steps) * 2
            index = min(1, int(blend))
            pixels[x, y] = mix(colors[index], colors[index + 1], blend - index)


def glyph_width(character):
    if character == " ":
        return SPACE_WIDTH
    return max(
        column + 1
        for row in FONT[character]
        for column in range(GLYPH_COLUMNS)
        if row >> (GLYPH_COLUMNS - 1 - column) & 1
    )


def text_width(content):
    return sum(glyph_width(character) + 1 for character in content) - 1


def draw_text(draw, x, y, content, color):
    for character in content:
        for row, bits in enumerate(FONT.get(character, ())):
            for column in range(GLYPH_COLUMNS):
                if bits >> (GLYPH_COLUMNS - 1 - column) & 1:
                    draw.point((x + column, y + row), fill=color)
        x += glyph_width(character) + 1


def draw_name(image, x, y, content, scale=2):
    """Draw the studio name in banded capitals with a drop shadow and outline."""
    margin = 4
    width = len(content) * (CAPITAL_WIDTH + 1) * scale - scale + 2 * margin
    layer = Image.new("RGBA", (width, CAPITAL_HEIGHT * scale + 2 * margin), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    cells = [
        (index * (CAPITAL_WIDTH + 1) + column, row, letter_row[column + 1 : column + 2] != "#")
        for index, letter in enumerate(content)
        for row, letter_row in enumerate(CAPITALS[letter])
        for column, key in enumerate(letter_row)
        if key == "#"
    ]
    for offset, shaded in ((scale, True), (0, False)):
        for column, row, right_edge in cells:
            left = margin + column * scale
            top = margin + row * scale + offset
            light, dark = NAME_BANDS[row // 3]
            draw.rectangle(
                [left, top, left + scale - 1, top + scale - 1],
                fill=NAME_SHADOW if shaded else light,
            )
            if right_edge and not shaded:
                draw.line([left + scale - 1, top, left + scale - 1, top + scale - 1], fill=dark)
    layer = outline(layer)
    image.paste(layer, (x - margin, y - margin), layer)


def save_png(image, path, scale=SCALE):
    image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST).save(
        path, optimize=True
    )


def save_gif(frames, path, frames_per_second):
    """Encode without extra dithering so every pixel stays crisp."""
    width, height = frames[0].size
    filters = (
        f"scale={width * SCALE}:{height * SCALE}:flags=neighbor,split[a][b];"
        "[a]palettegen=max_colors=256:stats_mode=full[p];"
        "[b][p]paletteuse=dither=none:diff_mode=rectangle"
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{width}x{height}", "-r", str(frames_per_second), "-i", "-",
         "-vf", filters, "-loop", "0", str(path)],
        input=b"".join(frame.tobytes() for frame in frames),
        check=True,
    )


def read_clip(path, start, duration):
    """Read part of a sibling banner back at its original pixel size."""
    width, height = 400, 222
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(duration), "-i", str(path),
         "-vf", f"scale={width}:{height}:flags=neighbor",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        check=True, capture_output=True,
    ).stdout
    size = width * height * 3
    if len(raw) < size:
        raise ValueError(f"{path}: no frames at {start}s")
    return [
        Image.frombytes("RGB", (width, height), raw[offset : offset + size])
        for offset in range(0, len(raw) - size + 1, size)
    ]
