"""Video largo 01 · "Meet the Rescue Pups!" — los 6 cartoons de perritos rescatados.

Uso: python3 render_largo.py <fuente.ttf> <salida.mp4>

Formato YouTube largo 16:9 (1920×1080, 30 fps, H.264 + AAC). Cada corto 9:16 va al
centro sobre su propio cuadro difuminado, con paneles laterales: título y palabra en
inglés. Estructura:
  intro (teaser "We Are Dunnos Kids" sin su tarjeta) →
  6 × [tarjeta "Meet <perrito>!" con "Rescue friends, we love you! Woof!" + corto] →
  cierre con los 6 perritos (coro final) + tarjeta de marca (../endcard.py).
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CANAL = os.path.join(HERE, '..')
sys.path.insert(0, CANAL)
import endcard  # noqa: E402

FONT, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1920, 1080, 30
FW = 608                      # ancho del corto 9:16 a 1080 de alto
NAVY, LIME, PINK, YELLOW, WHITE, RED = endcard.NAVY, endcard.LIME, endcard.PINK, endcard.YELLOW, endcard.WHITE, endcard.RED
SONG = f'{CANAL}/teaser/cancion_we_are_dunnos_kids.mp3'
TEASER, TEASER_END = f'{CANAL}/teaser/teaser_we_are_dunnos_kids.mp4', 30.5
CARD_T, CARD_SONG = 4.0, 42.4        # "Rescue friends, we love you! (Woof!)"
OUTRO_T, OUTRO_SONG = 9.0, 47.3      # coro final

PUPS = [
    dict(n=1, clip='cartoon01/toma2.mp4', dog='camilo', name='Camilo', who='Maddy & Camilo', title='Sit, Camilo!', words=['Sit!'], kind='Rescued poodle'),
    dict(n=2, clip='cartoon02/toma1.mp4', dog='clementina', name='Clementina', who='Pia & Clementina', title='Fetch, Clementina!', words=['Fetch!', 'The ball!'], kind='Rescued chihuahua'),
    dict(n=3, clip='cartoon03/toma1.mp4', dog='lola', name='Lola', who='Lulú & Lola', title='Spin, Lola!', words=['Dance!', 'Spin!', 'Jump!'], kind='Rescued toy poodle'),
    dict(n=4, clip='cartoon04/toma1.mp4', dog='mago', name='Mago', who='Lorry & Mago', title='Abracadabra, Mago!', words=['Abracadabra!', "Where's Mago?"], kind='Rescued black poodle'),
    dict(n=5, clip='cartoon05/toma1.mp4', dog='ramoncito', name='Ramoncito', who='Abuelo Gus & Ramoncito', title='Brrr, Ramoncito!', words=['Cold', 'Warm'], kind='Rescued chihuahua'),
    dict(n=6, clip='cartoon06/toma1.mp4', dog='rosendo', name='Rosendo', who='Abuela Bea & Rosendo', title='Cookie, Rosendo!', words=['One, two, three!'], kind='Rescued poodle'),
]

tmp = tempfile.mkdtemp()


def f(size):
    return ImageFont.truetype(FONT, size)


def run(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


def frame_at(src, t, path):
    run('-ss', str(t), '-i', src, '-frames:v', '1', path)
    return Image.open(path).convert('RGB')


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def outlined(d, xy, text, font, fill=WHITE, stroke=NAVY, sw=6, anchor='mm'):
    d.text(xy, text, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def pill(d, cx, cy, text, font, bg=LIME, fg=NAVY, padx=34, pady=16, maxw=560):
    while d.textlength(text, font=font) + 2 * padx > maxw and font.size > 30:
        font = f(font.size - 4)
    tw = d.textlength(text, font=font)
    box = (cx - tw / 2 - padx, cy - font.size / 2 - pady, cx + tw / 2 + padx, cy + font.size / 2 + pady + 6)
    d.rounded_rectangle(box, radius=(box[3] - box[1]) / 2, fill=bg, outline=NAVY, width=5)
    d.text((cx, cy + 4), text, font=font, fill=fg, anchor='mm')


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def side_panels(p):
    """Capa RGBA transparente con los paneles laterales de un corto."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lx, rx = (W - FW) // 4, W - (W - FW) // 4
    for cx in (lx, rx):
        d.rounded_rectangle((cx - 290, 150, cx + 290, H - 150), radius=48, fill=NAVY + (205,))
    # izquierda: número, título y quién sale
    d.ellipse((lx - 56, 205, lx + 56, 317), fill=YELLOW, outline=WHITE, width=6)
    d.text((lx, 266), str(p['n']), font=f(76), fill=NAVY, anchor='mm')
    tf = f(84)
    lines = wrap(d, p['title'], tf, 520)
    while len(lines) > 3 or any(d.textlength(l, font=tf) > 520 for l in lines):
        tf = f(tf.size - 6)
        lines = wrap(d, p['title'], tf, 520)
    y0 = 520 - (len(lines) - 1) * tf.size * 0.55
    for i, l in enumerate(lines):
        outlined(d, (lx, y0 + i * tf.size * 1.1), l, tf, fill=WHITE, stroke=NAVY, sw=0)
    pill(d, lx, 800, p['who'], f(40), bg=WHITE, maxw=540)
    # derecha: palabras en inglés
    d.text((rx, 250), "Let's say it!", font=f(52), fill=YELLOW, anchor='mm')
    n = len(p['words'])
    gap = 150
    ys = [540 + (i - (n - 1) / 2) * gap for i in range(n)]
    for y, w in zip(ys, p['words']):
        pill(d, rx, y, w, f(64))
    d.text((rx, H - 220), 'Rescued pup', font=f(44), fill=PINK, anchor='mm')
    return im


