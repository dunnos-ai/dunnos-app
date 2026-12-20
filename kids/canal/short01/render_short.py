"""Short 01 · "Stretch with Maddy" — animación local, 1080x1920, 30 fps, MP4.

Maddy (recorte) se mueve encima de 4 fondos: cuarto de juguetes, juguetería,
parque y ciudad de niños. Dunni entra al final. Sin video de pago: todo el
movimiento (saltos, estirar, agacharse, contoneo, sombra, transiciones) se
calcula aquí.

Termina con la tarjeta de marca (dunnos KIDS + Inglés Individual) de ../endcard.py.

Uso:  python3 render_short.py <fuente.ttf> <salida.mp4>
      FRAMES=0,150,400 python3 render_short.py <fuente.ttf> <prefijo>   (solo PNG de prueba)
"""
import math, os, subprocess, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import endcard  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
T_CARD = 29.4                      # entra la tarjeta final con los logos
DUR = T_CARD + endcard.CARD
HERE = os.path.dirname(os.path.abspath(__file__))
FONT, OUT = sys.argv[1], sys.argv[2]
NAVY, LIME, PINK, YELLOW, GREEN, WHITE = (7, 42, 119), (187, 240, 0), (255, 95, 148), (255, 238, 21), (100, 215, 34), (255, 255, 255)
BEAT = 60 / 118
FLOOR = 1700                       # línea de los pies


def load_cut(name):
    im = Image.open(f'{HERE}/{name}').convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())


MADDY = load_cut('maddy_recorte.png')
import maddy_rig  # noqa: E402
RIG = maddy_rig.MaddyRig()


def maddy(t, amp):
    """Maddy con el rig: saluda con el brazo (amp 0..1) y parpadea sola."""
    return RIG.sprite(maddy_rig.wave_at(t) * amp if amp else 0.0, maddy_rig.blink_at(t))
DUNNI = load_cut('dunni_recorte.png')
FACE_M = (405, 175)                # cara de Maddy dentro del recorte
PAD = 1.10                         # fondos un poco más grandes para el parallax
BGS = {}
for n in ('cuarto', 'jugueteria', 'parque', 'ciudad'):
    BGS[n] = Image.open(f'{HERE}/fondo_{n}.jpg').convert('RGB').resize((int(W * PAD), int(H * PAD)), Image.LANCZOS)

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
    """0 → 1 pasándose un poco y volviendo (rebote de entrada)."""
    x = max(0.0, min(1.0, x))
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def pop(t, t0, d=0.35):
    x = (t - t0) / d
    return 0.0 if x <= 0 else back_out(x)


def hop(t, period, height):
    """Salto cada `period`: devuelve (altura, squash 0..1 al aterrizar)."""
    ph = (t % period) / period
    air = 0.7
    if ph < air:
        return height * math.sin(math.pi * ph / air), 0.0
    return 0.0, math.sin(math.pi * (ph - air) / (1 - air))


# ---------- fondos ----------
def background(name, t, zoom=1.0):
    img = BGS[name]
    dx = 0.5 * (img.width - W) + 0.45 * (img.width - W) * math.sin(t * 0.35)
    dy = 0.5 * (img.height - H) + 0.25 * (img.height - H) * math.sin(t * 0.22 + 1)
    if zoom == 1.0:
        return img.crop((int(dx), int(dy), int(dx) + W, int(dy) + H))
    w, h = W / zoom, H / zoom
    cx = min(max(dx + W / 2, w / 2), img.width - w / 2)
    cy = min(max(dy + H * 0.45, h / 2), img.height - h / 2)
    return img.resize((W, H), Image.BILINEAR, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))


