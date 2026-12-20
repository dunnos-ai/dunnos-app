"""Tarjeta final compartida de los Shorts de Dunnos Kids.

Placa azul marino con el logo "dunnos KIDS", el wordmark de Inglés Individual
y un llamado a suscribirse. Los logos salen del PDF del Kids Club
(kids/canal/marcas/), nunca se generan con IA.
"""
import math, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
NAVY, LIME, PINK, YELLOW, GREEN, WHITE, RED = (7, 42, 119), (187, 240, 0), (255, 95, 148), (255, 238, 21), (100, 215, 34), (255, 255, 255), (255, 29, 29)
CARD = 3.0          # segundos que dura la tarjeta
IRIS = 0.45         # transición de entrada

_cache = {}


def _logo(name, width):
    key = (name, width)
    if key not in _cache:
        im = Image.open(f'{HERE}/marcas/{name}.png').convert('RGBA')
        _cache[key] = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return _cache[key]


def _back_out(x):
    x = max(0.0, min(1.0, x))
    return 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _paste_scaled(canvas, im, cx, cy, s):
    if s <= 0.01:
        return
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# Confeti fijo como en la portada del Kids Club
DOTS = [(120, 210, 22, YELLOW), (930, 160, 26, YELLOW), (760, 300, 18, RED), (210, 420, 14, GREEN),
        (980, 520, 16, GREEN), (70, 560, 20, RED), (1000, 980, 14, PINK), (150, 1320, 18, YELLOW),
        (900, 1420, 24, LIME), (300, 1640, 16, PINK), (820, 1700, 20, YELLOW), (560, 250, 12, PINK),
        (60, 1050, 12, LIME), (1020, 1250, 12, RED)]


def render(lt, font_path):
    """Tarjeta en el instante lt (0..CARD) desde que empieza."""
    c = Image.new('RGBA', (W, H), NAVY + (255,))
    d = ImageDraw.Draw(c)
    for i, (x, y, r, col) in enumerate(DOTS):
        k = _back_out((lt - 0.05 * i) / 0.4)
        y += 10 * math.sin(lt * 3 + i)
        rr = r * k
        if rr > 0.5:
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
    _paste_scaled(c, _logo('logo_dunnos_kids', 940), W / 2, 800, _back_out((lt - 0.15) / 0.45))
    _paste_scaled(c, _logo('logo_ingles_individual', 560), W / 2, 1130, _back_out((lt - 0.55) / 0.4))
    k = _back_out((lt - 0.95) / 0.4)
    if k > 0.01:
        f = ImageFont.truetype(font_path, 78)
        text = '¡Suscríbete!'
        l, t, r, b = f.getbbox(text)
        px, py = 40, 22
        tile = Image.new('RGBA', (r - l + 2 * px, b - t + 2 * py), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.rounded_rectangle((0, 0, tile.width - 1, tile.height - 1), radius=tile.height // 2,
                             fill=PINK + (255,), outline=WHITE + (255,), width=5)
        td.text((px - l, py - t), text, font=f, fill=WHITE)
        pulse = 1 + 0.04 * math.sin(lt * 7)
        _paste_scaled(c, tile, W / 2, 1420, k * pulse)
    return c


def compose(t, t0, last_scene, font_path):
    """Tarjeta final con entrada en círculo sobre la última escena del Short."""
    lt = t - t0
    card = render(lt, font_path)
    if lt >= IRIS:
        return card
    k = _ease(lt / IRIS)
    out = last_scene.copy()
    r = k * 1150
    cx, cy = W / 2, H * 0.52
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    out.paste(card, (0, 0), mask)
    rd = ImageDraw.Draw(out)
    w = 34
    rd.ellipse((cx - r - w, cy - r - w, cx + r + w, cy + r + w), outline=LIME + (255,), width=w)
    rd.ellipse((cx - r - 2 * w, cy - r - 2 * w, cx + r + 2 * w, cy + r + 2 * w), outline=WHITE + (255,), width=12)
    return out
