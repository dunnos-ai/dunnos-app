#!/usr/bin/env python3
"""Reel Isaac Dunno · Chihuahua — composición 1080x1920.

Uso: build_reel.py <isaac_green (png o mp4)> <voz.mp3> <salida.mp4>
Isaac llega sobre verde croma; se recorta y se pone sobre las fotos reales
de las sedes (el letrero de Inglés Individual es el real de la foto).
"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
ISAAC_K = 1.15  # tamaño de Isaac respecto al corte original (+15 %)
HERE = os.path.dirname(os.path.abspath(__file__))
BG = os.path.join(HERE, "bg")
PL = os.path.join(HERE, "plates"); os.makedirs(PL, exist_ok=True)
SEG = os.path.join(HERE, "segs"); os.makedirs(SEG, exist_ok=True)
BOLD = os.path.join(HERE, "fonts/DMSans-Bold.ttf")
BLACK = os.path.join(HERE, "fonts/DMSans-Black.ttf")
NAVY, LIMA, WHITE = (7, 42, 119), (187, 240, 0), (255, 255, 255)

isaac_src, voice, out = sys.argv[1:4]
isaac_is_video = isaac_src.lower().endswith(".mp4")


def plate(name, lines, pad=(44, 26), radius=34, bg=NAVY + (235,)):
    """lines: [(texto, tamaño, color, fuente)] apilados y centrados."""
    fonts = [ImageFont.truetype(f, s) for _, s, _, f in lines]
    boxes = [fn.getbbox(t) for (t, *_), fn in zip(lines, fonts)]
    ws = [b[2] - b[0] for b in boxes]; hs = [b[3] - b[1] for b in boxes]
    gap = 10
    w = max(ws) + 2 * pad[0]; h = sum(hs) + gap * (len(lines) - 1) + 2 * pad[1]
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + w, 28 + h), radius, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius, fill=bg)
    y = 20 + pad[1]
    for (t, s, c, f), fn, b, tw, th in zip(lines, fonts, boxes, ws, hs):
        d.text((20 + (w - tw) / 2 - b[0], y - b[1]), t, font=fn, fill=c)
        y += th + gap
    p = os.path.join(PL, name + ".png"); im.save(p); return p, im.size


def shadow():
    im = Image.new("RGBA", (700, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((60, 40, 640, 120), fill=(0, 0, 0, 150))
    p = os.path.join(PL, "shadow.png"); im.filter(ImageFilter.GaussianBlur(22)).save(p); return p


P = {
    "sabias": plate("sabias", [("¿Sabías que…?", 66, WHITE, BOLD)]),
    "dos": plate("dos", [("solo 2", 150, LIMA, BLACK), ("de cada 100", 92, WHITE, BLACK)], pad=(60, 34)),
    "hablan": plate("hablan", [("hablan inglés en Chihuahua", 56, WHITE, BOLD)]),
    "aqui": plate("aqui", [("Aquí, en Chihuahua", 66, WHITE, BOLD)]),
    "sedes": plate("sedes", [("3", 190, LIMA, BLACK), ("SEDES", 96, WHITE, BLACK)], pad=(70, 30)),
    "habla": plate("habla", [("Habla inglés en", 62, WHITE, BOLD)]),
    "meses": plate("meses", [("3 MESES", 150, LIMA, BLACK)], pad=(60, 30)),
    "fin": plate("fin", [("3 sedes", 110, LIMA, BLACK), ("en Chihuahua", 64, WHITE, BOLD)], pad=(56, 30)),
}
SHADOW = shadow()

# Segmentos alineados a la toma A (tiempos de palabra de ElevenLabs).
# (inicio, fin, foto, escala_isaac, ancla x [left/right], zoom +, [(placa, t_in, x, y)])
SEGS = [
    (0.00, 4.45, "0495.jpg", 0.56, "right", 0.06,
     [("sabias", 0.25, "L", 60), ("dos", 1.15, "L", 165), ("hablan", 2.45, "L", 490)]),
    (4.45, 5.75, "1061.jpg", 0.54, "right", 0.05, [("aqui", 0.25, "L", 200)]),
    (5.75, 7.00, "8841.jpg", 0.54, "right", 0.05, []),
    (7.00, 8.22, "6701.jpg", 0.54, "right", 0.05, [("sedes", 0.40, "L", 230)]),
    (8.22, 10.85, "4291.jpg", 0.60, "left", 0.05, [("habla", 0.55, "R", 250), ("meses", 1.60, "R", 390)]),
    (10.85, 13.60, "1061.jpg", 0.50, "left", 0.08, [("fin", 0.70, "R", 1050)]),
]

segfiles = []
for i, (t0, t1, photo, s, anchor, zoom, plates) in enumerate(SEGS):
    dur = t1 - t0
    s = s * ISAAC_K
    iw, ih = int(W * s) // 2 * 2, int(H * s) // 2 * 2
    ix = W - iw + 70 if anchor == "right" else -70
    iy = H - ih + 10
    feet_y = iy + int(0.935 * ih)  # los zapatos llegan a ~93.5 % del cuadro
    inputs = ["-loop", "1", "-t", f"{dur:.3f}", "-i", os.path.join(BG, photo)]
    if isaac_is_video:
        inputs += ["-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", isaac_src]
    else:
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", isaac_src]
    inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", SHADOW]
    nfr = int(round(dur * FPS))
    fc = [
        f"[0]scale={W*2}:{H*2},zoompan=z='1+{zoom}*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1[bg]",
        f"[1]fps={FPS}{',tpad=stop_mode=clone:stop_duration=4' if isaac_is_video else ''},scale={iw}:{ih},chromakey=0x00FF00:0.18:0.08,despill=type=green[is]",
        f"[2]scale={int(700*ISAAC_K)}:{int(160*ISAAC_K)}[sh]",
        f"[bg][sh]overlay=x={ix + iw//2 - int(350*ISAAC_K)}:y={feet_y - int(85*ISAAC_K)}[b1]",
        f"[b1][is]overlay=x={ix}:y={iy}:shortest=1[v0]",
    ]
    last = "v0"
    for j, (name, tin, xa, y) in enumerate(plates):
        path, (pw, ph) = P[name]
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", path]
        k = 3 + j
        x = {"L": 50, "R": W - pw - 50, "C": (W - pw) // 2}[xa]
        # entrada: aparece con fade y sube 60 px con easing en 0.35 s
        fc.append(f"[{k}]format=rgba,fade=in:st={tin:.2f}:d=0.25:alpha=1[p{j}]")
        yexpr = f"{y}+60*max(0\\,1-(t-{tin:.2f})/0.35)^2"
        fc.append(f"[{last}][p{j}]overlay=x={x}:y='{yexpr}':enable='gte(t,{tin:.2f})'[v{j+1}]")
        last = f"v{j+1}"
    # fundido corto a negro en el último segmento
    if i == len(SEGS) - 1:
        fc.append(f"[{last}]fade=out:st={dur-0.45:.2f}:d=0.45[vend]"); last = "vend"
    seg = os.path.join(SEG, f"seg{i}.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", f"[{last}]",
           "-t", f"{dur:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", seg]
    subprocess.run(cmd, check=True)
    segfiles.append(seg)

lst = os.path.join(SEG, "list.txt")
open(lst, "w").write("".join(f"file '{f}'\n" for f in segfiles))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", voice,
                "-filter_complex", "[1:a]apad[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", out], check=True)
print("ok", out)
