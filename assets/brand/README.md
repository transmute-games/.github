# Transmute Games brand

The logo is a potion flask with a whole moonlit world inside: something small
that turns into a place you can play. The banner tells the same story. A hero in
a wizard hat drops a block into a cauldron, and the land becomes another game's.

- [Avatar](avatar.png): the flask on a night sky, 960 × 960, for the GitHub
  organization avatar.
- [Logo with name](logo.png): the flask beside the name, on a clear background.
- [Banner](banner.gif): the animated profile header, 1600 × 888.
- [Still banner](banner.png): one frame, shown to people who ask for reduced motion.
- [Social preview](social-preview.png): the 1280 × 640 sharing card.

## Style

Everything follows Transmute Core's own banner: a dithered night sky, soft hills,
grass-topped ledges and dark outlines. Draw on a small pixel grid and enlarge by
whole numbers, so that every pixel stays square.

| Color | Hex | Use |
| :--- | :--- | :--- |
| Ink | `#141D18` | Outlines |
| Night | `#16251C` | Top of the sky |
| Moss | `#647554` | Ledges |
| Leaf | `#8FBF6A` | The hero's coat and the foot of the name |
| Sage | `#C6D1AF` | The hero's face and the middle of the name |
| Cream | `#F3EFD0` | The moon and the top of the name |

Snow and desert are the same scene in blue and amber. Keep the logo's proportions
and leave clear space around it.

## Redraw the images

Python draws every image from [`source/`](source/build.py). It needs
[uv](https://docs.astral.sh/uv/) and ffmpeg, plus checkouts of Transmute Core and
Minicraft for the footage in the window:

```bash
uv run --with pillow==12.0.0 python assets/brand/source/build.py \
  --core-banner ../transmute-core/assets/banner.gif \
  --minicraft-banner ../minicraft/brand/banner.gif
```

## Sources

The hero, trees, ground tiles, sky and small lettering are adapted from Transmute
Core's [`assets/banner/`](https://github.com/transmute-games/transmute-core/tree/49500b48effa32c4af0e5cbdbbefec399fdc934d/assets/banner)
at revision `49500b48effa32c4af0e5cbdbbefec399fdc934d`.
The wizard hat, flask, cauldron, large lettering and scenes were drawn for this
repository in code.

The window shows real footage, cropped from
[Transmute Core's banner](https://github.com/transmute-games/transmute-core/blob/49500b48effa32c4af0e5cbdbbefec399fdc934d/assets/banner.gif)
at the same revision and [Minicraft's banner](https://github.com/transmute-games/minicraft/blob/913163fb2509989f7728f6fa2b13e617fef6f14b/brand/banner.gif)
at revision `913163fb2509989f7728f6fa2b13e617fef6f14b`.
The new-game clip is Core's platformer template at half speed.

## Upload to GitHub

Updating the organization avatar requires uploading `avatar.png` in the
organization's profile settings. Committing these files does not change it.
Upload `social-preview.png` to the social preview setting of each selected
repository; adding it here does not configure sharing previews automatically.

## Earlier artwork

These files belong to the previous identity. The profile no longer uses them.

- [Earlier social card](social-preview.svg) and its [background](social-background.png).
  OpenAI image generation reworked the background on 2026-11-27. The outlined
  lettering uses DM Sans under its [SIL Open Font License](DM-Sans-LICENSE.txt).
- [Core mark](core-mark.svg), from [Transmute Core's logo](https://github.com/transmute-games/transmute-core/blob/62b336ba539ae263652dfea0744d26dbe55dfa96/assets/logo.svg).
- [Minicraft logo](minicraft.webp), copied from Core's
  [`website/public/minicraft-logo.webp`](https://github.com/transmute-games/transmute-core/blob/62b336ba539ae263652dfea0744d26dbe55dfa96/website/public/minicraft-logo.webp).
- Technology icons in `technology/`, unchanged from [Devicon](https://github.com/devicons/devicon/tree/32fe1d3b3f36ad11f90ab94f7db59738139c2bf6/icons)
  under its retained [license](technology/LICENSE). Technology names and logos
  belong to their respective owners.
