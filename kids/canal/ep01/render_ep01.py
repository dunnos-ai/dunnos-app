"""EP01 · "Good Morning, Sun!" — video largo 16:9 (1920×1080, 30 fps, H.264 + AAC).

Uso: python3 render_ep01.py <fuente.ttf> <salida.mp4>

La canción (cancion_good_morning_sun.mp3, 120 s) manda: cada segmento de imagen se
coloca en el segundo exacto de la canción (letra_tiempos.json). Las 3 tomas de
Seedance (toma_despertar, toma_nico, toma_cocina) van en los momentos clave; el resto
usa clips ya hechos (Short 01 v2 y el teaser), cuadros clave con movimiento de cámara
y una práctica animada aquí con Dunni. Encima van la letra tipo karaoke (palabra por
palabra), las etiquetas de los personajes nuevos y, al final, la tarjeta de marca 16:9.
"""
import json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CANAL = os.path.join(HERE, '..')
sys.path.insert(0, CANAL)
import endcard  # noqa: E402

FONT, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1920, 1080, 30
SONG = f'{HERE}/cancion_good_morning_sun.mp3'
SONG_END, CARD = 120.0, 3.0
NAVY, LIME, PINK, YELLOW, WHITE, RED = endcard.NAVY, endcard.LIME, endcard.PINK, endcard.YELLOW, endcard.WHITE, endcard.RED
tmp = tempfile.mkdtemp()

# (inicio en la canción, fin, tipo, fuente, opciones)
SEGS = [
    (0.0, 10.3, 'still', 'frames/clave_despertar.jpg', dict(z0=1.18, z1=1.04)),
    (10.3, 22.3, 'clip', 'toma_despertar.mp4', {}),
    (22.3, 30.3, 'vert', '../short01/v2/clip_jugueteria.mp4', {}),
    (30.3, 38.3, 'vert', '../short01/v2/clip_ciudad.mp4', {}),
    (38.3, 46.3, 'still', 'frames/clave_cocina.jpg', dict(z0=1.0, z1=1.12)),
    (46.3, 58.3, 'clip', 'toma_nico.mp4', {}),
    (58.3, 66.3, 'still', 'frames/clave_wake_up_nico.jpg', dict(z0=1.12, z1=1.0)),
    (66.3, 76.3, 'vert', '../teaser/clip_coro.mp4', {}),
    (76.3, 86.6, 'practice', None, {}),
    (86.6, 94.6, 'vert', '../short01/v2/clip_parque.mp4', {}),
    (94.6, 106.6, 'clip', 'toma_cocina.mp4', {}),
    (106.6, SONG_END, 'laststill', 'toma_cocina.mp4', dict(z0=1.12, z1=1.0)),
    (SONG_END, SONG_END + CARD, 'card', None, {}),
]
NO_KARAOKE = [(0, 13.0), (76.3, 86.6), (112.9, 999)]
TAGS = [(11.0, 15.5, 'Mommy Dana', PINK), (22.6, 27.0, 'Maddy', LIME),
        (50.0, 53.4, 'Nico & Mimi', YELLOW), (53.6, 57.8, 'Daddy Leo', LIME)]


def f(size):
    return ImageFont.truetype(FONT, size)


