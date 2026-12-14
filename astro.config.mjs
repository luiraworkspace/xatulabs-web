// @ts-check
import { defineConfig } from 'astro/config';

// Web estática servida por GitHub Pages: cada página es carpeta/index.html y todas las rutas acaban en «/».
export default defineConfig({
  site: 'https://xatulabs.es',
  trailingSlash: 'always',
  build: { format: 'directory' },
  // Las direcciones viejas de Bulo siguen funcionando.
  redirects: {
    '/bulo/': '/productos/bulo/',
    '/bulo/privacidad/': '/productos/bulo/privacidad/',
  },
  devToolbar: { enabled: false },
});
