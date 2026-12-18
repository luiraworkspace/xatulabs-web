# xatulabs.es

Web de Xatu Labs, la marca de presencia digital y captación de clientes: páginas web, SEO y GEO, ficha de Google,
carta digital con QR y NFC, servilleteros con QR, tótems de reseñas, tiendas online, y apps y juegos (los propios van
en `/productos/`).

Astro con salida estática, servida por GitHub Pages en https://xatulabs.es.

## Trabajar

```sh
npm ci
npm run dev        # http://localhost:4321
npm run build      # astro check + astro build → dist/
python scripts/comprobar.py --controles   # comprueba dist/ y demuestra que cada comprobación sabe fallar
python scripts/comprobar.py --publicar    # lo mismo, y cualquier TODO que quede es un fallo
```

## Estructura

- `src/pages/`: una página por ruta. `demo/carta` es la carta de demostración (restaurante inventado, `noindex`).
- `src/layouts/Base.astro` (cabecera, pie, metadatos, datos estructurados) y `PaginaServicio.astro` (plantilla de
  servicio: visual, qué incluye, precio, preguntas y contacto).
- `src/datos/`: datos del sitio, menú, páginas del sitemap y catálogo de servicios con su forma de cobro.
- `src/estilos/global.css`: la hoja única. `public/`: fuentes, imágenes, `CNAME` y `.nojekyll`.
- `sitemap.xml`, `robots.txt` y `llms.txt` se generan desde `src/pages/*.ts`.

## Reglas

- Estilo: papel, tinta y naranja (`#FF5B1F` de fondo con texto en tinta; `#B83A0B` para texto), bordes marcados y
  notas a mano en Caveat. El naranja claro nunca va como texto sobre papel: no llega al contraste.
- Sin cookies, sin analítica y sin recursos de terceros: las fuentes van en `public/assets/fuentes/` y los QR se
  generan al compilar.
- Lo que no está decidido (precios, teléfono, equipo) va como `TODO` y sale resaltado. `--publicar` no deja salir
  la web con ninguno.
- `/productos/bulo/privacidad/` es borrador: `noindex`, fuera del sitemap y sin enlace desde las páginas públicas.
  `/bulo/` y `/bulo/privacidad/` redirigen a su sitio nuevo.
- Publicar: cada push a `main` publica la web solo (`.github/workflows/publicar.yml`: compila, comprueba con
  `comprobar.py --publicar` y la sube a GitHub Pages, «Source: GitHub Actions»). Si la comprobación falla, no se
  publica y la web sigue como estaba. `bash scripts/publicar.sh` la vuelve a publicar sin push. La rama `gh-pages`
  ya no se usa (era la publicación a mano hasta el 15-dic-2026).
- Precios: en `src/datos/servicios.ts` (`importe` y `notaPrecio`), de donde salen la página, sus datos
  estructurados y `llms.txt`; los paquetes, en `hosteleria.astro` y `comercios.astro` (y en `llms.txt.ts`).
  Todos + IVA, «desde»: web 590 €, SEO y GEO 290 € (seguimiento 90 €/mes), ficha de Google 120 €, carta
  digital 29 €/mes (alta 99 €; servilleteros 19 € cada uno), pedidos desde la mesa 69 €/mes con la carta incluida
  (alta 149 €), tienda online 1.490 €, tótem 79 € (49 € los siguientes),
  apps 2.900 €, paquete hostelería 690 € + carta, paquete comercios 890 €.
- SEO y GEO: títulos con lugar y precio, FAQ con la pregunta del precio, datos estructurados (Offer,
  BreadcrumbList, FAQPage, WebSite, SoftwareApplication), `llms.txt` y clave de IndexNow
  (`public/e347a85bfb2c3cc10c251fd3661f4d07.txt`: tras publicar cambios grandes, se mandan las URL del sitemap a
  `https://api.indexnow.org/indexnow`). Search Console (propiedad de dominio, TXT en DonDominio) y Bing Webmaster Tools
  (meta `msvalidate.01` en la portada: no quitarla) verificados con sitemap el 14-dic-2026. Perfil de Empresa de
  Google creado el 15-dic-2026 (sin local, zona Asturias), pendiente de verificar con vídeo. Faltan los
  directorios.
- Pendiente: seguridad (repaso), `app-ads.txt` cuando exista la cuenta de AdMob, y llevar la privacidad de
  Apuntaxi a `/productos/apuntaxi/privacidad/`.
- Este repo es público: aquí solo entra lo que puede leer cualquiera.
