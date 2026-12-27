"""The animated banner: the hero fetches a block, and the land turns into another game's."""

import math
import random

from PIL import ImageDraw

from pixels import INK, canvas, dithered_sky, draw_name, draw_text, mix, read_clip, text_width
from scenery import (
    BIOMES, BLOCKS, JUMP, STAND, TREES, WALK, cauldron_sprite, draw_hills, draw_land, draw_moon,
    hero_sprite,
)

WIDTH, HEIGHT = 400, 222
GROUND = 176
HILLSIDE_LEFT, HILLSIDE_TOP = 212, 36
WINDOW_X, WINDOW_Y, WINDOW_WIDTH, WINDOW_HEIGHT = 228, 54, 152, 104
CAULDRON_X = 182
HERO_HOME, HERO_AT_SHELF = 146, 20

GAMES = (
    ("core", "Transmute Core", "Make a game with it", "An engine for 2D pixel games"),
    ("minicraft", "Minicraft", "Survive the night", "A survival game made with it"),
    ("new", "New game", "Start from a template", "One command, a game to change"),
)
ORDER = [game[0] for game in GAMES]
CAPTIONS = {game[0]: game[3] for game in GAMES}
QUIET_TEXT = {"core": "#C6D1AF", "minicraft": "#D5DBDE", "new": "#EBD9C2"}

FRAMES_PER_SECOND = 12.5
SCENE_FRAMES = 52
CHANGE_FRAMES = 12
STILL_FRAME = 10
# Frames at which the hero starts running, reaches the shelf, holds the block and jumps.
RUN, CATCH, CARRY, TOSS = 4, 22, 27, 45

BLOCK = 8
STARS = [
    (random.Random(i * 7 + 1).randrange(WIDTH), random.Random(i * 13 + 5).randrange(6, 120))
    for i in range(46)
]


def shelf_y(row):
    return 68 + row * 25


def world(name):
    biome = BIOMES[name]
    image = canvas(WIDTH, HEIGHT)
    dithered_sky(image, 0, GROUND + 6, biome.sky)
    draw = ImageDraw.Draw(image)
    for star in STARS:
        draw.point(star, fill=mix(biome.sky[1], biome.moon[0], 0.75))
    draw_moon(draw, 186, 38, 14, biome.moon)
    draw_hills(draw, WIDTH, GROUND, biome.hill, phase=20)
    draw_land(image, biome, 0, WIDTH, GROUND)
    draw_land(image, biome, HILLSIDE_LEFT, WIDTH, HILLSIDE_TOP)
    tree = TREES[name]
    image.paste(tree, (64, GROUND - 32), tree)
    for x, height, bright in (
        (3, 4, True), (6, 6, False), (103, 4, False), (106, 6, True), (109, 4, False), (112, 3, True),
        (204, 4, False), (207, 3, True),
    ):
        color = biome.lip if bright else biome.glow[1]
        draw.line([x, GROUND - height, x, GROUND - 1], fill=color)
    draw.line([126, GROUND - 7, 126, GROUND - 1], fill=biome.glow[0])
    draw.rectangle([125, GROUND - 10, 127, GROUND - 8], fill="#F2D77E")
    draw.point((126, GROUND - 9), fill="#D9705C")
    draw.rectangle(
        [WINDOW_X - 3, WINDOW_Y - 3, WINDOW_X + WINDOW_WIDTH + 2, WINDOW_Y + WINDOW_HEIGHT + 2],
        fill=INK,
    )
    return image


def crop_window(frame, left, top):
    return frame.crop((left, top, left + WINDOW_WIDTH, top + WINDOW_HEIGHT))


def template_clip(core_banner):
    """Follow the player square through Core's platformer template, at half speed."""
    clip, camera = [], None
    for frame in read_clip(core_banner, 17.6, 3)[9:25]:
        player = min(
            index % WIDTH
            for index, (red, _, blue) in enumerate(frame.getdata())
            if blue > 220 and red < 140
        )
        target = min(216, max(130, player - 70))
        halfway = target if camera is None else (camera + target) // 2
        clip += [crop_window(frame, halfway, 90), crop_window(frame, target, 90)]
        camera = target
    return clip


