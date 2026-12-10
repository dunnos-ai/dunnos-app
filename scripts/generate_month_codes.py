#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera los códigos de oficina del mes actual para DUNNOS AI y produce:
  - Un Excel con todas las oficinas y sus códigos.
  - Un PDF individual branded por oficina (DUNNOS AI / Inglés Individual®).
  - Un ZIP con todos los PDFs.

Lee la lista de oficinas de admin.html y la palabra secreta de index.html,
así que se mantiene sincronizado con la app automáticamente.

Uso:  python3 scripts/generate_month_codes.py [carpeta_salida]
Imprime al final las rutas y el sha256 de los dos archivos a adjuntar.
"""
import os, re, json, sys, hashlib, zipfile, datetime

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT  = sys.argv[1] if len(sys.argv) > 1 else "/tmp/dunnos_codes"
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, "pdfs"), exist_ok=True)

MESES = ['', 'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio',
         'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']

# ── Leer oficinas y palabra secreta desde el código de la app ──────────────
admin = open(os.path.join(REPO, "admin.html"), encoding="utf-8").read()
m = re.search(r'const OFFICES\s*=\s*\[(.*?)\];', admin, re.S)
OFFICES = [{"id": i, "name": n} for i, n in
           re.findall(r"\{id:\s*'([^']+)'\s*,\s*name:\s*'([^']+)'\s*\}", m.group(1))]

index = open(os.path.join(REPO, "index.html"), encoding="utf-8").read()
WORD = re.search(r"DUNNO_WORD\s*=\s*'([^']+)'", index).group(1)

# ── Mismo algoritmo que admin.html (hash 32-bit con signo) ─────────────────
def compute_secret(word, month, year):
    acc = 0
    for ch in (word.lower() + str(month) + str(year)):
        acc = (acc << 5) - acc + ord(ch)
        acc &= 0xFFFFFFFF
        if acc & 0x80000000:
            acc -= 0x100000000
    chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    return chars[abs(acc) % len(chars)] + chars[abs(acc >> 5) % len(chars)]

now = datetime.date.today()
month, year = now.month, now.year
MM, YY = f"{month:02d}", str(year)[-2:]
secret = compute_secret(WORD, month, year)
mes = MESES[month]
rows = [{"oficina": o["name"], "id": o["id"],
         "codigo": f"DUNNO-{o['id']}-{MM}{YY}-{secret}"} for o in OFFICES]

# ── Excel ──────────────────────────────────────────────────────────────────
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
wb = openpyxl.Workbook(); ws = wb.active; ws.title = f"{mes} {year}"
ws.merge_cells('A1:B1')
ws['A1'] = f"Códigos de Oficina · DUNNOS AI — {mes} {year}"
ws['A1'].font = Font(bold=True, size=14, color="FFFFFF")
ws['A1'].fill = PatternFill("solid", fgColor="0D0D0D")
ws['A1'].alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 26
ws['A2'], ws['B2'] = "Oficina", "Código del mes"
for c in ('A2', 'B2'):
    ws[c].font = Font(bold=True, color="FFFFFF")
    ws[c].fill = PatternFill("solid", fgColor="072A77")
    ws[c].alignment = Alignment(horizontal="center")
thin = Side(style="thin", color="DDDDDD")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
for i, r in enumerate(rows, start=3):
    ws.cell(i, 1, r["oficina"]).border = border
    cc = ws.cell(i, 2, r["codigo"]); cc.border = border; cc.font = Font(name="Consolas", bold=True)
ws.column_dimensions['A'].width = 26; ws.column_dimensions['B'].width = 26
xlsx = os.path.join(OUT, f"Codigos oficina - {mes} {year}.xlsx")
wb.save(xlsx)

# ── PDFs branded por oficina ───────────────────────────────────────────────
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
W, H = A4
BLACK = HexColor('#0D0D0D'); GREEN = HexColor('#00C200')
LIME = HexColor('#00FF01'); GRAY = HexColor('#9A9A9A')
LOGO = os.path.join(REPO, "icons", "icon-192.png")

def center(c, text, y, font, size, color):
    c.setFont(font, size); c.setFillColor(color); c.drawCentredString(W/2, y, text)

pdf_paths = []
for r in rows:
    office, code = r["oficina"], r["codigo"]
    safe = ''.join(ch if ch.isalnum() else '_' for ch in office)
    pp = os.path.join(OUT, "pdfs", f"{safe}.pdf")
    c = canvas.Canvas(pp, pagesize=A4)
    c.setStrokeColor(BLACK); c.setLineWidth(3)
    c.roundRect(22*mm, 22*mm, W-44*mm, H-44*mm, 14*mm, stroke=1, fill=0)
    try: c.drawImage(LOGO, (W-20*mm)/2, H-62*mm, 20*mm, 20*mm, mask='auto')
    except Exception: pass
    dw = stringWidth('DUNNOS', 'Helvetica-Bold', 32)
    aw = stringWidth(' AI', 'Helvetica-Bold', 32)
    x0 = (W-(dw+aw))/2; y = H-78*mm
    c.setFont('Helvetica-Bold', 32)
    c.setFillColor(BLACK); c.drawString(x0, y, 'DUNNOS')
    c.setFillColor(GREEN); c.drawString(x0+dw, y, ' AI')
    center(c, 'INGLÉS INDIVIDUAL®', y-8*mm, 'Helvetica', 11, GRAY)
    center(c, 'OFICINA', H-112*mm, 'Helvetica', 9, GRAY)
    fs = 26
    while stringWidth(office, 'Helvetica-Bold', fs) > (W-70*mm) and fs > 12: fs -= 1
    center(c, office, H-124*mm, 'Helvetica-Bold', fs, BLACK)
    center(c, f'CÓDIGO DE ACCESO · {mes.upper()} {year}', H-150*mm, 'Helvetica', 9, GRAY)
    cs = 22
    cw = stringWidth(code, 'Courier-Bold', cs)
    pad = 10*mm; pw = cw+2*pad; ph = 18*mm; px = (W-pw)/2; py = H-178*mm
    c.setFillColor(BLACK); c.roundRect(px, py, pw, ph, 6*mm, stroke=0, fill=1)
    c.setFillColor(LIME); c.setFont('Courier-Bold', cs)
    c.drawCentredString(W/2, py+ph/2-cs*0.35, code)
    center(c, f'{mes} {year}', 52*mm, 'Helvetica-Bold', 13, BLACK)
    center(c, f'Válido únicamente durante {mes}. Formato DUNNO-[OFICINA]-MMYY-XX', 44*mm, 'Helvetica', 8, GRAY)
    c.showPage(); c.save()
    pdf_paths.append((office, pp))

# ── ZIP de PDFs ────────────────────────────────────────────────────────────
zip_path = os.path.join(OUT, f"PDFs_oficinas_{mes}{year}.zip")
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for office, pp in pdf_paths:
        nice = ''.join(ch for ch in office if ch not in '/\\:*?"<>|')
        z.write(pp, f"DUNNOS - {nice} - {mes} {year}.pdf")

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''): h.update(chunk)
    return h.hexdigest()

print(json.dumps({
    "mes": mes, "year": year, "secret": secret, "oficinas": len(rows),
    "xlsx": {"path": xlsx, "sha256": sha(xlsx)},
    "zip":  {"path": zip_path, "sha256": sha(zip_path)},
}, ensure_ascii=False, indent=2))
