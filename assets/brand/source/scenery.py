"""The moonlit world: land, trees, the hero and the cauldron."""

from dataclasses import dataclass
import math

from PIL import Image, ImageDraw, ImageOps

from pixels import INK, canvas, disc, dithered_sky, outline, sprite_from_rows

TILE = 16


@dataclass(frozen=True)
class Biome:
    sky: tuple
    hill: str
    lip: str
    side: str
    body: str
    pebble: str
    moon: tuple
    glow: tuple


BIOMES = {
    "core": Biome(
        sky=("#16251C", "#3B5A41", "#6E8E5E"), hill="#35483B",
        lip="#A5B47C", side="#647554", body="#45513D", pebble="#566149",
        moon=("#D8DDB3", "#BCC296"), glow=("#6C9A4E", "#8FBF6A", "#D4E8A8"),
    ),
    "minicraft": Biome(
        sky=("#121A2A", "#2F4A66", "#7096A6"), hill="#2C4256",
        lip="#E3EEEE", side="#7F9BA8", body="#46596B", pebble="#587082",
        moon=("#E4EDF2", "#BACBD6"), glow=("#3F7FA3", "#6FA8C9", "#D0ECF5"),
    ),
    "new": Biome(
        sky=("#24151A", "#6B3F38", "#C08A58"), hill="#4F3233",
        lip="#E2C68E", side="#AE8656", body="#6B4A38", pebble="#815C45",
        moon=("#F5E2B2", "#DCBE85"), glow=("#B9574A", "#E08A52", "#FBE3A6"),
    ),
}

# The hero, tiles and trees follow Transmute Core's assets/banner/SheetArt.java.
HERO_COLORS = {
    "c": "#F3EFD0", "C": "#D9D3A6", "f": "#C6D1AF", "F": "#A9B78E", "k": INK,
    "g": "#8FBF6A", "G": "#6C9A4E", "y": "#F2D77E", "Y": "#C79A3E", "v": "#9A84DA", "V": "#7B66BC",
}
HAT = (
    ".......vv...",
    ".....vvvV...",
    "....vvvV....",
    "....yyyY....",
    "...vvvvvV...",
    ".vvvvvvvvVV.",
)
HERO_BODY = (
    "..cccccccc..",
    "..ccccccCC..",
    ".cffffffff..",
    ".ffffffkkff.",
    ".ffffffkkff.",
    ".fffffffffF.",
    "..fffffffF..",
    "..gggggggg..",
    ".cgggggggGc.",
    ".cggggggGGc.",
    "..gggggGGG..",
)
STAND, JUMP = 0, 5
WALK = (1, 2, 3, 4)
HERO_LEGS = (
    ("..ggg..ggG..", "..cc....cc..", "..ccc...ccc."),
    (".ggg....gGG.", "cc.......cc.", "c........ccc"),
    ("...ggggg....", "...cc.cc....", "...ccc.cc..."),
    (".ggg...gGG..", ".cc.....ccc.", "ccc........."),
    ("....gggG....", "....cccc....", "....ccccc..."),
    ("..ggg..ggG..", ".ccc....ccc.", "............"),
)

# Trees are rectangles: left, top, width, height, color.
MEADOW_TREE = (
    (13, 20, 5, 12, "#85896A"), (17, 20, 1, 12, "#62664C"), (9, 1, 14, 6, "#7F9F70"),
    (3, 6, 26, 14, "#6B8661"), (7, 20, 18, 3, "#55704E"), (3, 16, 26, 4, "#5C7854"),
    (10, 3, 5, 2, "#A5C08E"), (6, 9, 4, 2, "#8FAC7E"), (20, 11, 4, 2, "#8FAC7E"),
)
CACTUS = (
    (13, 4, 7, 28, "#6F9F55"), (14, 4, 2, 28, "#8FBF6A"), (5, 12, 4, 9, "#6F9F55"),
    (5, 18, 9, 4, "#6F9F55"), (23, 8, 4, 9, "#6F9F55"), (19, 14, 8, 4, "#5C8A48"),
    (15, 2, 3, 2, "#D9705C"),
)
SNOWY_PINE = ((14, 27, 4, 5, "#6A4E32"),) + tuple(
    part
    for left, top, width in ((12, 3, 8), (9, 9, 14), (6, 15, 20), (3, 21, 26))
    for part in (
        (left, top, width, 6, "#4F7A74"),
        (left + 2, top - 1, width - 4, 2, "#F1F6F4"),
        (left, top + 1, 3, 1, "#F1F6F4"),
        (left + width - 3, top + 1, 3, 1, "#D6E4E6"),
    )
)