def game_clips(core_banner, minicraft_banner):
    def cut(path, start, duration, left, top):
        return [crop_window(frame, left, top) for frame in read_clip(path, start, duration)]

    clips = {
        "core": cut(core_banner, 3.3, 1.9, 178, 62) + cut(core_banner, 6.3, 1.85, 176, 50),
        "minicraft": cut(minicraft_banner, 0.2, 1.8, 196, 50)
        + cut(minicraft_banner, 9.8, 2.0, 200, 55),
        "new": template_clip(core_banner),
    }
    return {
        name: (clip + [clip[-1]] * SCENE_FRAMES)[:SCENE_FRAMES] for name, clip in clips.items()
    }


def block_order(width, height, left, top, jitter):
    """Say how soon each block of a picture changes, spreading out from the cauldron."""
    return {
        (x, y): math.hypot(x + left + 4 - CAULDRON_X, (y + top + 4 - GROUND + 24) * 1.2) / 300
        + jitter.uniform(-0.05, 0.05)
        for x in range(0, width, BLOCK)
        for y in range(0, height, BLOCK)
    }


def change_blocks(before, after, progress, glow, order):
    image = before.copy()
    draw = ImageDraw.Draw(image)
    for (x, y), start in order.items():
        if start < progress - 0.08:
            image.paste(after.crop((x, y, x + BLOCK, y + BLOCK)), (x, y))
        elif start < progress:
            draw.rectangle([x, y, x + 7, y + 7], fill=glow[1])
            draw.rectangle([x + 1, y + 1, x + 5, y + 5], fill=glow[2])
    return image


def draw_menu(image, name, selected, taken):
    draw = ImageDraw.Draw(image)
    glow = BIOMES[name].glow
    for row, (game, title, action, _) in enumerate(GAMES):
        y = shelf_y(row)
        active = game == selected
        if active:
            draw.rectangle([14, y - 1, 16, y + 17], fill=glow[2])
        for x_shift, y_shift in ((1, 1), (1, 0), (0, 1), (-1, 0), (0, -1)):
            draw_text(draw, 40 + x_shift, y + y_shift, title, INK)
            draw_text(draw, 40 + x_shift, y + 10 + y_shift, action, INK)
        draw_text(draw, 40, y, title, glow[2] if active else "#F7F7F2")
        draw_text(draw, 40, y + 10, action, "#F7F7F2" if active else QUIET_TEXT[name])
        if game not in taken:
            image.paste(BLOCKS[game], (21, y + 2), BLOCKS[game])


def draw_caption(image, name):
    draw = ImageDraw.Draw(image)
    caption = CAPTIONS[name]
    width = text_width(caption)
    left = WINDOW_X + WINDOW_WIDTH // 2 - width // 2
    draw.rectangle([left - 8, GROUND + 20, left + width + 7, GROUND + 36], fill=INK)
    draw.rectangle(
        [left - 7, GROUND + 21, left + width + 6, GROUND + 35], fill=mix(INK, BIOMES[name].body, 0.35)
    )
    draw_text(draw, left, GROUND + 25, caption, BIOMES[name].glow[2])


def draw_cauldron(image, glow, time, burst):
    sprite = cauldron_sprite(glow, time)
    image.paste(sprite, (165, GROUND - sprite.height + 1), sprite)
    draw = ImageDraw.Draw(image)
    for index in range(6):
        rise = (time * 0.045 + index * 0.618) % 1
        x = round(CAULDRON_X + math.sin(index * 2.3 + rise * 4) * 8)
        y = round(GROUND - 26 - rise * 26)
        size = 2 if index % 2 else 1
        draw.rectangle([x, y, x + size - 1, y + size - 1], fill=glow[2 if index % 2 else 1])
    if burst <= 0:
        return
    for index in range(18):
        angle = -math.pi * (index + 0.5) / 18
        distance = 8 + (1 - burst) * 40 + index * 7 % 7
        x = round(CAULDRON_X + distance * math.cos(angle))
        y = round(GROUND - 24 + distance * math.sin(angle))
        size = 2 if index % 3 else 3
        draw.rectangle(
            [x, y, x + size - 1, y + size - 1], fill=glow[2] if index % 2 else "#FFFFFF"
        )


