"""Teaser · "We Are Dunnos Kids!" — 9:16, 30 fps, con la canción oficial.

Toma la canción desde el segundo 5.0 (SONG0) para empezar con el intro.
Tiempos del teaser = tiempo de la canción - SONG0.

  0.0-2.7   Logo real de dunnos KIDS sobre la plaza (nunca un logo generado)
  2.7-10.7  clip_saltan.mp4 (IA): "Long arms up… jump up high" + nombres
 10.7-18.6  Animación local: Maddy y Dunni en la ciudad, "Don't know the word?"
 18.6-30.5  clip_coro.mp4 (IA): coro "We are Dunnos Kids! Hey!"
 30.5-33.5  Tarjeta de marca (../endcard.py)

Uso: python3 render_teaser.py <fuente.ttf> <salida.mp4>
"""
import math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CANAL = os.path.join(HERE, '..')
sys.path.insert(0, CANAL)
sys.path.insert(0, os.path.join(CANAL, 'short01'))
import render_short as rs  # noqa: E402  helpers: pill, pop, place, hop, sparkles, background, maddy
import endcard  # noqa: E402
from PIL import Image, ImageFilter  # noqa: E402

W, H, FPS = rs.W, rs.H, rs.FPS
SONG0 = 5.0
T_CARD = 30.5
DUR = T_CARD + endcard.CARD
NAVY, LIME, PINK, YELLOW, GREEN, WHITE = rs.NAVY, rs.LIME, rs.PINK, rs.YELLOW, rs.GREEN, rs.WHITE
BEAT = 60 / 124
FR = os.path.join(HERE, '_frames')
CLIPS = {'saltan': (2.7, 10.7, 1.30), 'coro': (18.6, 30.5, 1.08)}   # inicio, fin, zoom
LOGO = Image.open(os.path.join(CANAL, 'marcas', 'logo_dunnos_kids.png')).convert('RGBA')
LOGO = LOGO.resize((960, int(LOGO.height * 960 / LOGO.width)), Image.LANCZOS)
INTRO_BG = Image.open(os.path.join(HERE, 'frames', 'frame_saltan.jpg')).convert('RGB').resize((W, H)).filter(
    ImageFilter.GaussianBlur(14))
INTRO_BG = Image.blend(INTRO_BG, Image.new('RGB', (W, H), NAVY), 0.72).convert('RGBA')   # velo navy: el logo blanco se lee


def fit_pill(c, text, cy, size, fg, bg, scale=1.0, rot=0.0, maxw=960):
    """Como rs.pill, pero baja el tamaño hasta que la píldora cabe en maxw."""
    while size > 40:
        l, _, r, _ = rs.font(int(size)).getbbox(text)
        if (r - l) + 0.9 * size <= maxw:
            break
        size -= 4
    rs.pill(c, text, cy, size, fg, bg, scale, rot)


def s(song_t):                       # tiempo de canción -> tiempo de teaser
    return song_t - SONG0


def extract():
    for n in CLIPS:
        d = os.path.join(FR, n)
        if os.path.isdir(d) and os.listdir(d):
            continue
        os.makedirs(d, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/clip_{n}.mp4', '-vf',
                        f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                        '-q:v', '2', f'{d}/%04d.jpg'], check=True)


