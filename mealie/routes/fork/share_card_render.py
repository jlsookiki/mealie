"""
Draw the link-preview card for a shared recipe: the cover photo with the
recipe's name, its categories and tags, and a short details line over it.

Kept free of Mealie imports so it can be rendered and tested on its own.
"""

import io
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

WIDTH, HEIGHT = 1200, 630  # the size Messages, WhatsApp, Slack and X all show large
MARGIN = 52

ASSETS = Path(__file__).resolve().parents[2] / "assets" / "share_card"
CREAM = (255, 248, 239)
INK = (16, 12, 10)


@dataclass
class ShareCard:
    title: str
    labels: list[str] = field(default_factory=list)
    details: str = ""
    photo: Path | None = None


@cache
def _font(name: str, size: int, weight: int) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(ASSETS / name), size)
    font.set_variation_by_axes([weight])
    return font


def _title_font(size: int) -> ImageFont.FreeTypeFont:
    return _font("Fraunces-latin.woff2", size, 650)


def _ui_font(size: int, weight: int = 600) -> ImageFont.FreeTypeFont:
    return _font("Inter-latin.woff2", size, weight)


def _text_width(font: ImageFont.FreeTypeFont, text: str) -> float:
    return font.getlength(text)


def _wrap(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and _text_width(font, candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def _ellipsize(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> str:
    if _text_width(font, text) <= max_width:
        return text
    while text and _text_width(font, text + "…") > max_width:
        text = text[:-1].rstrip()
    return text + "…"


def fit_title(title: str, max_width: int, max_lines: int = 2) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    """The largest size at which the title fits in `max_lines`, ellipsized at the smallest size."""
    for size in (78, 70, 62, 56):
        font = _title_font(size)
        lines = _wrap(title, font, max_width)
        if len(lines) <= max_lines:
            return font, lines
    font = _title_font(56)
    lines = _wrap(title, font, max_width)
    kept = lines[:max_lines]
    kept[-1] = _ellipsize(" ".join([kept[-1], *lines[max_lines:]]), font, max_width)
    return font, kept


def _load_photo(photo: Path | None) -> Image.Image | None:
    if not (photo and photo.is_file()):
        return None
    try:
        with Image.open(photo) as img:
            return ImageOps.fit(img.convert("RGB"), (WIDTH, HEIGHT), Image.Resampling.LANCZOS, centering=(0.5, 0.45))
    except OSError:
        return None


def _background(photo: Image.Image | None) -> Image.Image:
    if photo is not None:
        return photo

    # No photo: a warm dark gradient with the logo large on the right
    base = Image.new("RGB", (WIDTH, HEIGHT), (23, 19, 17))
    glow = Image.radial_gradient("L").resize((WIDTH * 2, HEIGHT * 2))
    glow = glow.crop((WIDTH // 2, HEIGHT // 2, WIDTH * 3 // 2, HEIGHT * 3 // 2))
    warm = Image.new("RGB", (WIDTH, HEIGHT), (74, 46, 32))
    base = Image.composite(base, warm, glow)
    mark = Image.open(ASSETS / "mark.png").convert("RGBA").resize((300, 300), Image.Resampling.LANCZOS)
    base.paste(mark, (WIDTH - MARGIN - 300 - 40, (HEIGHT - 300) // 2 - 40), _rounded_mask(300, 66))
    return base


def _vertical_shade(top_alpha: int, bottom_alpha: int, start: int, end: int) -> Image.Image:
    """A black layer whose opacity ramps from top_alpha at `start` to bottom_alpha at `end`."""
    column = Image.new("L", (1, HEIGHT), 0)
    for y in range(HEIGHT):
        if y <= start:
            a = top_alpha
        elif y >= end:
            a = bottom_alpha
        else:
            t = (y - start) / (end - start)
            t = t * t * (3 - 2 * t)  # smoothstep, so the shade has no visible edge
            a = round(top_alpha + (bottom_alpha - top_alpha) * t)
        column.putpixel((0, y), a)
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (*INK, 0))
    layer.putalpha(column.resize((WIDTH, HEIGHT)))
    return layer


def _rounded_mask(size: int, radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def render_share_card(card: ShareCard) -> bytes:
    photo = _load_photo(card.photo)
    image = _background(photo).convert("RGBA")
    image = Image.alpha_composite(image, _vertical_shade(0, 236, 230, HEIGHT))
    image = Image.alpha_composite(image, _vertical_shade(110, 0, 0, 170))

    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Labels: glass pills along the top
    pill_font = _ui_font(25, 600)
    x, y = MARGIN, 44
    for label in card.labels[:3]:
        text = _ellipsize(label, pill_font, 360)
        w = _text_width(pill_font, text)
        box = (x, y, x + w + 40, y + 50)
        if box[2] > WIDTH - MARGIN:
            break
        draw.rounded_rectangle(box, radius=25, fill=(23, 19, 17, 168), outline=(255, 255, 255, 60), width=2)
        draw.text((x + 20, y + 25), text, font=pill_font, fill=(*CREAM, 255), anchor="lm")
        x = box[2] + 12

    # Brand: the Broc Star tile, bottom right (the photo-less card already shows it large)
    mark_size = 64
    mark_x, mark_y = WIDTH - MARGIN - mark_size, HEIGHT - MARGIN - mark_size
    if photo is not None:
        mark = Image.open(ASSETS / "mark.png").convert("RGBA").resize((mark_size, mark_size), Image.Resampling.LANCZOS)
        overlay.paste(mark, (mark_x, mark_y), _rounded_mask(mark_size, 15))

    # Details along the bottom, title above them
    text_right = mark_x - 32
    max_text = text_right - MARGIN
    baseline = HEIGHT - MARGIN - 10
    if card.details:
        details_font = _ui_font(28, 500)
        draw.text(
            (MARGIN, baseline),
            _ellipsize(card.details, details_font, max_text),
            font=details_font,
            fill=(*CREAM, 214),
            anchor="ls",
        )
        baseline -= 52

    title_font, lines = fit_title(card.title or "Recipe", max_text)
    line_height = round(title_font.size * 1.08)
    for line in reversed(lines):
        draw.text((MARGIN, baseline), line, font=title_font, fill=(*CREAM, 255), anchor="ls")
        baseline -= line_height

    image = Image.alpha_composite(image, overlay).convert("RGB")
    out = io.BytesIO()
    image.save(out, "JPEG", quality=86, optimize=True, progressive=True)
    return out.getvalue()