def hero_action(step, row):
    """Return the hero's pose, x, height, facing and block position for one step."""
    held = None
    if step < RUN:
        return STAND, HERO_HOME, 0, False, held
    if step < CATCH:
        x = HERO_HOME + (HERO_AT_SHELF - HERO_HOME) * (step - RUN + 1) / (CATCH - RUN)
        return WALK[step // 2 % 4], x, 0, True, held
    if step < CARRY:
        top, bottom = shelf_y(row) + 2, GROUND - 35
        fall = ((step - CATCH + 1) / (CARRY - CATCH)) ** 2
        return STAND, HERO_AT_SHELF, 0, False, (21, top + (bottom - top) * fall)
    if step < TOSS:
        x = HERO_AT_SHELF + (HERO_HOME - HERO_AT_SHELF) * (step - CARRY + 1) / (TOSS - CARRY)
        return WALK[step // 2 % 4], x, 0, False, (round(x) + 1, GROUND - 33)
    jump = (step - TOSS + 1) / (SCENE_FRAMES - TOSS)
    height = 10 * math.sin(math.pi * jump)
    if jump < 0.3:
        return JUMP, HERO_HOME, height, False, (HERO_HOME + 1, GROUND - 33 - height)
    flight = (jump - 0.3) / 0.7
    x = HERO_HOME + 1 + (175 - HERO_HOME) * flight
    y = GROUND - 46 + 22 * flight - 26 * math.sin(math.pi * flight)
    return JUMP, HERO_HOME, height, False, (x, y)


def compose(name, background, footage, time, selected, taken, burst=0):
    image = background.copy()
    image.paste(footage, (WINDOW_X, WINDOW_Y))
    ImageDraw.Draw(image).rectangle(
        [WINDOW_X - 1, WINDOW_Y - 1, WINDOW_X + WINDOW_WIDTH, WINDOW_Y + WINDOW_HEIGHT],
        outline=BIOMES[name].glow[1],
    )
    draw_name(image, 14, 14, "TRANSMUTE")
    draw_name(image, 14, 38, "GAMES")
    draw_menu(image, name, selected, taken)
    draw_caption(image, name)
    draw_cauldron(image, BIOMES[name].glow, time, burst)
    return image


def place_hero(image, pose, x, height, facing_left):
    sprite = hero_sprite(pose, facing_left)
    image.paste(sprite, (round(x), round(GROUND - sprite.height + 1 - height)), sprite)


def banner_frames(core_banner, minicraft_banner):
    worlds = {name: world(name) for name in BIOMES}
    clips = game_clips(core_banner, minicraft_banner)
    jitter = random.Random(21)
    world_order = block_order(WIDTH, HEIGHT, 0, 0, jitter)
    window_order = block_order(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_X, WINDOW_Y, jitter)
    finish = max(world_order.values()) + 0.12

    frames = []
    for index, name in enumerate(ORDER):
        next_row = (index + 1) % len(ORDER)
        upcoming = ORDER[next_row]
        for step in range(SCENE_FRAMES):
            pose, x, height, facing_left, held = hero_action(step, next_row)
            chosen = step >= CATCH
            image = compose(
                name, worlds[name], clips[name][step], len(frames),
                selected=upcoming if chosen else name,
                taken=(name, upcoming) if chosen else (name,),
            )
            place_hero(image, pose, x, height, facing_left)
            if held:
                block = BLOCKS[upcoming]
                image.paste(block, (round(held[0]), round(held[1])), block)
            frames.append(image)

        glow = BIOMES[upcoming].glow
        for step in range(CHANGE_FRAMES):
            progress = (step + 1) / CHANGE_FRAMES * finish
            image = compose(
                upcoming,
                change_blocks(worlds[name], worlds[upcoming], progress, glow, world_order),
                change_blocks(clips[name][-1], clips[upcoming][0], progress, glow, window_order),
                len(frames), selected=upcoming, taken=(upcoming,), burst=1 - step / 6,
            )
            place_hero(image, STAND, HERO_HOME, 0, False)
            frames.append(image)
    return frames
