"""Turn media/citrus-logo.png into citrus/logo.py, so the executor can draw it without Pillow.

    python tools/logo_to_text.py [--size 28]

Each pixel becomes six hex digits, or "......" where it's see-through. Two pixel rows make one row of
half-block characters on screen.
"""

import argparse
from pathlib import Path

from PIL import Image

PROJECT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--size", type=int, default=28, help="Width and height in pixels (characters wide).")
    size = parser.parse_args().size
    picture = Image.open(PROJECT / "media" / "citrus-logo.png").convert("RGBA")
    box = picture.getbbox()
    if box:
        left, top, right, bottom = box
        side = max(right - left, bottom - top)
        middle_x, middle_y = (left + right) // 2, (top + bottom) // 2
        picture = picture.crop((middle_x - side // 2, middle_y - side // 2, middle_x + side // 2, middle_y + side // 2))
    picture = picture.resize((size, size), Image.Resampling.LANCZOS)
    rows = []
    for y in range(size):
        row = ""
        for x in range(size):
            red, green, blue, alpha = picture.getpixel((x, y))
            row += "......" if alpha < 110 else f"{red:02x}{green:02x}{blue:02x}"
        rows.append(f'    "{row}",')
    text = '"""The Citrus logo as pixels, made from media/citrus-logo.png by tools/logo_to_text.py."""\n\n'
    text += f"SIZE = {size}\nPIXELS = (\n" + "\n".join(rows) + "\n)\n"
    (PROJECT / "citrus" / "logo.py").write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote citrus/logo.py ({size}x{size}).")


if __name__ == "__main__":
    main()
