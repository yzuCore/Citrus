"""Draw Citrus's logo, banner, social preview and terminal picture into media/.

    python tools/draw_art.py

Needs Pillow. The text uses Cascadia Mono (SIL Open Font Licence); pass --font to use another file.
"""
import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

MEDIA = Path(__file__).resolve().parents[1] / "media"
BG = (13, 11, 20)
ORANGE = (255, 140, 26)
PEEL_LIGHT, PEEL, PEEL_DARK = (255, 196, 92), (255, 136, 20), (196, 74, 0)
LEAF_LIGHT, LEAF_DARK = (126, 201, 84), (38, 112, 52)
TEXT, DIM = (244, 240, 250), (150, 140, 170)


def orange(size):
    """An orange with a leaf, drawn large and scaled down for smooth edges. RGBA, transparent around it."""
    big = size * 4
    canvas = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    radius = int(big * 0.36)
    cx, cy = big // 2, int(big * 0.56)
    box = (cx - radius, cy - radius, cx + radius, cy + radius)

    shadow = Image.new("L", (big, big), 0)
    ImageDraw.Draw(shadow).ellipse((cx - radius * 0.8, cy + radius * 0.86, cx + radius * 0.8, cy + radius * 1.04), fill=110)
    canvas.putalpha(0)
    canvas = Image.composite(Image.new("RGBA", (big, big), (0, 0, 0, 255)), canvas,
                             shadow.filter(ImageFilter.GaussianBlur(big * 0.02)))

    # Light from the top left: a radial gradient centred off the middle, coloured light to dark.
    gradient = Image.radial_gradient("L").resize((radius * 3, radius * 3), Image.Resampling.BICUBIC)
    shade = Image.new("L", (big, big), 255)
    shade.paste(gradient, (cx - int(radius * 1.85), cy - int(radius * 1.85)))
    peel = ImageOps.colorize(shade, black=PEEL_LIGHT, mid=PEEL, white=PEEL_DARK, midpoint=110).convert("RGBA")
    # Pores in the peel: tiny soft spots blended in faintly, never cut through.
    pores = Image.new("L", (big, big), 0)
    dots, rng = ImageDraw.Draw(pores), random.Random(4)
    for _ in range(1400):
        angle, distance = rng.uniform(0, math.tau), radius * math.sqrt(rng.random())
        x, y = cx + math.cos(angle) * distance, cy + math.sin(angle) * distance
        r = big * rng.uniform(0.002, 0.0038)
        dots.ellipse((x - r, y - r, x + r, y + r), fill=rng.randint(30, 55))
    pores = pores.filter(ImageFilter.GaussianBlur(big * 0.0015))
    peel = Image.composite(Image.new("RGBA", (big, big), (170, 70, 0, 255)), peel, pores)
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).ellipse(box, fill=255)
    canvas.paste(peel, (0, 0), mask)

    shine = Image.new("L", (big, big), 0)
    ImageDraw.Draw(shine).ellipse((cx - radius * 0.62, cy - radius * 0.74, cx - radius * 0.08, cy - radius * 0.32), fill=120)
    shine = ImageChops.multiply(shine.filter(ImageFilter.GaussianBlur(big * 0.03)), mask)
    canvas = Image.composite(Image.new("RGBA", (big, big), (255, 250, 235, 255)), canvas, shine)

    # The stem's dimple, then a leaf leaning to the right.
    draw = ImageDraw.Draw(canvas)
    top = cy - radius
    draw.ellipse((cx - big * 0.025, top + big * 0.012, cx + big * 0.025, top + big * 0.04), fill=(150, 70, 10, 255))
    draw.line((cx, top + big * 0.025, cx + big * 0.01, top - big * 0.05), fill=(84, 62, 30, 255), width=int(big * 0.016))
    leaf = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    lw, lh = big * 0.34, big * 0.13
    leaf_mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(leaf_mask).ellipse((cx, top - lh * 1.1, cx + lw, top - lh * 0.1 + lh * 0.2), fill=255)
    tint = ImageOps.colorize(Image.linear_gradient("L").rotate(90).resize((big, big)), black=LEAF_DARK, white=LEAF_LIGHT)
    leaf.paste(tint.convert("RGBA"), (0, 0), leaf_mask)
    ImageDraw.Draw(leaf).line((cx + lw * 0.04, top - lh * 0.45, cx + lw * 0.92, top - lh * 0.5),
                              fill=(30, 90, 40, 255), width=int(big * 0.006))
    leaf = leaf.rotate(-22, center=(cx, top), resample=Image.Resampling.BICUBIC)
    canvas.alpha_composite(leaf)
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def font(path, size, bold=False):
    face = ImageFont.truetype(str(path), size)
    if bold:
        try:
            face.set_variation_by_axes([700])
        except (OSError, ValueError):
            pass
    return face


