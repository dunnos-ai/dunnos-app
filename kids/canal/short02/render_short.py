"""Short 02 · Rescue Friends: "Camilo" — animación local, 1080x1920, 30 fps, MP4.

Historia con final feliz: Camilo está solito en el parque (gris y con lluvia),
sale el sol, Maddy lo encuentra, se van a casa y cierra con "Rescue a friend!".
Reusa los fondos y el recorte de Maddy del Short 01. Sin video de pago.

Termina con la tarjeta de marca (dunnos KIDS + Inglés Individual) de ../endcard.py.

Uso:  python3 render_short.py <fuente.ttf> <salida.mp4>
      FRAMES=0,150,400 python3 render_short.py <fuente.ttf> <prefijo>   (solo PNG de prueba)
"""
import math, os, subprocess, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import endcard  # noqa: E402
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
T_CARD = 29.4                      # entra la tarjeta final con los logos
DUR = T_CARD + endcard.CARD
HERE = os.path.dirname(os.path.abspath(__file__))
S01 = os.path.join(HERE, '..', 'short01')
FONT, OUT = sys.argv[1], sys.argv[2]
NAVY, LIME, PINK, YELLOW, GREEN, WHITE, RED = (7, 42, 119), (187, 240, 0), (255, 95, 148), (255, 238, 21), (100, 215, 34), (255, 255, 255), (255, 29, 29)
BEAT = 60 / 110
FLOOR = 1720

# Tiempos de la canción (transcripción palabra por palabra)
T_SAD, T_SUN, T_HOME, T_END = 4.4, 12.3, 19.6, 26.7


def load_cut(path):
    im = Image.open(path).convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())


CAMILO = load_cut(f'{HERE}/camilo_recorte.png')
MADDY = load_cut(f'{S01}/maddy_recorte.png')
import maddy_rig  # noqa: E402
RIG = maddy_rig.MaddyRig()


def maddy(t, amp):
    """Maddy con el rig: saluda con el brazo (amp 0..1) y parpadea sola."""
    return RIG.sprite(maddy_rig.wave_at(t) * amp if amp else 0.0, maddy_rig.blink_at(t))
PAD = 1.10
BGS = {}
for n in ('parque', 'cuarto', 'ciudad'):
    BGS[n] = Image.open(f'{S01}/fondo_{n}.jpg').convert('RGB').resize((int(W * PAD), int(H * PAD)), Image.LANCZOS)
# parque "nublado": sin color, más oscuro y azulado (nunca de miedo)
_g = ImageEnhance.Brightness(ImageEnhance.Color(BGS['parque']).enhance(0.18)).enhance(0.78)
BGS['parque_gris'] = Image.blend(_g, Image.new('RGB', _g.size, (90, 110, 150)), 0.22)

_sh = Image.new('L', (400, 120), 0)
ImageDraw.Draw(_sh).ellipse((40, 30, 360, 90), fill=255)
SHADOW = _sh.filter(ImageFilter.GaussianBlur(18))
_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def back_out(x):
    x = max(0.0, min(1.0, x))
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def pop(t, t0, d=0.35):
    x = (t - t0) / d
    return 0.0 if x <= 0 else back_out(x)


def hop(t, period, height):
    ph = (t % period) / period
    air = 0.7
    if ph < air:
        return height * math.sin(math.pi * ph / air), 0.0
    return 0.0, math.sin(math.pi * (ph - air) / (1 - air))


def background(name, t):
    img = BGS[name]
    dx = 0.5 * (img.width - W) + 0.45 * (img.width - W) * math.sin(t * 0.35)
    dy = 0.5 * (img.height - H) + 0.25 * (img.height - H) * math.sin(t * 0.22 + 1)
    return img.crop((int(dx), int(dy), int(dx) + W, int(dy) + H))


