#!/usr/bin/env python3
"""Arma el reel "Brasas" (Inglés Individual / Dunnos AI).

Uso:  python3 guiones/video/build_reel.py
Salida: guiones/video/reel-brasas.mp4 (1080x1920, 30 fps)

Para cambiar textos o tiempos, edita SUBS y SCENES abajo y vuelve a correrlo.
"""
import math
import os
import random
import subprocess

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # guiones/
IMG = os.path.join(ROOT, "imagenes")
AUD = os.path.join(ROOT, "audio")
FONTS = os.path.join(HERE, "fonts")
OUT = os.path.join(HERE, "reel-brasas.mp4")
TMP = os.path.join(HERE, "_tmp")
os.makedirs(TMP, exist_ok=True)

W, H, FPS = 1080, 1920, 30
ORANGE = (252, 101, 46)
CREAM = (244, 227, 181)

# ---------------------------------------------------------------- audio
GAP = 0.4
PARTS = [
    os.path.join(AUD, "voz-parte1-toma1.mp3"),  # escenas 1-9
    os.path.join(AUD, "voz-parte2-toma1.mp3"),  # escena 10
    os.path.join(AUD, "voz-parte3-toma1.mp3"),  # escenas 11-12
]


def dur(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path]).decode())


D = [dur(p) for p in PARTS]
OFF = [0.0, D[0] + GAP, D[0] + GAP + D[1] + GAP]
TAIL = 2.2
TOTAL = OFF[2] + D[2] + TAIL

# ---------------------------------------------------------------- escenas
# (imagen, inicio, fin) en segundos globales
P2, P3 = OFF[1], OFF[2]
SCENES = [
    ("escena-01-ilustrada.png", 0.0, 4.10),
    ("escena-02.png", 4.10, 6.20),
    ("escena-03.png", 6.20, 11.25),
    ("escena-04.png", 11.25, 14.10),
    ("escena-05.png", 14.10, 20.10),
    ("escena-06.png", 20.10, 28.10),
    ("escena-07.png", 28.10, 34.50),
    ("escena-08.png", 34.50, 39.78),
    ("escena-09.png", 39.78, P2),
    ("escena-10.png", P2, P3),
    ("escena-11.png", P3, P3 + 9.80),
    ("escena-12.png", P3 + 9.80, TOTAL),
]