def background(width, height, glow_x):
    """Near-black with an orange glow and a scatter of faint characters, like Actualic's ASCII art."""
    image = Image.new("RGB", (width, height), BG)
    reach = int(width * 0.9)
    fade = ImageOps.invert(Image.radial_gradient("L").resize((reach * 2, reach * 2), Image.Resampling.BICUBIC))
    glow = Image.new("L", (width, height), 0)
    glow.paste(fade.point(lambda v: v * v // 255 // 3), (glow_x - reach, height // 2 - reach))
    return Image.composite(Image.new("RGB", (width, height), (120, 52, 10)), image, glow)


def scatter(image, face, seed=7):
    draw, rng = ImageDraw.Draw(image), random.Random(seed)
    step = face.size
    for y in range(0, image.height, int(step * 1.5)):
        for x in range(0, image.width, step):
            if rng.random() < 0.16:
                fade = rng.randint(28, 62)
                draw.text((x, y), rng.choice(".:·*~^'"), font=face, fill=(BG[0] + fade, BG[1] + fade // 2, BG[2] + fade // 4))


def banner(path, width, height, mono):
    image = background(width, height, int(width * 0.2))
    scatter(image, font(mono, max(12, height // 26)))
    fruit = orange(int(height * 0.78))
    image.paste(fruit, (int(width * 0.06), (height - fruit.height) // 2), fruit)
    left = int(width * 0.06 + fruit.width * 1.05)
    title, line, small = font(mono, int(height * 0.24), bold=True), font(mono, int(height * 0.065)), font(mono, int(height * 0.045))
    draw = ImageDraw.Draw(image)
    top = height * 0.24
    draw.text((left, top), "Citrus", font=title, fill=TEXT)
    draw.text((left + height * 0.012, top + height * 0.31), "Tiny Lua scripts for your own Actualic.", font=line, fill=ORANGE)
    draw.text((left + height * 0.012, top + height * 0.42), "sandboxed  ·  free  ·  drop a file in a folder", font=small, fill=DIM)
    image.save(path, optimize=True)


def terminal(path, mono):
    rows = [
        [("$ ", DIM), ("python -m citrus check citrus/examples/tally.lua", TEXT)],
        [("tally", ORANGE), ("       Add to the server's tally", TEXT)],
        [("tallyreset", ORANGE), ("  Set the server's tally back to zero  ", TEXT), ("needs manage_guild", DIM)],
        [],
        [("$ ", DIM), ("python -m citrus run citrus/examples/tally.lua tally 5 --store store.json", TEXT)],
        [("▌ ", ORANGE), (None, None), ("Tally: 15", TEXT)],
        [("▌ ", ORANGE), ("You added 5.", TEXT)],
        [],
        [("$ ", DIM), ("python -m citrus run broken.lua greet", TEXT)],
        [("× broken.lua:4: attempt to concatenate a nil value (field 'nickname')", (237, 66, 69))],
    ]
    face = font(mono, 30)
    line_height, pad = 44, 40
    width, height = 1480, pad * 2 + 56 + line_height * len(rows)
    icon = orange(40)
    image = Image.new("RGB", (width, height), (8, 7, 12))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, width - 1, height - 1), radius=18, fill=(20, 17, 28), outline=(52, 44, 70), width=2)
    draw.rectangle((2, 50, width - 3, 51), fill=(40, 34, 56))
    for index, colour in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        draw.ellipse((24 + index * 30, 17, 40 + index * 30, 33), fill=colour)
    draw.text((width // 2, 25), "citrus", font=font(mono, 22), fill=DIM, anchor="mm")
    y = 56 + pad // 2
    for row in rows:
        x = pad
        for text, colour in row:
            if text is None:  # the 🍊 the runner prints, which the font can't draw
                image.paste(icon, (int(x), y - 4), icon)
                x += draw.textlength("  ", font=face) + 6
                continue
            draw.text((x, y), text, font=face, fill=colour)
            x += draw.textlength(text, font=face)
        y += line_height
    image.save(path, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--font", type=Path, default=Path("C:/Windows/Fonts/CascadiaMono.ttf"))
    mono = parser.parse_args().font
    MEDIA.mkdir(exist_ok=True)
    orange(512).save(MEDIA / "citrus-logo.png", optimize=True)
    banner(MEDIA / "citrus-banner.png", 1600, 500, mono)
    banner(MEDIA / "citrus-social.png", 1280, 640, mono)
    terminal(MEDIA / "citrus-terminal.png", mono)
    print("Drew", ", ".join(path.name for path in sorted(MEDIA.glob("*.png"))))


if __name__ == "__main__":
    main()
