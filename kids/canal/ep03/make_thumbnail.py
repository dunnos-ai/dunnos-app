"""Miniatura 1280×720 del EP03: el arco de letras y los Dunnos celebrando, título en español a la izquierda.

Uso: python3 make_thumbnail.py <cuadro.png> <fuente.ttf> <salida.jpg>
Logos desde kids/canal/marcas/ (nunca IA).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import endcard  # noqa: E402

SRC, F, OUT = sys.argv[1:4]
EM = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
W, H = 1280, 720
NAVY, YELLOW, WHITE, PINK, LIME, RED = endcard.NAVY, endcard.YELLOW, endcard.WHITE, endcard.PINK, endcard.LIME, endcard.RED
src = Image.open(SRC).convert('RGB').resize((W, H), Image.LANCZOS)
src = ImageEnhance.Contrast(ImageEnhance.Color(src).enhance(1.2)).enhance(1.06)
im = Image.new('RGBA', (W, H))
im.paste(src.filter(ImageFilter.GaussianBlur(30)))
im.paste(src.crop((300, 0, W, H)), (300, 0))
g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(g)
for x in range(0, 720):
    gd.line((x, 0, x, H), fill=NAVY + (int(235 * (1 - x / 720) ** 0.9),))
im.alpha_composite(g)


def emoji(ch, size):
    e = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(e).text((80, 80), ch, font=ImageFont.truetype(EM, 109), embedded_color=True, anchor='mm')
    e = e.crop(e.getbbox())
    return e.resize((size, int(e.height * size / e.width)), Image.LANCZOS)


def fnt(s):
    return ImageFont.truetype(F, s)


d = ImageDraw.Draw(im)
im.alpha_composite(endcard._logo('logo_dunnos_kids', 300), (38, 34))
d.rounded_rectangle((44, 128, 190, 188), radius=30, fill=PINK, outline=WHITE, width=5)
d.text((117, 160), 'EP.3', font=fnt(44), fill=WHITE, anchor='mm')
d.text((40, 300), 'EL TREN', font=fnt(128), fill=WHITE, anchor='lm', stroke_width=12, stroke_fill=NAVY)
d.text((40, 440), 'DEL', font=fnt(104), fill=WHITE, anchor='lm', stroke_width=11, stroke_fill=NAVY)
# ABC en bloques de color
x = 250
for ch, col in zip('ABC', (RED, YELLOW, LIME)):
    d.rounded_rectangle((x, 380, x + 120, 500), radius=20, fill=col, outline=NAVY, width=7)
    d.text((x + 60, 444), ch, font=fnt(100), fill=NAVY, anchor='mm')
    x += 132
tr = emoji('🚂', 120)
im.alpha_composite(tr, (x + 6, 380))
fp = fnt(40)
tw = int(d.textlength('The ABC Train', font=fp))
d.rounded_rectangle((40, 560, 40 + tw + 56, 630), radius=35, fill=LIME, outline=NAVY, width=6)
d.text((40 + (tw + 56) // 2, 596), 'The ABC Train', font=fp, fill=NAVY, anchor='mm')
d.text((40, 672), 'A–Z en inglés', font=fnt(40), fill=YELLOW, anchor='lm', stroke_width=5, stroke_fill=NAVY)
ii = endcard._logo('logo_ingles_individual', 230)
d.rounded_rectangle((W - ii.width - 48, H - ii.height - 44, W - 12, H - 10), radius=24, fill=NAVY)
im.alpha_composite(ii, (W - ii.width - 30, H - ii.height - 26))
im.convert('RGB').save(OUT, quality=92)