# ---------------------------------------------------------------- subtítulos
# (parte, texto, inicio, fin, es_palabra_clave) con tiempos locales de cada parte
SUBS = [
    (0, "Saca una brasa", 0.00, 0.88), (0, "encendida", 0.92, 1.46),
    (0, "de la fogata…", 1.48, 2.82), (0, "y déjala", 2.84, 3.33),
    (0, "SOLA", 3.36, 4.10, 1),
    (0, "En minutos,", 4.24, 5.08), (0, "SE APAGA", 5.12, 6.20, 1),
    (0, "No es que la brasa", 6.32, 7.12), (0, "sea mala:", 7.16, 8.20),
    (0, "es que el fuego", 8.24, 8.92), (0, "se mantiene vivo", 8.96, 9.96),
    (0, "ENTRE BRASAS", 10.00, 11.25, 1),
    (0, "Con el", 11.36, 11.64), (0, "INGLÉS", 11.68, 12.10, 1),
    (0, "pasa exactamente", 12.12, 13.30), (0, "lo mismo.", 13.32, 14.10),
    (0, "Estudias solo,", 14.32, 15.48), (0, "con tu app", 15.52, 16.10),
    (0, "y tu libro…", 16.12, 17.22), (0, "y a las pocas", 17.23, 17.80),
    (0, "semanas,", 17.84, 18.58), (0, "LA CHISPA SE VA", 18.60, 20.10, 1),
    (0, "Un estudio siguió", 20.24, 21.18), (0, "a casi cinco mil", 21.20, 22.30),
    (0, "personas", 22.40, 22.84), (0, "durante veinte años:", 22.88, 24.68),
    (0, "el ánimo", 24.72, 25.32), (0, "SE CONTAGIA", 25.36, 26.06, 1),
    (0, "entre amigos,", 26.08, 27.08), (0, "como el fuego.", 27.12, 28.10),
    (0, "Si te rodeas", 28.32, 28.92), (0, "de gente que dice", 28.96, 29.90),
    (0, "“yo no sirvo", 30.24, 31.00), (0, "para el inglés”,", 31.04, 32.20),
    (0, "TE ROBA LAS GANAS", 32.24, 33.24, 1), (0, "sin que lo notes.", 33.28, 34.50),
    (0, "Pero júntate", 34.64, 35.32), (0, "con gente que ya habla,", 35.36, 36.90),
    (0, "que practica,", 36.92, 37.94), (0, "que se equivoca", 37.96, 38.66),
    (0, "EN VOZ ALTA…", 38.68, 39.78, 1),
    (0, "y su fuego", 39.80, 40.44), (0, "no te quema:", 40.64, 41.70),
    (0, "TE ENCIENDE", 41.72, D[0] + GAP, 1),
    (1, "Lo veo cada semana:", 0.00, 1.80), (1, "alguien llega", 1.84, 2.52),
    (1, "sin atreverse", 2.56, 3.22), (1, "a decir ni una frase…", 3.24, 5.22),
    (1, "y unas semanas después,", 5.24, 6.66), (1, "practicando", 6.68, 7.24),
    (1, "CON SU GRUPO", 7.28, 8.28, 1), (1, "ya está contando", 8.32, 9.24),
    (1, "su día", 9.28, 9.62), (1, "EN INGLÉS", 9.64, D[1] + GAP, 1),
    (2, "Por eso", 0.00, 0.52), (2, "Inglés Individual", 0.56, 1.64),
    (2, "NO ES CLASE:", 1.68, 2.86, 1), (2, "es práctica", 2.88, 3.86),
    (2, "y entrenamiento,", 3.92, 5.16), (2, "en grupos de", 5.20, 5.80),
    (2, "MÁXIMO 6", 5.84, 7.12, 1), (2, "A tu ritmo…", 7.20, 8.36),
    (2, "pero", 8.40, 8.62), (2, "NUNCA SOLO", 8.64, 9.80, 1),
    (2, "Comenta", 9.92, 10.38),
    (2, "y te mando cómo empezar.", 10.98, 12.80),
]
CTA_START = OFF[2] + 10.40  # aparece "FUEGO" grande + tarjeta


def ts(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(path):
    # Colores ASS en &HAABBGGRR
    navy, cream, orange = "&H005E2F0B", "&H00B5E3F4", "&H002E65FC"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DM Sans,74,{cream},{cream},&H00180B06,&H96180B06,-1,0,0,0,100,100,0,0,1,0,5,8,80,80,330,1
Style: Key,Syne ExtraBold,82,{navy},{navy},{cream},&H00000000,0,0,0,0,100,100,1,0,3,20,0,8,80,80,330,1
Style: Cta,Syne ExtraBold,230,{orange},{orange},{cream},&H00180B06,0,0,0,0,100,100,4,0,1,6,10,8,40,40,520,1
Style: Card,DM Sans,46,{navy},{navy},{cream},&H00000000,-1,0,0,0,100,100,0,0,3,34,0,2,80,80,250,1
Style: Brand,DM Sans,36,{cream},{cream},&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,0,0,2,80,80,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for s in SUBS:
        part, text, a, b = s[:4]
        key = len(s) > 4 and s[4]
        a, b = OFF[part] + a, OFF[part] + b
        style = "Key" if key else "Sub"
        pop = r"{\fad(60,0)\t(0,120,\fscx104\fscy104)\t(120,220,\fscx100\fscy100)}" if key else r"{\fad(60,0)}"
        lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},{style},,0,0,0,,{pop}{text}")
    end = TOTAL
    lines.append(f"Dialogue: 1,{ts(CTA_START)},{ts(end)},Cta,,0,0,0,,"
                 r"{\fad(200,0)\t(0,250,\fscx108\fscy108)\t(250,450,\fscx100\fscy100)}FUEGO")
    lines.append(f"Dialogue: 1,{ts(CTA_START + 0.6)},{ts(end)},Card,,0,0,0,,"
                 r"{\fad(250,0)}{\fs40\b0}Comentario nuevo\N{\fs76\b1}FUEGO")
    lines.append(f"Dialogue: 1,{ts(CTA_START + 0.9)},{ts(end)},Brand,,0,0,0,,"
                 r"{\fad(300,0)}DUNNOS AI  ·  INGLÉS INDIVIDUAL")
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(lines) + "\n")


