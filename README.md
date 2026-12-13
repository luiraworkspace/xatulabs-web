# xatulabs.es

Web de Xatu Labs. HTML y CSS estáticos, sin paso de compilación, servidos con GitHub Pages desde la raíz de `main`
(fichero `CNAME`; `.nojekyll` para que se sirva tal cual).

- DNS en DonDominio: registros A y AAAA de GitHub Pages en la raíz y `www` como CNAME a `luiraworkspace.github.io`.
- Sin cookies, sin analítica y sin recursos de terceros: las fuentes van en `assets/fuentes/`.
- Antes de publicar: `python scripts/comprobar.py --controles` (rutas, borradores sin enlazar ni indexar, terceros,
  peso, contraste, HTML, enlaces y notas internas; cada comprobación con su control negativo).
- `/bulo/` y `/bulo/privacidad/` son borradores: `noindex`, fuera del sitemap y sin enlace desde la portada.
- Pendiente: datos del titular en el aviso legal, buzón `hola@xatulabs.es`, logo definitivo y `app-ads.txt` cuando
  exista la cuenta de AdMob.
- Este repo es público: aquí solo entra lo que puede leer cualquiera.