def pillarbox(src, panels_png, out, ss=None, to=None, afade_out=None):
    """Corto 9:16 al centro, fondo difuminado y paneles; audio normalizado a 48 kHz estéreo."""
    pre = (['-ss', str(ss)] if ss is not None else []) + (['-to', str(to)] if to is not None else [])
    af = 'aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11'
    if afade_out:
        af += f',afade=t=out:st={afade_out[0]}:d={afade_out[1]}'
    inputs = [*pre, '-i', src]
    fc = (f'[0:v]fps={FPS},split[a][b];'
          f'[a]scale={W}:-2,crop={W}:{H},boxblur=30:3,eq=brightness=-0.08:saturation=1.15[bg];'
          f'[b]scale={FW}:{H},setsar=1[fg];[bg][fg]overlay=({W}-{FW})/2:0[v0]')
    if panels_png:
        inputs += ['-i', panels_png]
        fc += ';[v0][1:v]overlay=0:0[v]'
    else:
        fc += ';[v0]null[v]'
    fc += f';[0:a]{af}[a]'
    run(*inputs, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-r', str(FPS),
        '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', out)


def frames_to_mp4(frames, n, out, audio_ss, audio_t, fade_in=0.15, fade_out=0.4):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-ss', str(audio_ss), '-t', str(audio_t), '-i', SONG,
                          '-filter_complex', f'[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.5,'
                          f'afade=t=in:d={fade_in},afade=t=out:st={audio_t - fade_out}:d={fade_out}[a]',
                          '-map', '0:v', '-map', '[a]', '-shortest',
                          '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frames(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg falló: ' + out)


def back_out(x):
    return endcard._back_out(x)


def title_card(p, out):
    """Tarjeta "Meet <perrito>!" de CARD_T s con el perrito rescatado."""
    base = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(base)
    for (x, y, r, c) in [(120, 140, 26, YELLOW), (1800, 120, 30, PINK), (1700, 930, 22, LIME), (240, 960, 18, RED),
                         (980, 70, 14, LIME), (1500, 520, 12, YELLOW), (90, 560, 14, PINK), (1860, 640, 16, YELLOW)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    dog = Image.open(f'{CANAL}/img/gen/{p["dog"]}.jpg').convert('RGB')
    dog = cover(dog, 470, 760)
    mask = Image.new('L', dog.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *dog.size), radius=46, fill=255)
    card = Image.new('RGBA', (dog.width + 24, dog.height + 24), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, *card.size), radius=56, fill=WHITE)
    card.paste(dog, (12, 12), mask)
    text = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(text)
    tx = 1210
    td.text((tx, 300), 'Meet', font=f(86), fill=YELLOW, anchor='mm')
    nf = f(190)
    while td.textlength(p['name'] + '!', font=nf) > 900:
        nf = f(nf.size - 8)
    td.text((tx, 480), p['name'] + '!', font=nf, fill=WHITE, anchor='mm')
    pill(td, tx, 700, p['kind'], f(56), bg=LIME, maxw=880)
    td.text((tx, 830), 'Every pup deserves a home', font=f(46), fill=PINK, anchor='mm')

    def frame(t):
        im = base.copy().convert('RGBA')
        s = back_out(t / 0.45)
        c = card.resize((max(1, int(card.width * s)), max(1, int(card.height * s))), Image.LANCZOS) if s > 0.02 else None
        if c:
            im.alpha_composite(c, (int(520 - c.width / 2), int(H / 2 - c.height / 2)))
        a = max(0.0, min(1.0, (t - 0.15) / 0.3))
        dx = int((1 - a) * 80)
        tl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        tl.alpha_composite(text, (dx, 0))
        if a < 1:
            tl.putalpha(tl.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(tl)
        fo = min(1.0, (CARD_T - t) / 0.25)
        if fo < 1:
            im = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), im, max(0.0, fo))
        return im

    frames_to_mp4(frame, int(CARD_T * FPS), out, CARD_SONG, CARD_T)


