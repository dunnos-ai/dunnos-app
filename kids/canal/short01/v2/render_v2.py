"""Short 01 v2 · "Stretch with Maddy" con Maddy DUNNO animada por IA.

Reusa ../render_short.py (intro en el cuarto, final en la ciudad, textos,
transiciones, tarjeta de marca y la misma canción). Cambian los tramos 4-26 s:
ahí van los 3 clips de Seedance 2.5 hechos desde los frames clave DUNNO.

  4-12 s  clip_jugueteria.mp4  (Stretch up high!)
 12-20 s  clip_parque.mp4      (Touch your toes!)
 20-26 s  clip_ciudad.mp4      (Wiggle your nose! / Hooray!)

Uso: python3 render_v2.py <fuente.ttf> <salida.mp4>
Los clips se decodifican a JPG en ./_frames (no se versionan).
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import render_short as rs  # noqa: E402  (lee FONT y OUT de sys.argv)
from PIL import Image  # noqa: E402

CLIPS = [(4.0, 12.0, 'jugueteria'), (12.0, 20.0, 'parque'), (20.0, 26.0, 'ciudad')]
FR = os.path.join(HERE, '_frames')


def extract():
    for _, _, n in CLIPS:
        d = os.path.join(FR, n)
        if os.path.isdir(d) and os.listdir(d):
            continue
        os.makedirs(d, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/clip_{n}.mp4', '-vf',
                        f'scale={rs.W}:{rs.H}:force_original_aspect_ratio=increase,crop={rs.W}:{rs.H},fps={rs.FPS}',
                        '-q:v', '2', f'{d}/%04d.jpg'], check=True)


def clip_frame(n, lt):
    d = os.path.join(FR, n)
    count = len(os.listdir(d))
    i = min(count, max(1, int(lt * rs.FPS) + 1))
    return Image.open(f'{d}/{i:04d}.jpg').convert('RGBA')


_orig = rs.scene


def scene(t):
    for a, b, n in CLIPS:
        if a <= t < b:
            c = clip_frame(n, t - a)
            beat = abs(rs.math.sin(rs.math.pi * t / rs.BEAT))
            if n == 'jugueteria':
                rs.pill(c, 'Stretch up high!', 210, 118, rs.NAVY, rs.LIME, rs.pop(t, 4.1) * (1 + 0.05 * beat))
                rs.pill(c, 'Up! Up! Up!', 1820, 90, rs.NAVY, rs.YELLOW, rs.pop(t, 4.5) * (1 + 0.08 * beat))
                if t >= 8:
                    rs.pill(c, 'Again!', 380, 80, rs.WHITE, rs.PINK, rs.pop(t, 8.0), rot=-6)
            elif n == 'parque':
                rs.pill(c, 'Touch your toes!', 210, 118, rs.NAVY, rs.PINK, rs.pop(t, 12.1) * (1 + 0.05 * beat))
                rs.pill(c, 'Down, down, down!', 1820, 80, rs.NAVY, rs.WHITE, rs.pop(t, 13.0))
            else:
                wig = rs.math.sin(2 * rs.math.pi * (t - 20) / rs.BEAT)
                rs.pill(c, 'Wiggle your nose!', 200, 116, rs.NAVY, rs.PINK, rs.pop(t, 20.3), rot=4 * wig)
                if t > 24:
                    rs.sparkles(c, t, 24.0, 22, 3)
                    rs.pill(c, 'Hooray!', 1750, 120, rs.NAVY, rs.YELLOW, rs.pop(t, 24.2), rot=-5)
            return c
    return _orig(t)


rs.scene = scene
# frame() salta el corte de índice 2 (en v1 era el mismo parque). Aquí 20 s sí cambia de lugar.
rs.CUTS[:] = [4.0, 12.0, 999.0, 20.0, 26.0]
rs.RING = [rs.LIME, rs.PINK, rs.YELLOW, rs.GREEN, rs.LIME]

if __name__ == '__main__':
    extract()
    from multiprocessing import Pool
    only = os.environ.get('FRAMES')
    if only:
        for i in map(int, only.split(',')):
            Image.frombytes('RGB', (rs.W, rs.H), rs.frame(i)).save(f'{rs.OUT}_{i:04d}.png')
        sys.exit(0)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{rs.W}x{rs.H}', '-r', str(rs.FPS), '-i', '-',
           '-i', f'{rs.HERE}/cancion_stretch_with_maddy.mp3', '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(rs.FPS),
           '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', f'{rs.DUR:.2f}', '-movflags', '+faststart', rs.OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for buf in pool.imap(rs.frame, range(int(rs.DUR * rs.FPS)), chunksize=4):
            p.stdin.write(buf)
    p.stdin.close()
    sys.exit(p.wait())