def place(canvas, sprite, fx, fy, s, sx=1.0, sy=1.0, rot=0.0, lift=0.0, flip=False):
    """Pega el recorte con los pies en (fx, fy); escala y gira alrededor de los pies."""
    if s <= 0.01:
        return
    if flip:
        sprite = sprite.transpose(Image.FLIP_LEFT_RIGHT)
    k = max(0.35, 1 - lift / 260)
    sw = max(8, int(sprite.width * s * sx * 0.9 * k))
    shh = max(8, int(sw * 0.2))
    sm = SHADOW.resize((sw, shh))
    col = Image.new('RGBA', sm.size, (7, 42, 119, 0))
    col.putalpha(sm.point(lambda v: int(v * 0.42 * k)))
    canvas.alpha_composite(col, (int(fx - sw / 2), int(fy - shh / 2 + 4)))
    Sx, Sy = s * sx, s * sy
    th = math.radians(rot)
    c, si = math.cos(th), math.sin(th)
    px, py = sprite.width / 2, sprite.height
    fy -= lift
    a, b, d, e = c / Sx, si / Sx, -si / Sy, c / Sy
    coef = (a, b, px - a * fx - b * fy, d, e, py - d * fx - e * fy)
    canvas.alpha_composite(sprite.transform((W, H), Image.AFFINE, coef, resample=Image.BICUBIC))


