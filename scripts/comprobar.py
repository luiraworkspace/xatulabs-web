"""Comprueba la web antes de publicarla. Solo biblioteca estándar.

Uso:  npm run build y después
      python scripts/comprobar.py            (comprobaciones normales; los TODO salen como aviso)
      python scripts/comprobar.py --publicar (además, cualquier TODO que quede en la web es un fallo)
      python scripts/comprobar.py --controles (además, demuestra que cada comprobación sabe fallar)

Revisa la web compilada (dist/). La sirve con un servidor que imita a GitHub Pages (/ruta/ -> ruta/index.html, 404.html para lo que no
existe) y revisa: rutas, páginas de borrador fuera de la portada y del sitemap, recursos de terceros, peso por
página, contraste de la paleta, HTML bien formado, enlaces internos, redirecciones, sitemap y palabras de uso interno
(en dist/ y en los ficheros versionados del repo).
"""
from __future__ import annotations

import hashlib
import http.server
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIST = RAIZ / 'dist'

PUBLICAS = ['/', '/hosteleria/', '/comercios/', '/servicios/', '/servicios/carta-digital/',
            '/servicios/pedidos-en-mesa/', '/servicios/totem-resenas/',
            '/servicios/paginas-web/', '/servicios/tiendas-online/', '/servicios/seo-y-geo/',
            '/servicios/ficha-de-google/', '/servicios/apps-y-juegos/', '/productos/', '/productos/apuntaxi/',
            '/productos/apuntaxi/privacidad/',
            '/productos/bulo/', '/sobre-nosotros/', '/contacto/', '/aviso-legal/', '/privacidad/']
# Borradores: noindex, fuera del sitemap y sin enlace desde las páginas públicas.
BORRADORES = ['/productos/bulo/privacidad/']
# Demos: noindex y fuera del sitemap, pero sí enlazadas desde las páginas públicas.
DEMOS = ['/demo/carta/']
# Direcciones viejas que tienen que seguir llevando a su sitio nuevo.
REDIRECCIONES = {'/bulo/': '/productos/bulo/', '/bulo/privacidad/': '/productos/bulo/privacidad/'}
PESO_MAX = 300 * 1024
# Salidas permitidas: correo y webs de referencia citadas en los textos legales.
DOMINIOS_FUERA = ('docs.github.com', 'developers.google.com', 'policies.google.com', 'www.aepd.es', 'play.google.com',
                  'luiraworkspace.github.io', 'commons.wikimedia.org', 'creativecommons.org',
                  'www.instagram.com', 'carta-xatulabs.pages.dev')
PALETA = {'papel': '#F7F2E8', 'papel2': '#EFE7D6', 'tinta': '#1A1A22', 'gris': '#5B5B66', 'blanco': '#FFFFFF',
          'claro': '#D9D4CA', 'naranja': '#FF5B1F', 'naranja_hover': '#FF7A45', 'naranja_texto': '#B83A0B',
          'pendiente': '#FFE08A', 'chip_oscuro': '#2C2C36', 'enlace_maqueta': '#1A4FB0', 'resaltado': '#FFE9DC',
          'estrellas': '#8A6400', 'carta_verde': '#2B4A3B', 'carta_verde2': '#E6EEE8', 'carta_crema': '#FBF8F1',
          'carta_sub': '#CFE0D4', 'carta_tachado': '#6B6B75', 'carta_chip': '#4A4A55'}
# Parejas texto/fondo y su mínimo WCAG: 4,5 texto normal, 3 texto grande.
PAREJAS = [('tinta', 'papel', 4.5), ('gris', 'papel', 4.5), ('naranja_texto', 'papel', 4.5), ('tinta', 'papel2', 4.5),
           ('gris', 'papel2', 4.5), ('naranja_texto', 'papel2', 4.5), ('naranja_texto', 'blanco', 4.5),
           ('gris', 'blanco', 4.5), ('tinta', 'naranja', 4.5), ('tinta', 'naranja_hover', 4.5),
           ('naranja', 'tinta', 4.5), ('papel', 'tinta', 4.5), ('claro', 'tinta', 4.5), ('papel', 'chip_oscuro', 4.5),
           ('naranja', 'chip_oscuro', 3.0), ('tinta', 'pendiente', 4.5), ('enlace_maqueta', 'blanco', 4.5),
           ('enlace_maqueta', 'resaltado', 4.5), ('gris', 'resaltado', 4.5), ('estrellas', 'blanco', 4.5),
           ('carta_sub', 'carta_verde', 4.5), ('carta_verde', 'carta_verde2', 4.5), ('gris', 'carta_crema', 4.5),
           ('carta_tachado', 'carta_crema', 4.5), ('carta_chip', 'papel2', 4.5), ('carta_verde', 'carta_crema', 4.5),
           ('blanco', 'tinta', 4.5)]
