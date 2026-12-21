"""Banner del canal de YouTube (2560x1440; área segura central 1546x423). Uso: python3 make_banner.py <fuente.ttf> <salida.jpg>"""
import os, sys, subprocess, tempfile, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import endcard
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
F, OUT = sys.argv[1], sys.argv[2]
W, H = 2560, 1440
SX0, SY0, SX1, SY1 = 507, 508, 2053, 931
NAVY, YELLOW, WHITE, LIME, PINK, RED, GREEN = (endcard.NAVY, endcard.YELLOW, endcard.WHITE, endcard.LIME,
                                              endcard.PINK, endcard.RED, endcard.GREEN)
fr = os.path.join(tempfile.mkdtemp(), 'f.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '3', '-i', os.path.join(HERE, '..', 'teaser', 'clip_coro.mp4'),
                '-frames:v', '1', fr], check=True)
src = ImageEnhance.Color(Image.open(fr).convert('RGB').resize((1080, 1920), Image.LANCZOS)).enhance(1.2)
# fondo: pueblo desenfocado con velo marino
bg = src.crop((0, 200, 1080, 808)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(22))
im = Image.blend(bg, Image.new('RGB', (W, H), NAVY), 0.55).convert('RGBA')
d = ImageDraw.Draw(im)
for i in range(70):
    x = (i * 397) % W; y = (i * 241) % H
    if SX0 - 40 < x < SX1 + 40 and SY0 - 40 < y < SY1 + 40:
        continue
    r = 8 + (i * 7) % 16
    d.ellipse((x - r, y - r, x + r, y + r), fill=[YELLOW, PINK, LIME, RED, GREEN][i % 5])
# personajes en la derecha del área segura
fg = src.crop((0, 560, 1080, 1580))
fh = SY1 - SY0 - 24
fg = fg.resize((round(fg.width * fh / fg.height), fh), Image.LANCZOS).convert('RGBA')
mask = Image.new('L', fg.size, 0)
md = ImageDraw.Draw(mask)
md.rounded_rectangle((0, 0, fg.width - 1, fg.height - 1), radius=60, fill=255)
fx, fy = SX1 - fg.width - 14, SY0 + 12
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((fx - 14, fy - 14, fx + fg.width + 14, fy + fg.height + 14), radius=70, fill=LIME + (255,))
im.alpha_composite(sh)
im.paste(fg, (fx, fy), mask)
# textos a la izquierda
logo = endcard._logo('logo_dunnos_kids', 540)
im.alpha_composite(logo, (SX0 + 10, SY0 + 20))
d = ImageDraw.Draw(im)
d.text((SX0 + 14, SY0 + 270), 'Canciones en inglés para niños', font=ImageFont.truetype(F, 62), fill=WHITE, anchor='lm',
       stroke_width=6, stroke_fill=NAVY)
fp = ImageFont.truetype(F, 44)
t = '¡Canción nueva cada semana!'
tw = d.textlength(t, font=fp)
d.rounded_rectangle((SX0 + 14, SY0 + 320, SX0 + 74 + tw, SY0 + 395), radius=38, fill=YELLOW, outline=NAVY, width=5)
d.text((SX0 + 44 + tw / 2, SY0 + 358), t, font=fp, fill=NAVY, anchor='mm')
ii = endcard._logo('logo_ingles_individual', 280)
im.alpha_composite(ii, (SX0 + 110 + int(tw), SY0 + 358 - ii.height // 2))
im.convert('RGB').save(OUT, quality=92)