def run(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


def enc(out):
    return ['-r', str(FPS), '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-an', out]


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def pipe(n, frame, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *enc(out)], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg falló: ' + out)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def kenburns(img, dur, z0, z1, out):
    base = cover(img.convert('RGB'), W, H).resize((W * 2, H * 2), Image.LANCZOS)

    def fr(t):
        z = z0 + (z1 - z0) * ease(t / dur)
        cw, ch = W * 2 / z, H * 2 / z
        x, y = (W * 2 - cw) / 2, (H * 2 - ch) / 2
        return base.resize((W, H), Image.BILINEAR, box=(x, y, x + cw, y + ch))
    pipe(round(dur * FPS), fr, out)


def last_frame(src):
    p = f'{tmp}/last_{os.path.basename(src)}.png'
    run('-sseof', '-0.1', '-i', src, '-frames:v', '1', p)
    return Image.open(p)


def practice(dur, t0, out):
    """Dunni invita al peque a repetir: "Your turn! Say: good morning!" … "Great job!"."""
    bg = cover(Image.open(f'{HERE}/frames/clave_despertar.jpg').convert('RGB'), W, H).filter(ImageFilter.GaussianBlur(24))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (255, 214, 90)), 0.45).convert('RGBA')
    dunni = Image.open(f'{CANAL}/short01/dunni_recorte.png').convert('RGBA')
    dunni = dunni.crop(dunni.getbbox())
    dunni = dunni.resize((round(dunni.width * 620 / dunni.height), 620), Image.LANCZOS)
    beat = 60 / 112

    def mic(d, cx, cy, s, col):
        d.rounded_rectangle((cx - 34 * s, cy - 80 * s, cx + 34 * s, cy + 20 * s), radius=34 * s, fill=col)
        d.arc((cx - 58 * s, cy - 40 * s, cx + 58 * s, cy + 50 * s), 0, 180, fill=col, width=int(12 * s))
        d.line((cx, cy + 50 * s, cx, cy + 90 * s), fill=col, width=int(12 * s))
        d.line((cx - 40 * s, cy + 90 * s, cx + 40 * s, cy + 90 * s), fill=col, width=int(12 * s))

    def fr(lt):
        t = t0 + lt
        im = bg.copy()
        d = ImageDraw.Draw(im)
        b = abs(math.sin(math.pi * lt / beat))
        sq = 1 - 0.06 * (1 - b)
        dw, dh = int(dunni.width / sq), int(dunni.height * sq)
        im.alpha_composite(dunni.resize((dw, dh)), (440 - dw // 2, int(H - 150 - dh - 60 * b)))
        if t >= 77.3:
            k = endcard._back_out((t - 77.3) / 0.4)
            fs = int(120 * k)
            if fs > 4:
                d.text((1180, 250), 'Your turn!', font=f(fs), fill=NAVY, anchor='mm', stroke_width=8, stroke_fill=WHITE)
        if 78.7 <= t < 80.9:
            k = endcard._back_out((t - 78.7) / 0.4)
            if k > 0.05:
                d.text((1180, 450), 'Say:', font=f(int(70 * k)), fill=NAVY, anchor='mm')
                d.rounded_rectangle((760, 520, 1600, 680), radius=80, fill=LIME, outline=NAVY, width=8)
                d.text((1180, 605), 'Good morning!', font=f(int(100 * k)), fill=NAVY, anchor='mm')
            if t >= 80.2:
                pulse = 1 + 0.12 * math.sin(t * 12)
                mic(d, 1180, 840, 1.0 * pulse, PINK)
        if t >= 80.9:
            k = endcard._back_out((t - 80.9) / 0.45)
            if k > 0.05:
                d.rounded_rectangle((820, 470, 1540, 720), radius=120, fill=PINK, outline=WHITE, width=10)
                d.text((1180, 600), 'Great job!', font=f(int(120 * k)), fill=WHITE, anchor='mm')
                for i in range(7):
                    a = i / 7 * 2 * math.pi + t
                    r = 330 + 20 * math.sin(t * 6 + i)
                    x, y = 1180 + r * math.cos(a), 595 + 0.6 * r * math.sin(a)
                    s = 26 * k
                    pts = [(x + (s if j % 2 == 0 else s * 0.45) * math.cos(j * math.pi / 5 - math.pi / 2),
                            y + (s if j % 2 == 0 else s * 0.45) * math.sin(j * math.pi / 5 - math.pi / 2)) for j in range(10)]
                    d.polygon(pts, fill=YELLOW, outline=NAVY)
        return im
    pipe(round(dur * FPS), fr, out)


def card16(lt):
    """Tarjeta de marca 16:9 con los logos reales (marcas/)."""
    c = Image.new('RGBA', (W, H), NAVY + (255,))
    d = ImageDraw.Draw(c)
    for i, (x, y, r, col) in enumerate(endcard.DOTS):
        x, y = x * W / 1080, y * H / 1920
        k = endcard._back_out((lt - 0.05 * i) / 0.4)
        y += 10 * math.sin(lt * 3 + i)
        rr = r * k
        if rr > 0.5:
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
    endcard._paste_scaled(c, endcard._logo('logo_dunnos_kids', 820), W / 2, 380, endcard._back_out((lt - 0.15) / 0.45))
    endcard._paste_scaled(c, endcard._logo('logo_ingles_individual', 480), W / 2, 660, endcard._back_out((lt - 0.55) / 0.4))
    k = endcard._back_out((lt - 0.95) / 0.4)
    if k > 0.01:
        ft = f(int(76 * k))
        tw = d.textlength('¡Suscríbete!', font=ft)
        pulse = 1 + 0.04 * math.sin(lt * 7)
        hw, hh = (tw / 2 + 44) * pulse, (52 * k) * pulse
        d.rounded_rectangle((W / 2 - hw, 880 - hh, W / 2 + hw, 880 + hh), radius=hh, fill=PINK, outline=WHITE, width=5)
        d.text((W / 2, 884), '¡Suscríbete!', font=ft, fill=WHITE, anchor='mm')
    fo = min(1.0, (CARD - lt) / 0.35)
    if fo < 1:
        c = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), c, max(0.0, fo))
    return c