# Palabras que delatan notas internas, guardadas como huella (sha256, 16 cifras) para no publicarlas aquí. El apellido
# del titular salió de la lista el 13-dic-2026: va en el aviso legal.
INTERNAS = {'124fbb258a375b70', '1883b2cdb4a47a93', '3928d2fb50c11791', '693b286515bd1dd0', '7186b6e1e1384449', 'b79ef71a20c7d5e1', 'c857d09db23e6822'}
VACIOS = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


# ---------- servidor que imita a Pages ----------
def servir(carpeta: Path):
    class Manejador(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=str(carpeta), **k)

        def log_message(self, *a):
            pass

        def send_head(self):
            ruta = self.translate_path(self.path)
            p = Path(ruta)
            if p.is_dir() and not self.path.split('?')[0].endswith('/'):
                return super().send_head()  # redirige a la barra final, como Pages
            if p.is_dir():
                p = p / 'index.html'
            if not p.exists():
                cuerpo = (carpeta / '404.html').read_bytes()
                self.send_response(404)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(cuerpo)))
                self.end_headers()
                import io
                return io.BytesIO(cuerpo)
            return super().send_head()

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Manejador)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f'http://127.0.0.1:{srv.server_address[1]}'


def pedir(url: str) -> tuple[int, bytes]:
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