def outro(out):
    """Los 6 perritos con su abrazo final + tarjeta de marca, sobre el coro final."""
    shots = []
    for i, p in enumerate(PUPS):
        dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{CANAL}/{p["clip"]}']))
        shots.append(frame_at(f'{CANAL}/{p["clip"]}', dur - 0.6, f'{tmp}/end{i}.png'))
    tw, th, gap = 270, 480, 26
    x0 = (W - (6 * tw + 5 * gap)) // 2
    base = cover(shots[5], W, H).filter(ImageFilter.GaussianBlur(28))
    base = Image.blend(base, Image.new('RGB', (W, H), NAVY), 0.55).convert('RGBA')
    tiles = []
    for i, s in enumerate(shots):
        t = cover(s, tw, th)
        m = Image.new('L', (tw, th), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, tw, th), radius=30, fill=255)
        tile = Image.new('RGBA', (tw + 12, th + 12), (0, 0, 0, 0))
        ImageDraw.Draw(tile).rounded_rectangle((0, 0, tw + 12, th + 12), radius=36, fill=WHITE)
        tile.paste(t, (6, 6), m)
        td = ImageDraw.Draw(tile)
        pill(td, (tw + 12) // 2, th - 20, PUPS[i]['name'], f(38), bg=LIME, padx=20, pady=8, maxw=tw)
        tiles.append(tile)
    head = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head)
    outlined(hd, (W // 2, 150), 'Rescue friends, we love you!', f(96), fill=WHITE, sw=0)
    hd.text((W // 2, H - 110), 'Every pup deserves a home', font=f(60), fill=YELLOW, anchor='mm')

    last_img = Image.open(f'{tmp}/end5.png').convert('RGBA').resize((1080, 1920))
    T_OUT = OUTRO_T + endcard.CARD

    def frame(t):
        im = base.copy()
        for i, tile in enumerate(tiles):
            s = back_out((t - 0.2 - i * 0.18) / 0.5)
            if s > 0.02:
                c = tile.resize((max(1, int(tile.width * s)), max(1, int(tile.height * s))), Image.LANCZOS)
                cx = x0 + i * (tw + gap) + tw // 2
                im.alpha_composite(c, (int(cx - c.width / 2), int(H / 2 + 20 - c.height / 2)))
        a = max(0.0, min(1.0, (t - 1.3) / 0.4))
        if a > 0:
            h2 = head.copy()
            h2.putalpha(h2.getchannel('A').point(lambda v: int(v * a)))
            im.alpha_composite(h2)
        if t >= OUTRO_T:
            lt = t - OUTRO_T
            ec = endcard.compose(lt, 0.0, last_img, FONT).convert('RGB')
            bg = cover(ec, W, H).filter(ImageFilter.GaussianBlur(30))
            im = bg.convert('RGBA')
            im.paste(ec.resize((FW, H), Image.LANCZOS), ((W - FW) // 2, 0))
            fo = min(1.0, (endcard.CARD - lt) / 0.35)
            if fo < 1:
                im = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), im, max(0.0, fo))
        return im

    frames_to_mp4(frame, int(T_OUT * FPS), out, OUTRO_SONG, T_OUT, fade_out=1.2)


segs = []
print('intro')
pillarbox(TEASER, None, f'{tmp}/s00.mp4', to=TEASER_END, afade_out=(TEASER_END - 0.6, 0.6))
segs.append(f'{tmp}/s00.mp4')
for p in PUPS:
    print('perrito', p['name'])
    title_card(p, f'{tmp}/c{p["n"]}.mp4')
    side_panels(p).save(f'{tmp}/panel{p["n"]}.png')
    pillarbox(f'{CANAL}/{p["clip"]}', f'{tmp}/panel{p["n"]}.png', f'{tmp}/v{p["n"]}.mp4')
    segs += [f'{tmp}/c{p["n"]}.mp4', f'{tmp}/v{p["n"]}.mp4']
print('cierre')
outro(f'{tmp}/s99.mp4')
segs.append(f'{tmp}/s99.mp4')

ins, fc = [], ''
for i, s in enumerate(segs):
    ins += ['-i', s]
    fc += f'[{i}:v]setsar=1,fps={FPS}[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];'
fc += ''.join(f'[v{i}][a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=1:a=1[v][a]'
run(*ins, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT)
print(OUT)
