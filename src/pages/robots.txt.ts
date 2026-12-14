import type { APIRoute } from 'astro';

export const GET: APIRoute = () =>
  new Response(`User-agent: *\nDisallow: /productos/bulo/privacidad/\nDisallow: /demo/\n\nSitemap: https://xatulabs.es/sitemap.xml\n`, {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
