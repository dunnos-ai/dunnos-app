"""Short 01 · "Stretch with Maddy" — montaje local, 1080x1920, 30 fps, MP4.

Usa la escena inicial de Maddy, el cierre con Dunni y la canción generada.
Uso:  python3 render_short.py <dunni.png> <fuente.ttf> <salida.mp4>
No genera créditos: todo el movimiento y los textos se hacen aquí.
"""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 30.0
HERE = __file__.rsplit('/', 1)[0]
DUNNI, FONT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NAVY, LIME, PINK, YELLOW, GREEN, BG = (7, 42, 119), (187, 240, 0), (255, 95, 148), (255, 238, 21), (100, 215, 34), (247, 245, 239)
BEAT = 60 / 118

maddy = Image.open(f'{HERE}/escena_inicial_maddy_1080x1920.png').convert('RGB')
dunni = Image.open(DUNNI).convert('RGB')
FACE = (545, 720)          # centro de la cara de Maddy en la escena inicial


def font(size):
    return ImageFont.truetype(FONT, size)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def pop(t, t0, d=0.35):
    """Escala de entrada con rebote (0 → 1.08 → 1)."""
    x = (t - t0) / d
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return math.sin(x * math.pi * 0.75) / math.sin(math.pi * 0.75) * (1 + 0.08 * math.sin(x * math.pi))


def camera(img, zoom, cx, cy, angle=0.0):
    """Recorta alrededor de (cx, cy) con zoom y lo devuelve a 1080x1920."""
    w, h = W / zoom, H / zoom
    cx = min(max(cx, w / 2), W - w / 2)
    cy = min(max(cy, h / 2), H - h / 2)
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    out = img.resize((W, H), Image.LANCZOS, box=box)
    if angle:
        out = out.rotate(angle, resample=Image.BICUBIC, fillcolor=BG)
    return out


def pill(canvas, text, cy, size, fg, bg, scale=1.0, rot=0.0):
    """Texto en píldora redondeada, centrado en x, con escala y giro."""
    if scale <= 0.01:
        return
    f = font(int(size))
    l, t, r, b = f.getbbox(text)
    tw, th = r - l, b - t
    pad_x, pad_y = int(size * 0.45), int(size * 0.28)
    tile = Image.new('RGBA', (tw + 2 * pad_x, th + 2 * pad_y), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle((0, 0, tile.width - 1, tile.height - 1), radius=tile.height // 2, fill=bg + (255,))
    d.text((pad_x - l, pad_y - t), text, font=f, fill=fg)
    nw, nh = max(1, int(tile.width * scale)), max(1, int(tile.height * scale))
    tile = tile.resize((nw, nh), Image.LANCZOS)
    if rot:
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=True)
    # sombra suave
    sh = Image.new('RGBA', tile.size, (0, 0, 0, 0))
    sh.paste((7, 42, 119, 60), mask=tile.split()[3])
    x, y = (W - tile.width) // 2, int(cy - tile.height / 2)
    canvas.alpha_composite(sh, (x + 8, y + 12))
    canvas.alpha_composite(tile, (x, y))


def frame(t):
    beat = abs(math.sin(math.pi * t / BEAT))          # 0..1 en cada tiempo
    bob = 10 * math.sin(2 * math.pi * t / (2 * BEAT))  # balanceo del cuerpo

    if t < 4:                                   # 0:00 saludo
        z = 1.0 + 0.05 * ease(t / 4)
        img = camera(maddy, z, W / 2, H / 2 + 120 + bob)
    elif t < 12:                                # 0:04 Stretch up high!
        z = 1.05 + 0.02 * beat
        img = camera(maddy, z, W / 2, H / 2 + 100 + bob)
    elif t < 20:                                # 0:12 Touch your toes! (cámara baja)
        k = ease((t - 12) / 1.2)
        z = 1.07 + 0.08 * k
        img = camera(maddy, z, W / 2, H / 2 + 100 + 260 * k + bob)
    elif t < 26:                                # 0:20 Wiggle your nose! (close-up)
        k = ease((t - 20) / 1.0)
        z = 1.15 + 0.55 * k
        cy = (H / 2 + 360) * (1 - k) + (FACE[1] + 120) * k
        wiggle = 2.2 * math.sin(2 * math.pi * t / BEAT) * k
        img = camera(maddy, z, W / 2 * (1 - k) + FACE[0] * k, cy, wiggle)
    else:                                       # 0:26 Dunni cierra
        k = ease((t - 26) / 0.6)
        last = camera(maddy, 1.7, FACE[0], FACE[1] + 120)
        dz = 1.08 - 0.06 * ease((t - 26) / 4)
        dimg = camera(dunni, dz, W / 2, H / 2 + 120)
        img = Image.blend(last, dimg, k)

    c = img.convert('RGBA')
    if t < 4:
        pill(c, 'Good morning!', 230, 120, NAVY, LIME, pop(t, 0.3))
        pill(c, 'Stretch with me!', 395, 84, NAVY, YELLOW, pop(t, 1.6))
    elif t < 12:
        again = t >= 8
        pill(c, 'Stretch up high!', 230, 118, NAVY, LIME, pop(t, 4.0) * (1 + 0.05 * beat))
        pill(c, 'Up! Up! Up!', 395, 90, NAVY, YELLOW, pop(t, 4.4) * (1 + 0.08 * beat))
        if again:
            pill(c, 'Again!', 1500, 80, (255, 255, 255), PINK, pop(t, 8.0), rot=-6)
    elif t < 20:
        cols = [PINK, GREEN, YELLOW, LIME]
        col = cols[int((t - 12) / (2 * BEAT)) % len(cols)]
        pill(c, 'Touch your toes!', 200, 118, NAVY, col, pop(t, 12.0) * (1 + 0.05 * beat))
        pill(c, 'Down, down, down!', 1560, 80, NAVY, (255, 255, 255), pop(t, 13.0))
    elif t < 26:
        rot = 4 * math.sin(2 * math.pi * t / BEAT)
        pill(c, 'Wiggle your nose!', 200, 116, NAVY, PINK, pop(t, 20.3), rot=rot)
        if t > 24:
            pill(c, 'Hooray!', 1480, 110, NAVY, YELLOW, pop(t, 24.2), rot=-5)
    else:
        pill(c, 'Dunno?', 330, 130, (255, 255, 255), NAVY, pop(t, 26.3))
        pill(c, "Let's find out!", 500, 92, NAVY, LIME, pop(t, 27.0))
        pill(c, 'EP01 · Good Morning, Sun!', 1500, 62, NAVY, (255, 255, 255), pop(t, 28.0))

    # fundido de entrada y de salida
    a = min(1.0, t / 0.25, (DUR - t) / 0.35)
    if a < 1:
        c = Image.blend(Image.new('RGBA', (W, H), BG + (255,)), c, max(0.0, a))
    return c.convert('RGB')


cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-i', f'{HERE}/cancion_stretch_with_maddy.mp3', '-map', '0:v', '-map', '1:a',
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS),
       '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close()
sys.exit(p.wait())
