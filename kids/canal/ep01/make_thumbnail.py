import sys, math
sys.path.insert(0, '/home/user/dunnos-app/kids/canal')
import endcard
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
F = '/tmp/claude-0/s/679665189250/scratchpad/fonts/baloo800.ttf'
W, H = 1280, 720
NAVY, YELLOW, WHITE, PINK, LIME = endcard.NAVY, endcard.YELLOW, endcard.WHITE, endcard.PINK, endcard.LIME
src = Image.open('/tmp/claude-0/s/679665189250/scratchpad/sb/th_a.png').convert('RGB')
# acercar a las caras: recorte 1600x900 a partir de x=60,y=20
im = src.crop((40, 20, 1640, 920)).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(1.25)
im = ImageEnhance.Contrast(im).enhance(1.08).convert('RGBA')
# degradado marino abajo para el texto
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(400, H):
    gd.line((0, y, W, y), fill=NAVY + (int(215 * ((y - 400) / (H - 400)) ** 1.2),))
im.alpha_composite(g)
d = ImageDraw.Draw(im)
# sol con carita arriba a la derecha
cx, cy, r = 1130, 140, 88
for i in range(12):
    a = i * math.pi / 6
    p = [(cx + (r + 18) * math.cos(a - .16), cy + (r + 18) * math.sin(a - .16)),
         (cx + (r + 62) * math.cos(a), cy + (r + 62) * math.sin(a)),
         (cx + (r + 18) * math.cos(a + .16), cy + (r + 18) * math.sin(a + .16))]
    d.polygon(p, fill=(255, 196, 0), outline=NAVY, width=4)
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW, outline=NAVY, width=7)
d.ellipse((cx - 36, cy - 26, cx - 18, cy - 4), fill=NAVY); d.ellipse((cx + 18, cy - 26, cx + 36, cy - 4), fill=NAVY)
d.arc((cx - 40, cy - 20, cx + 40, cy + 46), 20, 160, fill=NAVY, width=8)
d.ellipse((cx - 64, cy + 6, cx - 42, cy + 24), fill=(255, 140, 170)); d.ellipse((cx + 42, cy + 6, cx + 64, cy + 24), fill=(255, 140, 170))
# logo arriba a la izquierda
logo = endcard._logo('logo_dunnos_kids', 300)
sh = Image.new('RGBA', (logo.width + 40, logo.height + 40), (0, 0, 0, 0))
sh.paste((7, 42, 119, 200), (20, 20), logo.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(8))
im.alpha_composite(sh, (18, 14)); im.alpha_composite(logo, (38, 34))
# título
d = ImageDraw.Draw(im)
f1, f2 = ImageFont.truetype(F, 118), ImageFont.truetype(F, 150)
d.text((W // 2, 520), 'GOOD MORNING,', font=f1, fill=WHITE, anchor='mm', stroke_width=12, stroke_fill=NAVY)
d.text((W // 2 - 40, 640), 'SUN!', font=f2, fill=YELLOW, anchor='mm', stroke_width=14, stroke_fill=NAVY)
# sello EP01 / English
b = (W // 2 + 150, 600, W // 2 + 420, 680)
d.rounded_rectangle(b, radius=40, fill=LIME, outline=NAVY, width=6)
d.text(((b[0] + b[2]) // 2, 642), 'in English!', font=ImageFont.truetype(F, 46), fill=NAVY, anchor='mm')
im.convert('RGB').save(sys.argv[1], quality=92)