# ── 1. Base de imagen, segmento por segmento ──────────────────────────
parts = []
for i, (a, b, kind, src, o) in enumerate(SEGS):
    dur, out = b - a, f'{tmp}/seg{i:02d}.mp4'
    path = os.path.join(HERE, src) if src else None
    print(f'{a:6.1f}–{b:6.1f} {kind} {src or ""}')
    if kind == 'clip':
        run('-i', path, '-t', str(dur), '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=2', '-t', str(dur), *enc(out))
    elif kind == 'vert':
        fw = round(H * 9 / 16)
        run('-i', path, '-filter_complex',
            f'[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=3,split[a][b];[a]scale={W}:-2,crop={W}:{H},boxblur=30:3,eq=brightness=-0.05:saturation=1.2[bg];'
            f'[b]scale={fw}:{H},setsar=1[fg];[bg][fg]overlay=({W}-{fw})/2:0,setsar=1[v]', '-map', '[v]', '-t', str(dur), *enc(out))
    elif kind == 'still':
        kenburns(Image.open(path), dur, o['z0'], o['z1'], out)
    elif kind == 'laststill':
        kenburns(last_frame(path), dur, o['z0'], o['z1'], out)
    elif kind == 'practice':
        practice(dur, a, out)
    elif kind == 'card':
        pipe(round(dur * FPS), card16, out)
    parts.append(out)
with open(f'{tmp}/list.txt', 'w') as fh:
    fh.writelines(f"file '{p}'\n" for p in parts)
base = f'{tmp}/base.mp4'
run('-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', base)

# ── 2. Letra tipo karaoke, etiquetas y título encima ──────────────────
words = json.load(open(f'{HERE}/letra_tiempos.json'))['words']
for i, w in enumerate(words):
    nxt = words[i + 1]['start'] if i + 1 < len(words) else w['start'] + 0.8
    w['end'] = min(nxt, w['start'] + 0.9)
lines, cur = [], []
for w in words:
    if cur and w['start'] - cur[-1]['end'] > 1.0:
        lines.append(cur)
        cur = []
    cur.append(w)
    if w['text'][-1] in '.!':
        lines.append(cur)
        cur = []
if cur:
    lines.append(cur)
LF = f(64)