def pill(canvas, text, cy, size, fg, bg, scale=1.0, rot=0.0, cx=None):
    if scale <= 0.01:
        return
    f = font(int(size))
    l, t, r, b = f.getbbox(text)
    px, py = int(size * 0.45), int(size * 0.28)
    tile = Image.new('RGBA', (r - l + 2 * px, b - t + 2 * py), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle((0, 0, tile.width - 1, tile.height - 1), radius=tile.height // 2,
                        fill=bg + (255,), outline=WHITE + (255,), width=max(3, int(size * 0.06)))
    d.text((px - l, py - t), text, font=f, fill=fg)
    tile = tile.resize((max(1, int(tile.width * scale)), max(1, int(tile.height * scale))), Image.LANCZOS)
    if rot:
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', tile.size, (0, 0, 0, 0))
    sh.paste((7, 42, 119, 90), mask=tile.getchannel('A'))
    x = (W - tile.width) // 2 if cx is None else int(cx - tile.width / 2)
    y = int(cy - tile.height / 2)
    canvas.alpha_composite(sh, (x + 8, y + 12))
    canvas.alpha_composite(tile, (x, y))


def woof(canvas, t, t0, cx, cy, size=1.0):
    """Globo de ladrido: estrella amarilla con "Woof!"."""
    k = pop(t, t0, 0.3)
    if k <= 0.01 or t > t0 + 1.3:
        return
    r = 150 * size * k
    pts = []
    for i in range(24):
        ang = math.pi / 12 * i + 0.2
        rr = r * (1.0 if i % 2 == 0 else 0.74)
        pts.append((cx + rr * math.cos(ang), cy + rr * 0.78 * math.sin(ang)))
    d = ImageDraw.Draw(canvas)
    d.polygon([(x + 8, y + 10) for x, y in pts], fill=(7, 42, 119, 90))
    d.polygon(pts, fill=YELLOW + (255,), outline=WHITE + (255,))
    f = font(max(10, int(70 * size * k)))
    d.text((cx, cy), 'Woof!', font=f, fill=NAVY, anchor='mm')


def heart(d, x, y, s, col):
    pts = []
    for i in range(40):
        a = 2 * math.pi * i / 40
        hx = 16 * math.sin(a) ** 3
        hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((x + hx * s, y + hy * s))
    d.polygon(pts, fill=col)


def hearts(canvas, t, t0, cx, cy, n=7, seed=3):
    if t < t0:
        return
    d = ImageDraw.Draw(canvas)
    for i in range(n):
        r = ((i + 1) * 7919 + seed * 104729) % 1000 / 1000
        life = (t - t0 - i * 0.35) % 2.4
        if t - t0 < i * 0.35:
            continue
        x = cx + (r - 0.5) * 360 + 25 * math.sin(life * 4 + i)
        y = cy - life * 260
        s = 3.2 + 2.5 * r
        if life < 2.2:
            heart(d, x, y, s * min(1, life * 4), [PINK, RED, PINK][i % 3] + (235,))


def rain(canvas, t, amount):
    if amount <= 0.02:
        return
    d = ImageDraw.Draw(canvas)
    for i in range(int(90 * amount)):
        r = (i * 9301 + 49297) % 233280 / 233280
        r2 = (i * 4723 + 1931) % 1000 / 1000
        x = (r * (W + 200) - 100 + t * 120) % (W + 200) - 100
        y = (r2 * H + t * (1500 + 500 * r)) % (H + 100) - 50
        d.line((x, y, x - 16, y + 52), fill=(225, 235, 255, int(150 * amount)), width=4)


def confetti(canvas, t, t0, n=30, seed=11):
    if t < t0:
        return
    d = ImageDraw.Draw(canvas)
    cols = [LIME, PINK, YELLOW, GREEN, WHITE, NAVY]
    for i in range(n):
        r = (i * 9301 + seed * 49297) % 233280 / 233280
        r2 = (i * 4723 + seed * 1931) % 1000 / 1000
        x = (r * W + 60 * math.sin(t * 2 + i)) % W
        y = -40 + (t - t0) * (260 + 220 * r2) + r2 * 300
        if y > H + 40:
            continue
        sz = 12 + 16 * r2
        d.ellipse((x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2), fill=cols[i % len(cols)])


def scene(t):
    if t < T_SAD:                                   # 0:00 "Hi! I'm Camilo! Woof!"
        c = Image.blend(background('parque', t), background('parque_gris', t), ease((t - 2.6) / 1.6)).convert('RGBA')
        y, sq = hop(t - 0.5, 2 * BEAT, 40) if t > 0.5 else (0.0, 0.0)
        place(c, CAMILO, W / 2, FLOOR, 0.62 * back_out(t / 0.6), 1 + 0.06 * sq, 1 - 0.07 * sq,
              4 * math.sin(2 * math.pi * t / (2 * BEAT)), lift=y)
        pill(c, "Hi! I'm Camilo!", 260, 120, NAVY, LIME, pop(t, 0.5))
        woof(c, t, 2.1, 800, 820)
    elif t < T_SUN:                                 # 0:04 solito en el parque (gris, llueve)
        lt = t - T_SAD
        c = background('parque_gris', t).convert('RGBA')
        x = W / 2 + 150 * math.sin(lt * 0.5)
        place(c, CAMILO, x, FLOOR - 40, 0.52, 1.02, 0.95, -3 + 2 * math.sin(lt * 1.6),
              lift=10 * abs(math.sin(lt * 2.4)), flip=math.cos(lt * 0.5) < 0)
        rain(c, t, ease(lt / 1.0))
        pill(c, 'Little dog, little dog', 230, 92, NAVY, WHITE, pop(t, 4.6))
        if t > 6.9:
            pill(c, 'All alone in the park', 380, 80, WHITE, NAVY, pop(t, 6.9))
        if t > 9.0:
            pill(c, 'Looking for a home...', 1830, 78, NAVY, YELLOW, pop(t, 9.0) if t < 10.1 else 0)
            if t >= 10.1:
                pill(c, '...looking for a friend!', 1830, 78, NAVY, PINK, pop(t, 10.1))
    elif t < T_HOME:                                # 0:12 sale el sol, llega Maddy
        lt = t - T_SUN
        k = ease(lt / 1.2)
        c = Image.blend(background('parque_gris', t), background('parque', t), k).convert('RGBA')
        rain(c, t, 1 - k)
        mx = -300 + (330 + 300) * ease((lt - 0.2) / 1.3)
        ym, sqm = hop(lt, BEAT, 34) if lt < 1.5 else hop(lt, 2 * BEAT, 24)
        place(c, maddy(t, 1.0), mx, FLOOR, 0.72, 1 + 0.05 * sqm, 1 - 0.06 * sqm, 3 * math.sin(2 * math.pi * lt / (2 * BEAT)), lift=ym)
        happy = ease((lt - 1.0) / 0.6)
        yc, sqc = hop(lt, BEAT, 50 * happy)
        place(c, CAMILO, 790, FLOOR, 0.46, 1 + 0.07 * sqc, (0.95 + 0.05 * happy) - 0.07 * sqc,
              5 * happy * math.sin(2 * math.pi * lt / BEAT), lift=yc, flip=True)
        hearts(c, t, 13.6, 560, 900)
        pill(c, 'Hello, Camilo!', 230, 118, NAVY, LIME, pop(t, 12.5))
        if t > 14.4:
            pill(c, 'Come with me!', 390, 90, WHITE, PINK, pop(t, 14.4))
        if t > 15.5:
            pill(c, 'Now we are a family!', 1830, 82, NAVY, YELLOW, pop(t, 15.5))
    elif t < T_END:                                 # 0:19 en casa: "Home, home, I have a home!"
        lt = t - T_HOME
        c = background('cuarto', t).convert('RGBA')
        ym, sqm = hop(lt, 2 * BEAT, 40)
        place(c, maddy(t, 0.6), 330, FLOOR, 0.72, 1 + 0.06 * sqm, 1 - 0.07 * sqm, 4 * math.sin(2 * math.pi * lt / (2 * BEAT)), lift=ym)
        yc, sqc = hop(lt + BEAT / 2, BEAT, 60)
        place(c, CAMILO, 790, FLOOR, 0.48, 1 + 0.08 * sqc, 1 - 0.09 * sqc, 6 * math.sin(2 * math.pi * lt / BEAT), lift=yc, flip=True)
        hearts(c, t, T_HOME + 0.3, 560, 1000, 9, 5)
        beat = abs(math.sin(math.pi * t / BEAT))
        pill(c, 'Home, home,', 220, 120, NAVY, LIME, pop(t, 19.9) * (1 + 0.05 * beat))
        pill(c, 'I have a home!', 380, 100, NAVY, YELLOW, pop(t, 21.4) * (1 + 0.05 * beat))
        if t > 22.4:
            pill(c, "A friend for me, I'm not alone!", 1830, 66, WHITE, PINK, pop(t, 22.4))
    else:                                           # 0:27 "Rescue a friend!"
        lt = t - T_END
        c = background('ciudad', t).convert('RGBA')
        confetti(c, t, T_END + 0.2)
        ym, sqm = hop(lt, 2 * BEAT, 36)
        place(c, maddy(t, 1.0), 300, FLOOR, 0.66, 1 + 0.06 * sqm, 1 - 0.07 * sqm, 4 * math.sin(2 * math.pi * lt / (2 * BEAT)), lift=ym)
        yc, sqc = hop(lt, BEAT, 55)
        place(c, CAMILO, 780, FLOOR, 0.45, 1 + 0.08 * sqc, 1 - 0.09 * sqc, 6 * math.sin(2 * math.pi * lt / BEAT), lift=yc, flip=True)
        woof(c, t, 28.75, 820, 900, 0.85)
        pill(c, 'Rescue a friend!', 260, 124, WHITE, GREEN, pop(t, 27.0))
        pill(c, '¡Adopta, no compres!', 420, 78, NAVY, LIME, pop(t, 27.6))
        pill(c, 'Rescue Friends · Camilo', 1840, 62, NAVY, WHITE, pop(t, 28.2))
    return c


CUTS = [(T_HOME, LIME), (T_END, PINK)]


def frame(i):
    t = i / FPS
    if t >= T_CARD:
        img = endcard.compose(t, T_CARD, scene(T_CARD - 1 / FPS), FONT)
        a = min(1.0, (DUR - t) / 0.35)
        if a < 1:
            img = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), img, max(0.0, a))
        return img.convert('RGB').tobytes()
    img = scene(t)
    for T, ring in CUTS:                            # transición: círculo que se abre con anillo de color
        if T <= t < T + 0.45:
            k = ease((t - T) / 0.45)
            out = scene(T - 1 / FPS)
            r = k * 1150
            cx, cy = W / 2, H * 0.52
            mask = Image.new('L', (W, H), 0)
            ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
            out.paste(img, (0, 0), mask)
            if k < 1:
                rd = ImageDraw.Draw(out)
                w = 34
                rd.ellipse((cx - r - w, cy - r - w, cx + r + w, cy + r + w), outline=ring + (255,), width=w)
                rd.ellipse((cx - r - 2 * w, cy - r - 2 * w, cx + r + 2 * w, cy + r + 2 * w), outline=WHITE + (255,), width=12)
            img = out
    a = min(1.0, t / 0.25)
    if a < 1:
        img = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), img, max(0.0, a))
    return img.convert('RGB').tobytes()


if __name__ == '__main__':
    only = os.environ.get('FRAMES')
    if only:
        for i in map(int, only.split(',')):
            Image.frombytes('RGB', (W, H), frame(i)).save(f'{OUT}_{i:04d}.png')
        sys.exit(0)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', f'{HERE}/cancion_rescue_camilo.mp3', '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS),
           '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', f'{DUR:.2f}', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for buf in pool.imap(frame, range(int(DUR * FPS)), chunksize=4):
            p.stdin.write(buf)
    p.stdin.close()
    sys.exit(p.wait())