# ---------- personaje ----------
def place(canvas, sprite, fx, fy, s, sx=1.0, sy=1.0, rot=0.0, shadow=True, lift=0.0):
    """Pega `sprite` con los pies (centro inferior) en (fx, fy); escala y gira alrededor de los pies."""
    if s <= 0.01:
        return
    if shadow:
        k = max(0.35, 1 - lift / 260)
        sw = max(8, int(sprite.width * s * sx * 0.95 * k))
        shh = max(8, int(sw * 0.22))
        sm = SHADOW.resize((sw, shh))
        col = Image.new('RGBA', sm.size, (7, 42, 119, 0))
        col.putalpha(sm.point(lambda v: int(v * 0.42 * k)))
        canvas.alpha_composite(col, (int(fx - sw / 2), int(fy - shh / 2 + 6)))
    Sx, Sy = s * sx, s * sy
    th = math.radians(rot)
    c, si = math.cos(th), math.sin(th)
    px, py = sprite.width / 2, sprite.height
    fy -= lift
    a, b = c / Sx, si / Sx
    d, e = -si / Sy, c / Sy
    coef = (a, b, px - a * fx - b * fy, d, e, py - d * fx - e * fy)
    canvas.alpha_composite(sprite.transform((W, H), Image.AFFINE, coef, resample=Image.BICUBIC))


# ---------- textos ----------
def pill(canvas, text, cy, size, fg, bg, scale=1.0, rot=0.0):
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
    x, y = (W - tile.width) // 2, int(cy - tile.height / 2)
    canvas.alpha_composite(sh, (x + 8, y + 12))
    canvas.alpha_composite(tile, (x, y))


def sparkles(canvas, t, t0, n=26, seed=7):
    """Confeti de estrellitas y bolitas de colores que cae."""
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
        col = cols[i % len(cols)]
        if i % 3 == 0:
            pts = []
            for k in range(10):
                ang = math.pi / 5 * k + t * 3 + i
                rr = sz * (1.0 if k % 2 == 0 else 0.45)
                pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
            d.polygon(pts, fill=col)
        else:
            d.ellipse((x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2), fill=col)


