"""Comprueba la web antes de publicarla. Solo biblioteca estándar.

Uso:  python scripts/comprobar.py            (comprobaciones normales)
      python scripts/comprobar.py --controles (además, demuestra que cada comprobación sabe fallar)

Sirve la carpeta con un servidor que imita a GitHub Pages (/ruta/ -> ruta/index.html, 404.html para lo que no
existe) y revisa: rutas, páginas de borrador fuera de la portada y del sitemap, recursos de terceros, peso por
página, contraste de la paleta, HTML bien formado, enlaces internos y palabras de uso interno.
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

PUBLICAS = ['/', '/aviso-legal/', '/privacidad/', '/bulo/']
BORRADORES = ['/bulo/privacidad/']
PESO_MAX = 300 * 1024
# Salidas permitidas: correo y webs de referencia citadas en los textos legales.
DOMINIOS_FUERA = ('docs.github.com', 'developers.google.com', 'policies.google.com', 'www.aepd.es', 'play.google.com',
                  'luiraworkspace.github.io')
# Parejas texto/fondo de la paleta (estilo.css) y su mínimo WCAG: 4,5 texto normal, 3 texto grande.
PALETA = {'papel': '#F7F2E8', 'papel2': '#EFE7D6', 'tinta': '#1A1A22', 'gris': '#5B5B66', 'rojo': '#C8243B',
          'rojo_hover': '#A91D32', 'maiz': '#F2C230', 'blanco': '#FFFFFF', 'claro': '#D9D4CA',
          'pendiente': '#FBE3A0'}
PAREJAS = [('tinta', 'papel', 4.5), ('gris', 'papel', 4.5), ('rojo', 'papel', 4.5), ('tinta', 'papel2', 4.5),
           ('gris', 'papel2', 4.5), ('rojo', 'papel2', 4.5), ('blanco', 'rojo', 4.5), ('blanco', 'rojo_hover', 4.5),
           ('papel', 'tinta', 4.5), ('claro', 'tinta', 4.5), ('tinta', 'maiz', 4.5), ('tinta', 'pendiente', 4.5), ('gris', 'blanco', 4.5), ('rojo', 'blanco', 4.5),
           ('maiz', 'tinta', 3.0)]
# Palabras que delatan notas internas, guardadas como huella (sha256, 16 cifras) para no publicarlas aquí. El apellido
# del titular salió de la lista el 13-dic-2026: va en el aviso legal, como en la web de Luira.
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
        for ruta in PUBLICAS + BORRADORES:
            cod, cuerpo = pedir(base + ruta)
            if cod != 200:
                fallos.append(f'[rutas] {ruta} da {cod}')
            else:
                paginas[ruta] = cuerpo.decode('utf-8')
        cod, cuerpo = pedir(base + '/no-existe-esto/')
        if cod != 404 or b'Aqu\xc3\xad no hay nada' not in cuerpo:
            fallos.append(f'[rutas] una ruta inventada da {cod} sin la 404 propia')
        for fijo in ('/robots.txt', '/sitemap.xml', '/assets/favicon.svg', '/assets/og.png', '/assets/icono-180.png'):
            if pedir(base + fijo)[0] != 200:
                fallos.append(f'[rutas] falta {fijo}')

        # 2. borradores: fuera de la portada, con noindex, fuera del sitemap
        sitemap = (carpeta / 'sitemap.xml').read_text(encoding='utf-8') if (carpeta / 'sitemap.xml').exists() else ''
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

        rutas_todas = PUBLICAS + BORRADORES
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
                if r.startswith('mailto:') or r.startswith('#'):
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

        # 11. nada interno en lo versionado (o, si no es un repo, en la carpeta)
        try:
            ficheros = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=carpeta,
                                      capture_output=True, text=True, check=True).stdout.split()
        except (subprocess.CalledProcessError, FileNotFoundError):
            ficheros = []
        if not ficheros:
            ficheros = [str(p.relative_to(carpeta)).replace('\\', '/') for p in carpeta.rglob('*') if p.is_file()
                        and '.git' not in p.parts]
        for nombre in ficheros:
            if nombre.endswith(('.woff2', '.png', '.pyc')):
                continue
            texto = (carpeta / nombre).read_text(encoding='utf-8', errors='replace').lower()
            for palabra in sorted(set(re.findall(r'\w+', texto))):
                if hashlib.sha256(palabra.encode()).hexdigest()[:16] in INTERNAS:
                    fallos.append(f'[interno] {nombre} contiene «{palabra}»')
    finally:
        srv.shutdown()
    return fallos


def controles() -> int:
    """Cada control estropea una copia y exige que salte su comprobación."""
    casos = [
        ('borrar una página', '[rutas]', lambda d: (d / 'privacidad' / 'index.html').unlink()),
        ('enlazar el borrador desde una página pública', '[borrador]',
         lambda d: _sustituir(d / 'bulo' / 'index.html', '</main>', '<a href="/bulo/privacidad/">x</a></main>')),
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
            shutil.copytree(RAIZ, copia, ignore=shutil.ignore_patterns('.git'))
            estropear(copia)
            salta = any(f.startswith(etiqueta) for f in comprobar(copia))
        print(f'  control «{nombre}»: {"salta" if salta else "NO SALTA"}')
        malos += not salta
    gris = dict(PALETA, gris='#B0B0B0')
    salta = any(f.startswith('[contraste]') for f in comprobar(RAIZ, paleta=gris))
    print(f'  control «gris claro sobre papel»: {"salta" if salta else "NO SALTA"}')
    malos += not salta
    return malos


def _sustituir(f: Path, a: str, b: str):
    t = f.read_text(encoding='utf-8')
    assert a in t, (f, a)
    f.write_text(t.replace(a, b, 1), encoding='utf-8')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    fallos = comprobar(RAIZ)
    for f in fallos:
        print('FALLO', f)
    print(f'{len(fallos)} fallos')
    malos = 0
    if '--controles' in sys.argv:
        print('Controles negativos:')
        malos = controles()
        print(f'{malos} controles que no saltan')
    sys.exit(1 if fallos or malos else 0)