def tree_sprite(parts, edge):
    sprite = Image.new("RGBA", (34, 33), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sprite)
    for left, top, width, height, color in parts:
        draw.rectangle([left + 1, top + 1, left + width, top + height], fill=color)
    return outline(sprite, edge)


TREES = {
    "core": tree_sprite(MEADOW_TREE, "#1B261C"),
    "minicraft": tree_sprite(SNOWY_PINE, "#24343C"),
    "new": tree_sprite(CACTUS, "#3A2A1C"),
}


def draw_moon(draw, center_x, center_y, radius, colors):
    disc(draw, center_x, center_y, radius + 0.3, colors[0])
    for x, y, size in ((-0.33, -0.2, 0.17), (0.33, 0.33, 0.27)):
        disc(
            draw, round(center_x + x * radius), round(center_y + y * radius),
            max(1, size * radius), colors[1],
        )


def draw_hills(draw, width, horizon, color, phase, height=1.0):
    for x in range(width):
        position = x + phase
        rise = (
            18 + 18 * math.sin(position / 41) + 12 * math.sin(position / 23 + 1.3)
            + 5 * math.sin(position / 97)
        )
        draw.line([x, round(horizon - rise * height), x, horizon], fill=color)


def grass_tile(biome):
    tile = canvas(TILE, TILE, biome.side)
    draw = ImageDraw.Draw(tile)
    draw.rectangle([0, 0, 15, 3], fill=biome.lip)
    for x in range(0, TILE, 4):
        draw.rectangle([x, 4, x + 1, 4 + (x // 4 & 1)], fill=biome.lip)
    draw.rectangle([0, 13, 15, 15], fill=biome.body)
    for x in range(1, TILE, 5):
        draw.rectangle([x, 12, min(15, x + 1), 12], fill=biome.body)
    return tile


def earth_tile(biome, large_pebbles):
    tile = canvas(TILE, TILE, biome.body)
    draw = ImageDraw.Draw(tile)
    pebbles = ((2, 4, 5, 6), (10, 10, 13, 12)) if large_pebbles else ((4, 9, 6, 10), (11, 2, 12, 3))
    for pebble in pebbles:
        draw.rectangle(pebble, fill=biome.pebble)
    return tile


def draw_land(image, biome, left, right, top):
    """Tile a ledge from its grass top down to the bottom of the image."""
    grass = grass_tile(biome)
    earth = {large: earth_tile(biome, large) for large in (True, False)}
    for x in range(left, right, TILE):
        for depth, y in enumerate(range(top, image.height, TILE)):
            large = (x // TILE * 7 + depth * 3) % 3 != 0
            image.paste(earth[large] if depth else grass, (x, y))


def hero_sprite(pose, facing_left=False):
    """Core's hero in an alchemist's hat. The feet sit one pixel above the bottom edge."""
    rows = HAT + HERO_BODY + HERO_LEGS[pose]
    sprite = sprite_from_rows(rows, HERO_COLORS, 16, len(rows) + 2, left=2, top=1)
    return ImageOps.mirror(sprite) if facing_left else sprite


def block_sprite(biome):
    """A 12-pixel piece of a biome, small enough to carry."""
    sprite = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
    sprite.paste(grass_tile(biome).crop((0, 0, 12, 8)), (1, 1))
    draw = ImageDraw.Draw(sprite)
    draw.rectangle([1, 9, 12, 12], fill=biome.body)
    draw.rectangle([3, 10, 5, 11], fill=biome.pebble)
    draw.rectangle([9, 9, 10, 10], fill=biome.pebble)
    return outline(sprite)


BLOCKS = {name: block_sprite(biome) for name, biome in BIOMES.items()}


def cauldron_sprite(glow, time=0):
    """An iron pot whose front is a game controller."""
    width, height = 28, 20
    shadow, iron, light, rim = "#2A3530", "#3A4842", "#4E5F57", "#71857A"
    sprite = Image.new("RGBA", (width + 6, height + 8), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sprite)
    center = (width + 5) / 2
    for y in range(height):
        curve = (y - height * 0.38) / (height * 0.66)
        half = width / 2 * math.sqrt(max(0, 1 - curve * curve)) if y > 2 else width / 2
        left, right = round(center - half + 0.5), round(center + half - 0.5)
        draw.line([left, y + 3, right, y + 3], fill=iron)
        draw.line([left, y + 3, left + int(half * 0.45), y + 3], fill=light)
        draw.line([right - int(half * 0.35), y + 3, right, y + 3], fill=shadow)
    left, right = round(center - width / 2 + 0.5) - 1, round(center + width / 2 - 0.5) + 1
    draw.rectangle([left, 2, right, 5], fill=rim)
    draw.line([left, 5, right, 5], fill=iron)
    draw.rectangle([left + 3, 2, right - 3, 3], fill=glow[1])
    for index in range(3):
        x = left + 4 + (index * 9 + time // 3 * 2) % (width - 8)
        draw.line([x, 2, x + 2, 2], fill=glow[2])
    for x in (int(center - width * 0.28), int(center + width * 0.28) - 2):
        draw.rectangle([x, height + 2, x + 3, height + 4], fill=iron)

    middle = 3 + int(height * 0.56)
    pad = int(center - width * 0.2)
    draw.rectangle([pad - 3, middle, pad + 4, middle + 1], fill=glow[2])
    draw.rectangle([pad, middle - 3, pad + 1, middle + 4], fill=glow[2])
    buttons = int(center + width * 0.24)
    for x, y in ((0, -3), (-3, 0), (3, 0), (0, 3)):
        draw.rectangle(
            [buttons + x, middle + y, buttons + x + 1, middle + y + 1], fill=glow[2]
        )
    return outline(sprite)


def flask_sprite():
    """The Transmute Games logo: a whole moonlit world inside a potion flask."""
    size = 48
    center_x, center_y, radius = 23.5, 27.5, 17
    glass, shine = "#E3EEEE", "#FFFFFF"
    biome = BIOMES["core"]
    sprite = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sprite)
    disc(draw, center_x, center_y, radius + 1.6, INK)
    draw.rectangle([16, 4, 31, 13], fill=INK)
    disc(draw, center_x, center_y, radius + 0.4, glass)
    draw.rectangle([17, 7, 30, 13], fill=glass)

    world = canvas(size, size)
    dithered_sky(world, 6, 40, ("#22392B", "#547F58", "#A3C484"))
    scene = ImageDraw.Draw(world)
    draw_moon(scene, 31, 20, 5, ("#F3EFD0", "#D8DDB3"))
    draw_hills(scene, size, 34, "#3F5F48", phase=30, height=0.3)
    scene.rectangle([0, 33, size, size], fill=biome.body)
    scene.rectangle([0, 33, size, 37], fill="#6C9A4E")
    scene.rectangle([0, 32, size, 34], fill="#B9D88A")
    for x in range(0, size, 4):
        scene.line([x, 35, x + 1, 35], fill="#B9D88A")
    for x, y in ((13, 40), (24, 41), (31, 39)):
        scene.rectangle([x, y, x + 2, y + 1], fill=biome.pebble)
    for box, color in (
        ((15, 27, 18, 32), INK), ((16, 28, 17, 32), "#A08A5E"),
        ((10, 19, 23, 27), INK), ((12, 17, 21, 28), INK),
        ((11, 20, 22, 26), "#6B9A58"), ((13, 18, 20, 21), "#8FBF6A"),
        ((11, 25, 22, 26), "#527A48"), ((14, 19, 16, 19), "#D4E8A8"),
    ):
        scene.rectangle(box, fill=color)
    window = Image.new("1", (size, size), 0)
    disc(ImageDraw.Draw(window), center_x, center_y, radius - 1.4, 1)
    ImageDraw.Draw(window).rectangle([19, 7, 28, 13], fill=1)
    sprite.paste(world, (0, 0), window)

    draw.rectangle([15, 5, 32, 8], fill=INK)
    draw.rectangle([16, 6, 31, 7], fill=glass)
    draw.rectangle([17, 0, 30, 5], fill=INK)
    draw.rectangle([18, 1, 29, 4], fill="#B9854F")
    draw.line([18, 1, 29, 1], fill="#E0B078")
    draw.line([18, 5, 29, 5], fill="#6A4E32")
    for y in range(20, 26):
        draw.point((9 if y > 22 else 10, y), fill=shine)
    return sprite
