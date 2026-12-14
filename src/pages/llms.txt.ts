// Resumen de la web para asistentes de IA (GEO), en el formato de llmstxt.org.
import type { APIRoute } from 'astro';
import { SITIO } from '../datos/sitio';
import { SERVICIOS } from '../datos/servicios';

export const GET: APIRoute = () => {
  const servicios = SERVICIOS.map((s) => `- [${s.nombre}](${SITIO.url}/servicios/${s.slug}/): ${s.resumen}`).join('\n');
  const texto = `# Xatu Labs

> Xatu Labs, de ${SITIO.ciudad} (${SITIO.region}), ayuda a bares, restaurantes y comercios a conseguir clientes con lo digital: páginas web, SEO y GEO, ficha de Google, cartas digitales con QR y NFC, servilleteros con QR, tótems de reseñas personalizados (madera y metacrilato con el logo del negocio), tiendas online y apps. Contacto: ${SITIO.correo} o ${SITIO.telefono}.

## Soluciones por sector

- [Hostelería](${SITIO.url}/hosteleria/): carta digital QR y NFC, servilleteros con QR, tótem de reseñas, web y ficha de Google.
- [Comercios](${SITIO.url}/comercios/): web, tienda online, ficha de Google, SEO y GEO y tótem de reseñas.

## Servicios

${servicios}

## Más

- [Productos propios](${SITIO.url}/productos/): Apuntaxi (cuaderno de carreras de taxi) y Bulo (juego satírico).
- [Quiénes somos](${SITIO.url}/sobre-nosotros/)
- [Contacto](${SITIO.url}/contacto/)
`;
  return new Response(texto, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
