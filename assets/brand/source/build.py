"""Draw every Transmute Games brand image.

Run from the repository root with Pillow and ffmpeg available:

    uv run --with pillow==12.0.0 python assets/brand/source/build.py \
        --core-banner PATH/transmute-core/assets/banner.gif \
        --minicraft-banner PATH/minicraft/brand/banner.gif
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from banner import FRAMES_PER_SECOND, STARS, STILL_FRAME, banner_frames
from pixels import canvas, dithered_sky, draw_name, draw_text, save_gif, save_png
from scenery import (
    BIOMES, BLOCKS, STAND, TREES, cauldron_sprite, draw_hills, draw_land, draw_moon, flask_sprite,
    hero_sprite,
)

BRAND = Path(__file__).resolve().parent.parent
NIGHT = ("#101A14", "#1B2C21", "#2F4A37")


def avatar():
    image = canvas(48, 48)
    dithered_sky(image, 0, 48, NIGHT)
    draw = ImageDraw.Draw(image)
    for star in ((4, 7), (9, 13), (40, 4), (44, 12), (3, 41), (45, 43)):
        draw.point(star, fill="#C6D1AF")
    flask = flask_sprite()
    image.paste(flask, (0, 0), flask)
    return image


def logo():
    """The flask beside the name, with a clear background."""
    image = Image.new("RGBA", (212, 56), (0, 0, 0, 0))
    flask = flask_sprite()
    image.paste(flask, (4, 4), flask)
    draw_name(image, 62, 6, "TRANSMUTE")
    draw_name(image, 62, 31, "GAMES")
    return image


def social_preview():
    image = canvas(320, 160)
    biome = BIOMES["core"]
    ground = 130
    dithered_sky(image, 0, ground + 6, biome.sky)
    draw = ImageDraw.Draw(image)
    for x, y in STARS:
        draw.point((x % 320, y), fill="#C6D1AF")
    draw_moon(draw, 272, 34, 19, biome.moon)
    draw_hills(draw, 320, ground, biome.hill, phase=60)
    draw_land(image, biome, 0, 320, ground)
    pot, hero, tree = cauldron_sprite(biome.glow), hero_sprite(STAND), TREES["core"]
    image.paste(tree, (286, ground - 32), tree)
    image.paste(pot, (244, ground + 1 - pot.height), pot)
    image.paste(hero, (222, ground + 1 - hero.height), hero)
    image.paste(BLOCKS["minicraft"], (250, 78), BLOCKS["minicraft"])
    for index, block in enumerate(BLOCKS.values()):
        image.paste(block, (20 + index * 20, 112), block)
    draw_name(image, 18, 16, "TRANSMUTE", scale=3)
    draw_name(image, 18, 52, "GAMES", scale=3)
    draw_text(draw, 20, 92, "Pick one and play", "#F3EFD0")
    return image


def main():
    parser = argparse.ArgumentParser(description="Draw the Transmute Games brand images.")
    parser.add_argument("--core-banner", type=Path, required=True)
    parser.add_argument("--minicraft-banner", type=Path, required=True)
    options = parser.parse_args()

    save_png(avatar(), BRAND / "avatar.png", scale=20)
    save_png(logo(), BRAND / "logo.png")
    save_png(social_preview(), BRAND / "social-preview.png")
    frames = banner_frames(options.core_banner, options.minicraft_banner)
    save_png(frames[STILL_FRAME], BRAND / "banner.png")
    save_gif(frames, BRAND / "banner.gif", FRAMES_PER_SECOND)


if __name__ == "__main__":
    main()
