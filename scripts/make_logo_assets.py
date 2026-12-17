"""Din assets/logo-source.jpeg face simbolul transparent (variante pentru tema luminoasă/întunecată),
favicon-ul și imaginea pentru rețele sociale. Necesită Pillow (nu e în requirements.txt: rulează rar)."""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
source = Image.open(ROOT / "assets" / "logo-source.jpeg").convert("RGB")

BACKGROUND = (247, 244, 236)   # fundalul crem din imagine
INK = (22, 22, 26)
RED = (232, 66, 38)
INK_ON_DARK = (241, 240, 236)


def distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def mark(ink) -> Image.Image:
    """Simbolul (fără textul „pe bune”), cu fundal transparent."""
    crop = source.crop((330, 230, 700, 630))
    out = Image.new("RGBA", crop.size)
    full = {"ink": distance(INK, BACKGROUND), "red": distance(RED, BACKGROUND)}
    for x in range(crop.width):
        for y in range(crop.height):
            r, g, b = crop.getpixel((x, y))
            d = distance((r, g, b), BACKGROUND)
            if d < 14:
                continue
            is_red = r - (g + b) / 2 > 60
            alpha = min(1.0, d / (full["red"] if is_red else full["ink"]))
            out.putpixel((x, y), (*(RED if is_red else ink), int(alpha * 255)))
    box = out.getbbox()
    return out.crop(box)


def square(img: Image.Image, size: int, pad: float, background=None) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), background or (0, 0, 0, 0))
    inner = int(size * (1 - 2 * pad))
    scale = min(inner / img.width, inner / img.height)
    resized = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    canvas.alpha_composite(resized, ((size - resized.width) // 2, (size - resized.height) // 2))
    return canvas


light, dark = mark(INK), mark(INK_ON_DARK)
(WEB / "public").mkdir(exist_ok=True)
light.save(WEB / "public" / "logo-mark-light.png")
dark.save(WEB / "public" / "logo-mark-dark.png")
square(light, 512, 0.14, BACKGROUND + (255,)).save(WEB / "app" / "icon.png")
square(light, 180, 0.14, BACKGROUND + (255,)).save(WEB / "app" / "apple-icon.png")
source.resize((1200, 1200), Image.LANCZOS).save(WEB / "public" / "og.png")
print("simbol:", light.size)