# ---------- análisis de HTML ----------
class Analisis(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pila: list[str] = []
        self.errores: list[str] = []
        self.refs: list[str] = []
        self.lang = None
        self.titulo = ''
        self._en_titulo = False
        self.meta: dict[str, str] = {}
        self.img_sin_alt = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html':
            self.lang = a.get('lang')
        if tag == 'title':
            self._en_titulo = True
        if tag == 'meta' and a.get('name'):
            self.meta[a['name']] = a.get('content') or ''
        if tag == 'img' and not a.get('alt'):
            self.img_sin_alt += 1
        for clave in ('href', 'src'):
            if a.get(clave):
                self.refs.append(a[clave])
        if a.get('style'):
            self.refs += re.findall(r'url\(["\']?([^"\')]+)', a['style'])
        if tag not in VACIOS:
            self.pila.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VACIOS and self.pila and self.pila[-1] == tag:
            self.pila.pop()

    def handle_endtag(self, tag):
        if tag == 'title':
            self._en_titulo = False
        if tag in VACIOS:
            return
        if not self.pila or self.pila[-1] != tag:
            self.errores.append(f'cierre </{tag}> inesperado (abierto: {self.pila[-1:] or "nada"})')
            if tag in self.pila:
                while self.pila and self.pila.pop() != tag:
                    pass
            return
        self.pila.pop()

    def handle_data(self, data):
        if self._en_titulo:
            self.titulo += data


def analizar(html: str) -> Analisis:
    a = Analisis()
    a.feed(html)
    a.close()
    if a.pila:
        a.errores.append(f'sin cerrar: {a.pila}')
    return a


# ---------- contraste ----------
def luminancia(h: str) -> float:
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contraste(a: str, b: str) -> float:
    la, lb = luminancia(a), luminancia(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# ---------- comprobaciones ----------
def comprobar(carpeta: Path, paleta=PALETA, parejas=PAREJAS) -> list[str]:
    fallos: list[str] = []
    srv, base = servir(carpeta)
    try:
        paginas: dict[str, str] = {}
        # 1. rutas
        for ruta in PUBLICAS + BORRADORES + DEMOS:
            cod, cuerpo = pedir(base + ruta)
            if cod != 200:
                fallos.append(f'[rutas] {ruta} da {cod}')
            else:
                paginas[ruta] = cuerpo.decode('utf-8')
        cod, cuerpo = pedir(base + '/no-existe-esto/')
        if cod != 404 or b'Aqu\xc3\xad no hay nada' not in cuerpo:
            fallos.append(f'[rutas] una ruta inventada da {cod} sin la 404 propia')
        for fijo in ('/robots.txt', '/sitemap.xml', '/llms.txt', '/CNAME', '/assets/favicon.svg', '/assets/og.png',
                     '/assets/icono-180.png'):
            if pedir(base + fijo)[0] != 200:
                fallos.append(f'[rutas] falta {fijo}')
        for vieja, nueva in REDIRECCIONES.items():
            cod, cuerpo = pedir(base + vieja)
            if cod != 200 or f'url={nueva}"'.encode() not in cuerpo:
                fallos.append(f'[redireccion] {vieja} no lleva a {nueva}')

        # 2. borradores: fuera de la portada, con noindex, fuera del sitemap
        sitemap = (carpeta / 'sitemap.xml').read_text(encoding='utf-8') if (carpeta / 'sitemap.xml').exists() else ''
        en_sitemap = set(re.findall(r'<loc>https://xatulabs\.es(/[^<]*)</loc>', sitemap))
        if en_sitemap != set(PUBLICAS):
            fallos.append(f'[sitemap] sobran {sorted(en_sitemap - set(PUBLICAS))}, faltan {sorted(set(PUBLICAS) - en_sitemap)}')
        for ruta in DEMOS:
            if 'noindex' not in analizar(paginas.get(ruta, '')).meta.get('robots', ''):
                fallos.append(f'[borrador] {ruta} es una demo y no lleva noindex')
        for ruta in BORRADORES:
            for publica in PUBLICAS:
                if re.search(r'href="' + re.escape(ruta), paginas.get(publica, '')):
                    fallos.append(f'[borrador] {publica} enlaza {ruta}')
            if ruta in sitemap:
                fallos.append(f'[borrador] {ruta} está en el sitemap')
            html = paginas.get(ruta, '')
            if html and 'noindex' not in analizar(html).meta.get('robots', ''):
                fallos.append(f'[borrador] {ruta} no lleva noindex')
        for ruta in PUBLICAS:
            if 'noindex' in analizar(paginas.get(ruta, '')).meta.get('robots', ''):
                fallos.append(f'[borrador] {ruta} es pública y lleva noindex')

        rutas_todas = PUBLICAS + BORRADORES + DEMOS
        for ruta in rutas_todas:
            html = paginas.get(ruta)
            if html is None:
                continue
            a = analizar(html)
            # 6. HTML bien formado y metadatos
            for e in a.errores:
                fallos.append(f'[html] {ruta}: {e}')
            if a.lang != 'es':
                fallos.append(f'[html] {ruta}: lang={a.lang}')
            if not a.titulo.strip():
                fallos.append(f'[html] {ruta}: sin <title>')
            if not a.meta.get('description'):
                fallos.append(f'[html] {ruta}: sin meta description')
            if 'TODO' in re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.S):
                fallos.append(f'[todo] {ruta}: quedan {html.count("TODO")} TODO')
            if a.img_sin_alt:
                fallos.append(f'[html] {ruta}: {a.img_sin_alt} imágenes sin alt')
            # 3, 4 y 8. referencias: terceros, peso y enlaces rotos
            peso = len(html.encode('utf-8'))
            vistos: set[str] = set()
            refs = list(a.refs)
            for r in list(refs):
                if r.endswith('.css') and r.startswith('/'):
                    cod, css = pedir(base + r)
                    refs += [('/assets/' + u if not u.startswith('/') else u)
                             for u in re.findall(r'url\(["\']?([^"\')]+)', css.decode('utf-8', 'replace'))]
            for r in refs:
                if r.startswith(('mailto:', 'tel:', '#')):
                    continue
                if r.startswith('http'):
                    dominio = r.split('/')[2]
                    if dominio == 'xatulabs.es':
                        continue  # canónica y og:image: apuntan a sí misma
                    if dominio not in DOMINIOS_FUERA:
                        fallos.append(f'[terceros] {ruta}: {r}')
                    continue
                destino = r if r.startswith('/') else ruta.rsplit('/', 1)[0] + '/' + r
                destino = destino.split('#')[0]
                if destino in vistos:
                    continue
                vistos.add(destino)
                cod, cuerpo = pedir(base + destino)
                if cod != 200:
                    fallos.append(f'[enlaces] {ruta}: {r} da {cod}')
                elif not destino.endswith('/') and not destino.endswith('.html'):
                    if not destino.endswith(('og.png', 'icono-180.png')):  # no se cargan al ver la página
                        peso += len(cuerpo)
            if peso > PESO_MAX:
                fallos.append(f'[peso] {ruta}: {peso / 1024:.0f} KB > {PESO_MAX // 1024} KB')

        # 5. contraste
        for t, f, minimo in parejas:
            c = contraste(paleta[t], paleta[f])
            if c < minimo:
                fallos.append(f'[contraste] {t} sobre {f}: {c:.2f} < {minimo}')

        # 11. nada interno en lo publicado ni en lo versionado
        fallos += internas(carpeta)
    finally:
        srv.shutdown()
    return fallos


def internas(carpeta: Path) -> list[str]:
    """Palabras de uso interno en los ficheros versionados de la carpeta (o en todos, si no es un repo)."""
    fallos: list[str] = []
    if True:
        try:
            ficheros = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=carpeta,
                                      capture_output=True, text=True, check=True).stdout.split()
        except (subprocess.CalledProcessError, FileNotFoundError):
            ficheros = []
        if not ficheros:
            ficheros = [str(p.relative_to(carpeta)).replace('\\', '/') for p in carpeta.rglob('*') if p.is_file()
                        and '.git' not in p.parts]
        for nombre in ficheros:
            if nombre.endswith(('.woff2', '.png', '.webp', '.pyc')) or nombre == 'package-lock.json':
                continue
            texto = (carpeta / nombre).read_text(encoding='utf-8', errors='replace').lower()
            for palabra in sorted(set(re.findall(r'\w+', texto))):
                if hashlib.sha256(palabra.encode()).hexdigest()[:16] in INTERNAS:
                    fallos.append(f'[interno] {nombre} contiene «{palabra}»')
    return fallos


