"""Gera uma página de compartilhamento por espetáculo (e/<id>.html) com a foto dele.

O WhatsApp (e Facebook, Telegram...) monta a prévia do link lendo as tags og:* da página.
Como o site é uma página só, cada espetáculo ganha uma página pequena com título, resumo e
foto próprios, que leva a pessoa direto ao detalhe do espetáculo no site.

Uso: python3 tools/gerar_compartilhar.py   (rode de novo sempre que mudar espetaculos.csv ou as fotos)
"""
import csv, datetime as dt, html, json, os, re

from PIL import Image, ImageOps

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(RAIZ, 'data/config.json'), encoding='utf-8'))
SITE = CFG.get('siteUrl', 'https://samubhz.github.io/campanha-popularizacao-2027/')
DIA = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']
e = lambda s: html.escape(str(s or ''), quote=True)

teatros = {t['id']: t for t in csv.DictReader(open(os.path.join(RAIZ, 'data/teatros.csv'), encoding='utf-8'))}
shows = list(csv.DictReader(open(os.path.join(RAIZ, 'data/espetaculos.csv'), encoding='utf-8')))
saida = os.path.join(RAIZ, 'e'); os.makedirs(os.path.join(saida, 'img'), exist_ok=True)


def imagem(s):
    """Foto 1200x630 (formato de prévia), enquadrada pelo foto_pos; sem foto, usa a arte da capa."""
    f = os.path.join(RAIZ, s['foto']) if s.get('foto') else ''
    if f and os.path.exists(f):
        im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
        px, py = [float(v.strip('%')) / 100 for v in (s.get('foto_pos') or '50% 50%').split()]
        im = ImageOps.fit(im, (1200, 630), Image.LANCZOS, centering=(px, py))
    else:
        capa = Image.open(os.path.join(RAIZ, 'assets/capa-pdf.jpg')).convert('RGB')
        im = ImageOps.fit(capa.crop((0, 40, 1080, 640)), (1200, 630), Image.LANCZOS)
    im.save(os.path.join(saida, 'img', s['id'] + '.jpg'), quality=80, optimize=True, progressive=True)
    return f"{SITE}e/img/{s['id']}.jpg"


for s in shows:
    t = teatros.get(s['teatro'], {})
    sess = sorted(re.findall(r'(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})', s['sessoes']))
    datas = ' · '.join(f"{DIA[dt.date.fromisoformat(d).weekday()]} {d[8:]}/{d[5:7]} às {h.replace(':00', 'h').replace(':', 'h')}" for d, h in sess[:3])
    desc = ' · '.join(x for x in [t.get('nome', ''), datas, f"Ingresso a R$ {s['preco'] or CFG.get('precoPadrao', '')},00 nos Postos Sinparc, app e internet"] if x)
    destino = f"../?origem=compartilhar#show={s['id']}"
    titulo = f"{s['titulo']} | {CFG.get('edicao', '')} Campanha de Popularização Teatro & Dança"
    img = imagem(s)
    open(os.path.join(saida, s['id'] + '.html'), 'w', encoding='utf-8').write(f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Campanha de Popularização Teatro &amp; Dança">
<meta property="og:title" content="{e(s['titulo'])}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(img)}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:url" content="{e(SITE)}e/{e(s['id'])}.html">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0; url={e(destino)}">
<script>location.replace({json.dumps(destino)})</script>
<style>body{{background:#240a30;color:#f8f0ff;font-family:system-ui,sans-serif;text-align:center;padding:40px 16px}}a{{color:#f3cf5e}}</style>
</head><body><p>Abrindo <a href="{e(destino)}">{e(s['titulo'])}</a>…</p></body></html>
""")
print(f'{len(shows)} páginas de compartilhamento em e/')