def karaoke(im, t):
    if any(a <= t < b for a, b in NO_KARAOKE):
        return
    for k, ln in enumerate(lines):
        a, b = ln[0]['start'] - 0.35, ln[-1]['end'] + 0.5
        if k + 1 < len(lines):
            b = min(b, lines[k + 1][0]['start'] - 0.35)
        if a <= t < b:
            break
    else:
        return
    d = ImageDraw.Draw(im)
    texts = [w['text'] for w in ln]
    sp = d.textlength(' ', font=LF)
    ws = [d.textlength(x, font=LF) for x in texts]
    total = sum(ws) + sp * (len(ws) - 1)
    a_in = ease((t - a) / 0.2)
    y = 975 + 30 * (1 - a_in)
    over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    od.rounded_rectangle((W / 2 - total / 2 - 44, y - 56, W / 2 + total / 2 + 44, y + 52), radius=54, fill=NAVY + (int(215 * a_in),))
    x = W / 2 - total / 2
    for w, ww in zip(ln, ws):
        on = w['start'] <= t
        now = w['start'] <= t < w['end']
        col = YELLOW if now else (WHITE if on else (170, 185, 225))
        lift = -8 * math.sin(min(1, (t - w['start']) / 0.25) * math.pi) if now else 0
        od.text((x, y + lift), w['text'], font=LF, fill=col + (int(255 * a_in),), anchor='lm')
        x += ww + sp
    im.alpha_composite(over)


def tags(im, t):
    for a, b, name, col in TAGS:
        if a <= t < b:
            k = endcard._back_out((t - a) / 0.4) * ease((b - t) / 0.3)
            if k < 0.03:
                continue
            ft = f(54)
            d = ImageDraw.Draw(im)
            tw = d.textlength(name, font=ft)
            x0 = 60 - (1 - k) * (tw + 200)
            d.rounded_rectangle((x0, 60, x0 + tw + 70, 150), radius=45, fill=col, outline=NAVY, width=6)
            d.text((x0 + 35 + tw / 2, 108), name, font=ft, fill=NAVY, anchor='mm')
            d.text((x0 + 22, 180), 'Meet the family!', font=f(34), fill=WHITE, anchor='lm', stroke_width=4, stroke_fill=NAVY)


def titles(im, t):
    d = ImageDraw.Draw(im)
    if t < 10.3:
        k = endcard._back_out((t - 0.6) / 0.5)
        fo = ease((10.3 - t) / 0.5)
        if k > 0.02:
            over = Image.new('RGBA', (W, H), NAVY + (int(120 * fo),))
            im.alpha_composite(over)
            endcard._paste_scaled(im, endcard._logo('logo_dunnos_kids', 560), W / 2, 260, k * fo)
            k2 = endcard._back_out((t - 1.6) / 0.5) * fo
            if k2 > 0.02:
                d = ImageDraw.Draw(im)
                d.text((W / 2, 520), 'Good Morning, Sun!', font=f(int(150 * k2)), fill=WHITE, anchor='mm', stroke_width=10, stroke_fill=NAVY)
                d.rounded_rectangle((W / 2 - 120 * k2, 650 - 40 * k2, W / 2 + 120 * k2, 650 + 40 * k2), radius=40 * k2, fill=YELLOW, outline=NAVY, width=5)
                d.text((W / 2, 654), 'EP01', font=f(int(54 * k2)), fill=NAVY, anchor='mm')
    if 112.9 <= t < SONG_END:
        k = endcard._back_out((t - 112.9) / 0.5)
        if k > 0.02:
            d.text((W / 2, 520), 'Good morning, sun!', font=f(int(170 * k)), fill=YELLOW, anchor='mm', stroke_width=12, stroke_fill=NAVY)


total = SONG_END + CARD
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
encp = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-i', SONG, '-filter_complex', f'[1:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={total}[a]',
                         '-map', '0:v', '-map', '[a]', '-t', str(total), '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
                         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    t = n / FPS
    if t < SONG_END:
        im = Image.frombytes('RGB', (W, H), buf).convert('RGBA')
        titles(im, t)
        tags(im, t)
        karaoke(im, t)
        buf = im.convert('RGB').tobytes()
    encp.stdin.write(buf)
    n += 1
encp.stdin.close()
encp.wait()
dec.wait()
print(OUT, n / FPS)