def controles() -> int:
    """Cada control estropea una copia y exige que salte su comprobación."""
    casos = [
        ('borrar una página', '[rutas]', lambda d: (d / 'privacidad' / 'index.html').unlink()),
        ('enlazar el borrador desde una página pública', '[borrador]',
         lambda d: _sustituir(d / 'productos' / 'bulo' / 'index.html', '</main>',
                              '<a href="/productos/bulo/privacidad/">x</a></main>')),
        ('quitar el noindex de la demo', '[borrador]',
         lambda d: _sustituir(d / 'demo' / 'carta' / 'index.html', 'noindex, nofollow', 'index')),
        ('romper una redirección', '[redireccion]', lambda d: (d / 'bulo' / 'index.html').unlink()),
        ('una página pública fuera del sitemap', '[sitemap]',
         lambda d: _sustituir(d / 'sitemap.xml', '<url><loc>https://xatulabs.es/contacto/</loc></url>', '')),
        ('un TODO en una página', '[todo]', lambda d: _sustituir(d / 'contacto' / 'index.html', '</main>', '<p>TODO</p></main>')),
        ('cargar Google Fonts', '[terceros]',
         lambda d: _sustituir(d / 'index.html', '</head>',
                              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter"></head>')),
        ('una imagen de 400 KB', '[peso]',
         lambda d: ((d / 'assets' / 'gorda.png').write_bytes(b'0' * 400 * 1024),
                    _sustituir(d / 'index.html', '</main>', '<img src="/assets/gorda.png" alt="x"></main>'))),
        ('HTML mal anidado', '[html]', lambda d: _sustituir(d / 'index.html', '</main>', '<div></main>')),
        ('enlace interno roto', '[enlaces]',
         lambda d: _sustituir(d / 'index.html', '</main>', '<a href="/no-hay/">x</a></main>')),
        ('una nota interna', '[interno]', lambda d: (d / 'nota.md').write_text('Lo dijo el ' + 'medn\u00e1t'[::-1] + '.', encoding='utf-8')),
    ]
    malos = 0
    for nombre, etiqueta, estropear in casos:
        with tempfile.TemporaryDirectory() as tmp:
            copia = Path(tmp) / 'web'
            shutil.copytree(DIST, copia)
            estropear(copia)
            salta = any(f.startswith(etiqueta) for f in comprobar(copia))
        print(f'  control «{nombre}»: {"salta" if salta else "NO SALTA"}')
        malos += not salta
    gris = dict(PALETA, gris='#B0B0B0')
    salta = any(f.startswith('[contraste]') for f in comprobar(DIST, paleta=gris))
    print(f'  control «gris claro sobre papel»: {"salta" if salta else "NO SALTA"}')
    malos += not salta
    return malos


def _sustituir(f: Path, a: str, b: str):
    t = f.read_text(encoding='utf-8')
    assert a in t, (f, a)
    f.write_text(t.replace(a, b, 1), encoding='utf-8')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if not (DIST / 'index.html').exists():
        sys.exit('No hay dist/: ejecuta antes «npm run build».')
    publicar = '--publicar' in sys.argv
    todos = comprobar(DIST) + internas(RAIZ)
    avisos = [f for f in todos if f.startswith('[todo]') and not publicar]
    fallos = [f for f in todos if f not in avisos]
    for f in avisos:
        print('AVISO', f)
    for f in fallos:
        print('FALLO', f)
    print(f'{len(fallos)} fallos, {len(avisos)} avisos (los TODO son fallo con --publicar)')
    malos = 0
    if '--controles' in sys.argv:
        print('Controles negativos:')
        malos = controles()
        print(f'{malos} controles que no saltan')
    sys.exit(1 if fallos or malos else 0)
