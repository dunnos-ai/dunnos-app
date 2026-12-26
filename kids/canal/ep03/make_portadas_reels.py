"""Portadas 1080×1920 de los reels del EP03 desde cuadros limpios de las tomas.

Uso: python3 make_portadas_reels.py <dir_cuadros f1..f6.png> <fuente.ttf>
Logos desde kids/canal/marcas/ (nunca IA).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import endcard  # noqa: E402

SRC, FONT = sys.argv[1:3]
EM = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
W, H = 1080, 1920
NAVY, YELLOW, WHITE, PINK, LIME, RED = endcard.NAVY, endcard.YELLOW, endcard.WHITE, endcard.PINK, endcard.LIME, endcard.RED
# (archivo, cuadro, centro x en la toma 1920, título ES (2 líneas), frase EN, letra grande, emoji)
P = [('reel01_all_aboard', 1, 620, ('¡TODOS', 'A BORDO!'), "All aboard!", 'ABC', '🚂'),
     ('reel02_can_you_find_b', 2, 760, ('¿ENCUENTRAS', 'LA B?'), 'Can you find B?', 'B', '⚽'),
     ('reel03_what_comes_after_c', 3, 700, ('¿QUÉ LETRA', 'SIGUE?'), 'What comes after C?', 'C?', '🤔'),
     ('reel04_x_is_for_fox', 4, 700, ('¿X DE', 'QUÉ?'), 'X is for… fox!', 'X', '🦊'),
     ('reel05_z_is_for_zebra', 5, 1000, ('¡LAS 26', 'LETRAS!'), 'Z is for zebra!', 'Z', '🦓'),
     ('reel06_sing_the_abc', 6, 1250, ('CANTA EL', 'ABECEDARIO'), 'Sing the ABC!', 'A–Z', '🎵')]


def F(s):
    return ImageFont.truetype(FONT, int(s))


def emoji(ch, size):
    e = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(e).text((80, 80), ch, font=ImageFont.truetype(EM, 109), embedded_color=True, anchor='mm')
    e = e.crop(e.getbbox())
    return e.resize((size, int(e.height * size / e.width)), Image.LANCZOS)


def fit(d, text, size, maxw):
    f = F(size)
    while d.textlength(text, font=f) > maxw:
        size -= 4
        f = F(size)
    return f


for name, n, cx, (l1, l2), en, big, em in P:
    fr = Image.open(f'{SRC}/f{n}.png').convert('RGB')
    fr = ImageEnhance.Contrast(ImageEnhance.Color(fr).enhance(1.15)).enhance(1.05)
    FH = 1340
    s = FH / fr.height
    fr = fr.resize((round(fr.width * s), FH), Image.LANCZOS)
    x0 = int(min(max(cx * s - W / 2, 0), fr.width - W))
    im = Image.new('RGBA', (W, H), NAVY + (255,))
    im.paste(fr.crop((x0, 0, x0 + W, FH)), (0, 470))
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for y in range(470, 760):
        gd.line((0, y, W, y), fill=NAVY + (int(255 * (1 - (y - 470) / 290) ** 1.4),))
    for y in range(1450, 1810):
        gd.line((0, y, W, y), fill=NAVY + (int(255 * ((y - 1450) / 360) ** 1.2),))
    im.alpha_composite(g)
    d = ImageDraw.Draw(im)
    lg = endcard._logo('logo_dunnos_kids', 380)
    im.alpha_composite(lg, (W // 2 - lg.width // 2, 50))
    d.text((W / 2, 290), l1, font=fit(d, l1, 150, W - 80), fill=YELLOW, anchor='mm', stroke_width=12, stroke_fill=NAVY)
    d.text((W / 2, 430), l2, font=fit(d, l2, 150, W - 80), fill=WHITE, anchor='mm', stroke_width=12, stroke_fill=NAVY)
    # letra grande en burbuja
    bx, by, br = 870, 640, 150
    d.ellipse((bx - br, by - br, bx + br, by + br), fill=WHITE, outline=PINK, width=12)
    d.text((bx, by + 6), big, font=fit(d, big, 170, 2 * br - 50), fill=RED if big in ('X', 'Z') else NAVY, anchor='mm')
    e = emoji(em, 150)
    im.alpha_composite(e, (bx - br - 40, by + br - 110))
    # EP.3
    d.rounded_rectangle((50, 560, 230, 640), radius=40, fill=PINK, outline=WHITE, width=6)
    d.text((140, 602), 'EP.3', font=F(54), fill=WHITE, anchor='mm')
    # frase en inglés
    f = fit(d, en, 92, W - 160)
    tw = d.textlength(en, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 1560, W / 2 + tw / 2 + 50, 1690), radius=65, fill=LIME, outline=NAVY, width=8)
    d.text((W / 2, 1628), en, font=f, fill=NAVY, anchor='mm')
    d.text((W / 2, 1760), 'El tren del ABC · Dunnos Kids', font=F(48), fill=WHITE, anchor='mm')
    ii = endcard._logo('logo_ingles_individual', 260)
    d.rounded_rectangle((W - ii.width - 60, H - ii.height - 56, W - 16, H - 14), radius=24, fill=NAVY)
    im.alpha_composite(ii, (W - ii.width - 38, H - ii.height - 35))
    im.convert('RGB').save(f'{HERE}/reels/portadas/portada_{name}.jpg', quality=92)
    print(name)
