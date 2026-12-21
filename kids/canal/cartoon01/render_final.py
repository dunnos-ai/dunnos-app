"""Cartoon 01 · "Sit, Camilo!" — toma de Seedance 2.5 + tarjeta de marca.

Uso: python3 render_final.py <toma.mp4> <fuente.ttf> <salida.mp4>
Deja el video y su audio tal cual (voces y SFX de la toma) y agrega 3 s de
tarjeta final (../endcard.py) que se abre en iris desde el último cuadro.
"""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import endcard  # noqa: E402
from PIL import Image  # noqa: E402

W, H, FPS = 1080, 1920, 30
src, FONT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
tmp = tempfile.mkdtemp()
last = os.path.join(tmp, 'last.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', src, '-vf', f'scale={W}:{H}', '-frames:v', '1', last], check=True)
last_img = Image.open(last).convert('RGBA')

card = os.path.join(tmp, 'card.mp4')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
                      '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', card], stdin=subprocess.PIPE)
n = int(endcard.CARD * FPS)
for i in range(n):
    t = i / FPS
    img = endcard.compose(t, 0.0, last_img, FONT)
    a = min(1.0, (endcard.CARD - t) / 0.35)
    if a < 1:
        img = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), img, max(0.0, a))
    p.stdin.write(img.convert('RGB').tobytes())
p.stdin.close()
p.wait()

subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', card, '-filter_complex',
                f'[0:v]scale={W}:{H},fps={FPS},setsar=1[v0];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];'
                f'[1:v]setsar=1[v1];[1:a]aresample=48000[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]',
                '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], check=True)
print(OUT, dur + endcard.CARD)