def clip(n, t):
    a, b, z = CLIPS[n]
    d = os.path.join(FR, n)
    count = len(os.listdir(d))
    k = (t - a) / (b - a)                      # se estira para llenar el tramo
    i = min(count, max(1, int(k * count) + 1))
    im = Image.open(f'{d}/{i:04d}.jpg')
    if z != 1:                                 # acerca a los personajes (están chicos en cuadro)
        zw, zh = int(W / z), int(H / z)
        cx, cy = W // 2, int(H * 0.47)
        im = im.crop((cx - zw // 2, cy - zh // 2, cx + zw // 2, cy + zh // 2)).resize((W, H), Image.LANCZOS)
    return im.convert('RGBA')


NAMES = [(11.62, 'Maddy', PINK), (12.12, 'Ritter', LIME), (12.54, 'Stella', YELLOW),
         (13.54, 'Tomi', GREEN), (14.02, 'Pia', PINK), (14.50, 'Lulú', LIME), (15.08, '…and YOU!', YELLOW)]


def scene(t):
    beat = abs(math.sin(math.pi * t / BEAT))
    if t < 2.7:                                            # logo
        c = INTRO_BG.copy()
        k = rs.back_out(min(1.0, t / 0.6))
        lg = LOGO.resize((max(1, int(LOGO.width * k)), max(1, int(LOGO.height * k))), Image.LANCZOS)
        y = int(H * 0.42 - lg.height / 2 + 12 * math.sin(2 * math.pi * t / (2 * BEAT)))
        c.alpha_composite(lg, ((W - lg.width) // 2, y))
        rs.pill(c, 'Hey! Hey!', 1250, 110, NAVY, LIME, rs.pop(t, 0.9) * (1 + 0.06 * beat), rot=-4)
        rs.sparkles(c, t, 0.2, 26, 5)
        return c
    if t < 10.7:                                           # saltan + nombres
        c = clip('saltan', t)
        if t < s(NAMES[0][0]):
            rs.pill(c, 'Long arms up!', 230, 112, NAVY, LIME, rs.pop(t, s(7.72)) * (1 + 0.05 * beat))
            rs.pill(c, 'Jump up high!', 1780, 104, NAVY, YELLOW, rs.pop(t, s(10.6)) * (1 + 0.06 * beat))
        else:
            shown = [n for n in NAMES if t >= s(n[0])]
            st, name, col = shown[-1]
            rs.pill(c, name, 1760, 130, NAVY if col != PINK else WHITE, col, rs.pop(t, s(st)), rot=-4 + 8 * (len(shown) % 2))
            rs.pill(c, 'Dunnos Kids', 230, 84, WHITE, NAVY, 1.0)
        return c
    if t < 18.6:                                           # pre-coro local
        lt = t - 10.7
        c = rs.background('ciudad', t).convert('RGBA')
        ym, sqm = rs.hop(lt, 2 * BEAT, 34)
        rs.place(c, rs.maddy(t, 1.0 if lt > 4 else 0.0), 330, rs.FLOOR + 10, 0.70, 1 + 0.05 * sqm, 1 - 0.06 * sqm,
                 4 * math.sin(2 * math.pi * lt / (2 * BEAT)), lift=ym)
        yd, sqd = rs.hop(lt + BEAT, 2 * BEAT, 40)
        rs.place(c, rs.DUNNI, 790, rs.FLOOR + 10, 0.52 * rs.back_out(min(1, lt / 0.5)), 1 + 0.07 * sqd, 1 - 0.08 * sqd,
                 -4 * math.sin(2 * math.pi * lt / (2 * BEAT)), lift=yd)
        if t < s(21.0):
            fit_pill(c, "Don't know the word?", 250, 92, WHITE, NAVY, rs.pop(t, s(17.66)))
            rs.pill(c, "That's okay!", 410, 100, NAVY, LIME, rs.pop(t, s(18.9)))
        else:
            rs.pill(c, 'Dunno?', 250, 130, WHITE, NAVY, rs.pop(t, s(21.0)))
            rs.pill(c, "Let's find out!", 420, 100, NAVY, YELLOW, rs.pop(t, s(21.76)) * (1 + 0.05 * beat))
            rs.sparkles(c, t, s(22.5), 24, 9)
        return c
    c = clip('coro', t)                                    # coro
    if t >= s(26.0):
        txt, col, fg, t0 = ('We are Dunnos Kids!', LIME, NAVY, s(26.16))
        if t >= s(29.2):
            txt, col, fg, t0 = ('We sing in English every day!', YELLOW, NAVY, s(29.28))
        if t >= s(31.9):
            txt, col, fg, t0 = ('We are Dunnos Kids!', PINK, WHITE, s(31.98))
        if t >= s(33.6):
            txt, col, fg, t0 = ("Dunno? Let's find out!", LIME, NAVY, s(33.62))
        fit_pill(c, txt, 230, 100, fg, col, rs.pop(t, t0) * (1 + 0.04 * beat))
        for h0 in (27.6, 33.38):
            if s(h0) <= t < s(h0) + 1.1:
                rs.pill(c, 'Hey!', 1700, 150, NAVY, YELLOW, rs.pop(t, s(h0)), rot=-8)
        if t >= s(34.6):
            rs.pill(c, 'Hooray!', 1700, 130, NAVY, YELLOW, rs.pop(t, s(34.62)), rot=6)
            rs.sparkles(c, t, s(34.6), 30, 13)
    return c


CUTS = [(2.7, LIME), (10.7, PINK), (18.6, YELLOW)]


def frame(i):
    t = i / FPS
    if t >= T_CARD:
        img = endcard.compose(t, T_CARD, scene(T_CARD - 1 / FPS), rs.FONT)
        a = min(1.0, (DUR - t) / 0.35)
        if a < 1:
            img = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), img, max(0.0, a))
        return img.convert('RGB').tobytes()
    img = scene(t)
    for T, col in CUTS:
        if T <= t < T + 0.45:
            k = rs.ease((t - T) / 0.45)
            out = scene(T - 1 / FPS)
            r = k * 1150
            cx, cy = W / 2, H * 0.52
            from PIL import ImageDraw
            mask = Image.new('L', (W, H), 0)
            ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
            out.paste(img, (0, 0), mask)
            if k < 1:
                d = ImageDraw.Draw(out)
                w = 34
                d.ellipse((cx - r - w, cy - r - w, cx + r + w, cy + r + w), outline=col + (255,), width=w)
                d.ellipse((cx - r - 2 * w, cy - r - 2 * w, cx + r + 2 * w, cy + r + 2 * w), outline=WHITE + (255,), width=12)
            img = out
    a = min(1.0, t / 0.25)
    if a < 1:
        img = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), img, max(0.0, a))
    return img.convert('RGB').tobytes()


if __name__ == '__main__':
    extract()
    from multiprocessing import Pool
    only = os.environ.get('FRAMES')
    if only:
        for i in map(int, only.split(',')):
            Image.frombytes('RGB', (W, H), frame(i)).save(f'{rs.OUT}_{i:04d}.png')
        sys.exit(0)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-ss', str(SONG0), '-i', f'{HERE}/cancion_we_are_dunnos_kids.mp3', '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS),
           '-c:a', 'aac', '-b:a', '192k', '-af', f'apad,afade=t=out:st={DUR - 1.8:.2f}:d=1.8', '-t', f'{DUR:.2f}',
           '-movflags', '+faststart', rs.OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for buf in pool.imap(frame, range(int(DUR * FPS)), chunksize=4):
            p.stdin.write(buf)
    p.stdin.close()
    sys.exit(p.wait())