# ---------- escenas ----------
def scene(t):
    if t < 4:                                       # cuarto de juguetes · saludo
        c = background('cuarto', t).convert('RGBA')
        y, sq = hop(t - 0.7, 2 * BEAT, 26) if t > 0.7 else (0.0, 0.0)
        sway = 5 * math.sin(2 * math.pi * t / (2 * BEAT))
        place(c, maddy(t, 1.0), W / 2, FLOOR, 0.85 * back_out(t / 0.7), 1 + 0.06 * sq, 1 - 0.07 * sq, sway, lift=y)
        pill(c, 'Good morning!', 220, 120, NAVY, LIME, pop(t, 0.4))
        pill(c, 'Stretch with me!', 385, 84, NAVY, YELLOW, pop(t, 1.6))
    elif t < 12:                                    # juguetería · Stretch up high!
        c = background('jugueteria', t).convert('RGBA')
        lt = t - 4
        st = math.sin(2 * math.pi * (lt % (4 * BEAT)) / (4 * BEAT))   # -1 agachada · +1 estirada
        sx = 1 - 0.07 * max(0, st) + 0.06 * max(0, -st)
        sy = 1 + 0.13 * max(0, st) - 0.07 * max(0, -st)
        place(c, maddy(t, 0.35), W / 2 + 40 * math.sin(lt * 0.8), FLOOR, 0.82, sx, sy,
              3 * math.sin(2 * math.pi * lt / (8 * BEAT)), lift=55 * max(0, st) ** 2)
        beat = abs(math.sin(math.pi * t / BEAT))
        pill(c, 'Stretch up high!', 210, 118, NAVY, LIME, pop(t, 4.1) * (1 + 0.05 * beat))
        pill(c, 'Up! Up! Up!', 1820, 90, NAVY, YELLOW, pop(t, 4.5) * (1 + 0.08 * beat))
        if t >= 8:
            pill(c, 'Again!', 380, 80, WHITE, PINK, pop(t, 8.0), rot=-6)
    elif t < 20:                                    # parque · Touch your toes!
        c = background('parque', t).convert('RGBA')
        lt = t - 12
        bend = 0.5 - 0.5 * math.cos(2 * math.pi * (lt % (2 * BEAT)) / (2 * BEAT))   # 0..1..0
        side = 1 if int(lt / (2 * BEAT)) % 2 == 0 else -1
        place(c, maddy(t, 0.0), W / 2, FLOOR, 0.84, 1 + 0.10 * bend, 1 - 0.18 * bend, side * 7 * bend)
        beat = abs(math.sin(math.pi * t / BEAT))
        col = [PINK, GREEN, YELLOW, LIME][int(lt / (2 * BEAT)) % 4]
        pill(c, 'Touch your toes!', 210, 118, NAVY, col, pop(t, 12.1) * (1 + 0.05 * beat))
        pill(c, 'Down, down, down!', 1820, 80, NAVY, WHITE, pop(t, 13.0))
    elif t < 26:                                    # parque en primer plano · Wiggle your nose!
        lt = t - 20
        k = ease(lt / 1.0)
        c = background('parque', t, 1.0 + 0.25 * k).convert('RGBA')
        s = 0.84 + (1.55 - 0.84) * k
        fy = FLOOR * (1 - k) + (900 + (MADDY.height - FACE_M[1]) * s) * k
        wig = math.sin(2 * math.pi * lt / BEAT)
        fx = W / 2 + 18 * math.sin(4 * math.pi * lt / BEAT) * k
        y, sq = hop(lt, BEAT, 14 * k)
        place(c, maddy(t, 0.6), fx, fy, s, 1 + 0.04 * sq, 1 - 0.04 * sq, 6 * wig * k, shadow=k < 0.3, lift=y)
        pill(c, 'Wiggle your nose!', 200, 116, NAVY, PINK, pop(t, 20.3), rot=4 * wig)
        if t > 24:
            sparkles(c, t, 24.0, 22, 3)
            pill(c, 'Hooray!', 1750, 120, NAVY, YELLOW, pop(t, 24.2), rot=-5)
    else:                                           # ciudad de niños · entra Dunni
        lt = t - 26
        c = background('ciudad', t).convert('RGBA')
        ym, sqm = hop(lt, 2 * BEAT, 40)
        place(c, maddy(t, 1.0), 310, FLOOR + 10, 0.68, 1 + 0.06 * sqm, 1 - 0.07 * sqm,
              4 * math.sin(2 * math.pi * lt / (2 * BEAT)), lift=ym)
        if lt > 0.35:
            yd, sqd = hop(lt - 0.85 + BEAT, 2 * BEAT, 45) if lt > 0.85 else (0.0, 0.0)
            place(c, DUNNI, 790, FLOOR + 10, 0.54 * back_out((lt - 0.35) / 0.5), 1 + 0.07 * sqd, 1 - 0.08 * sqd,
                  -4 * math.sin(2 * math.pi * lt / (2 * BEAT)), lift=yd)
        sparkles(c, t, 26.2, 30, 11)
        pill(c, 'Dunno?', 300, 130, WHITE, NAVY, pop(t, 26.4))
        pill(c, "Let's find out!", 470, 92, NAVY, LIME, pop(t, 27.0))
        pill(c, 'EP01 · Good Morning, Sun!', 1830, 62, NAVY, WHITE, pop(t, 28.0))
    return c


CUTS = [4.0, 12.0, 20.0, 26.0]
RING = [LIME, PINK, YELLOW, GREEN]


def frame(i):
    t = i / FPS
    if t >= T_CARD:
        img = endcard.compose(t, T_CARD, scene(T_CARD - 1 / FPS), FONT)
        a = min(1.0, (DUR - t) / 0.35)
        if a < 1:
            img = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), img, max(0.0, a))
        return img.convert('RGB').tobytes()
    img = scene(t)
    for n, T in enumerate(CUTS):                    # transición: círculo que se abre con anillo de color
        if n == 2:                                  # 20 s: mismo parque, el zoom ya hace la transición
            continue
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
                rd.ellipse((cx - r - w, cy - r - w, cx + r + w, cy + r + w), outline=RING[n] + (255,), width=w)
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
           '-i', f'{HERE}/cancion_stretch_with_maddy.mp3', '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS),
           '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', f'{DUR:.2f}', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for buf in pool.imap(frame, range(int(DUR * FPS)), chunksize=4):
            p.stdin.write(buf)
    p.stdin.close()
    sys.exit(p.wait())