# ---------------------------------------------------------------- chispas
class Sparks:
    def __init__(self, n=46, seed=7):
        r = random.Random(seed)
        self.p = []
        for _ in range(n):
            self.p.append(dict(
                x=r.uniform(0, W), y=r.uniform(0, H), v=r.uniform(40, 150),
                amp=r.uniform(8, 40), f=r.uniform(0.3, 1.1), ph=r.uniform(0, 6.28),
                size=r.choice([3, 4, 5, 6, 8]), flick=r.uniform(2, 6),
                col=ORANGE if r.random() < 0.75 else CREAM))

    def draw(self, t, strength):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d, g = ImageDraw.Draw(layer), ImageDraw.Draw(glow)
        for q in self.p:
            y = (q["y"] - q["v"] * t) % (H + 80) - 40
            x = q["x"] + math.sin(t * q["f"] + q["ph"]) * q["amp"]
            fade = min(1.0, max(0.0, y / (H * 0.55)))  # se apagan al subir
            a = (0.55 + 0.45 * math.sin(t * q["flick"] + q["ph"])) * fade * strength
            if a <= 0.02:
                continue
            s = q["size"]
            c = q["col"]
            g.ellipse((x - s * 3, y - s * 3, x + s * 3, y + s * 3), fill=c + (int(70 * a),))
            d.ellipse((x - s / 2, y - s / 2, x + s / 2, y + s / 2), fill=c + (int(255 * a),))
        glow = glow.filter(ImageFilter.GaussianBlur(6))
        return Image.alpha_composite(glow, layer)


# chispas por escena (0 = ninguna); las escenas tristes llevan pocas
SPARK_STRENGTH = [1.0, 0.25, 1.0, 0.8, 0.3, 0.6, 0.2, 0.9, 1.0, 0.8, 1.0, 0.7]


def main():
    ass = os.path.join(TMP, "subs.ass")
    write_ass(ass)

    # audio: partes con silencio entre ellas + cola
    wav = os.path.join(TMP, "voz.wav")
    fc = (f"[0:a]apad=pad_dur={GAP}[a0];[1:a]apad=pad_dur={GAP}[a1];"
          f"[2:a]apad=pad_dur={TAIL}[a2];[a0][a1][a2]concat=n=3:v=0:a=1,"
          f"aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", PARTS[0], "-i", PARTS[1],
                    "-i", PARTS[2], "-filter_complex", fc, "-map", "[out]",
                    "-t", f"{TOTAL:.3f}", wav], check=True)

    enc = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", wav,
        "-vf", f"ass={ass}:fontsdir={FONTS}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT,
    ], stdin=subprocess.PIPE)

    sparks = Sparks()
    nframes = int(round(TOTAL * FPS))
    cache = {}
    for i in range(nframes):
        t = i / FPS
        k = next(j for j, (_, a, b) in enumerate(SCENES) if t < b or j == len(SCENES) - 1)
        name, a, b = SCENES[k]
        if k not in cache:
            cache.clear()
            cache[k] = Image.open(os.path.join(IMG, name)).convert("RGB").resize(
                (W * 2, H * 2), Image.LANCZOS)
        src = cache[k]
        # empuje lento: 1.00 -> 1.06, con leve deriva alternada
        p = (t - a) / max(0.01, b - a)
        p = p * p * (3 - 2 * p)
        z = 1.0 + 0.06 * p
        cw, ch = W * 2 / z, H * 2 / z
        drift = (1 if k % 2 else -1) * 30 * p
        cx, cy = W + drift, H - (20 if k == 9 else 0) * p * 4
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        frame = src.resize((W, H), Image.BILINEAR, box=box).convert("RGBA")
        # entrada de cada escena: 4 frames de fundido desde negro azul
        if t - a < 4 / FPS and k > 0:
            dark = Image.new("RGBA", (W, H), (6, 24, 47, int(255 * (1 - (t - a) * FPS / 4))))
            frame = Image.alpha_composite(frame, dark)
        st = SPARK_STRENGTH[k]
        if st > 0:
            frame = Image.alpha_composite(frame, sparks.draw(t, st))
        enc.stdin.write(frame.convert("RGB").tobytes())
        if i % 300 == 0:
            print(f"frame {i}/{nframes}", flush=True)
    enc.stdin.close()
    enc.wait()
    print("listo:", OUT, f"{TOTAL:.1f}s")


if __name__ == "__main__":
    main()
