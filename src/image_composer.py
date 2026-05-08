from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT_SIZE = (1350, 1080)
FONT_PATH = Path("assets/fonts/Sniglet-Regular.ttf")
FONT_SIZE = 164
LOGO_MAX_WIDTH = 700
LOGO_TOP_PADDING = 40
TEXT_BOTTOM_PADDING = 155
SHADOW_OFFSET = (6, 6)
SHADOW_COLOR = (0, 0, 0, 242)


def _scale_to_fill_centre(img: Image.Image, target: tuple[int, int]) -> Image.Image:
    tw, th = target
    iw, ih = img.size
    scale = max(tw / iw, th / ih)
    new_size = (int(iw * scale), int(ih * scale))
    img = img.resize(new_size, Image.LANCZOS)
    left = (img.width - tw) // 2
    top = (img.height - th) // 2
    return img.crop((left, top, left + tw, top + th))


def compose(group_photo: Path, logo: Path, session_n: int, output: Path) -> Path:
    base = Image.open(group_photo).convert("RGB")
    base = _scale_to_fill_centre(base, OUTPUT_SIZE)

    with Image.open(logo).convert("RGBA") as logo_img:
        if logo_img.width > LOGO_MAX_WIDTH:
            ratio = LOGO_MAX_WIDTH / logo_img.width
            logo_img = logo_img.resize(
                (LOGO_MAX_WIDTH, int(logo_img.height * ratio)), Image.LANCZOS
            )
        x = (OUTPUT_SIZE[0] - logo_img.width) // 2
        base.paste(logo_img, (x, LOGO_TOP_PADDING), logo_img)

    font = ImageFont.truetype(str(FONT_PATH), FONT_SIZE)
    text = f"SESSION #{session_n}"

    # Draw shadow on a separate RGBA layer so it blends naturally
    overlay = Image.new("RGBA", OUTPUT_SIZE, (0, 0, 0, 0))
    draw_overlay = ImageDraw.Draw(overlay)
    bbox = draw_overlay.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (OUTPUT_SIZE[0] - text_w) // 2
    y = OUTPUT_SIZE[1] - text_h - TEXT_BOTTOM_PADDING
    draw_overlay.text((x + SHADOW_OFFSET[0], y + SHADOW_OFFSET[1]), text, font=font, fill=SHADOW_COLOR)
    draw_overlay.text((x, y), text, font=font, fill="white")
    base = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")

    base.save(output)
    return output
