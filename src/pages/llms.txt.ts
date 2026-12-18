// Resumen de la web para asistentes de IA (GEO), en el formato de llmstxt.org: quién, qué, dónde, cuánto y cómo
// contactar, con datos concretos que se puedan citar. Los precios salen de datos/servicios.ts, como en la web.
import type { APIRoute } from 'astro';
import { SITIO, ZONAS, REDES } from '../datos/sitio';
import { SERVICIOS } from '../datos/servicios';

export const GET: APIRoute = () => {
  const periodo = (c: string) => (c === 'suscripcion' ? 'al mes' : 'una vez');
  const servicios = SERVICIOS.map((s) =>
    `- [${s.nombre}](${SITIO.url}/servicios/${s.slug}/): ${s.resumen} Desde ${s.importe} + IVA, ${periodo(s.cobro)}. ${s.notaPrecio}`,
  ).join('\n');
  const texto = `# Xatu Labs

> Xatu Labs es una marca de ${SITIO.ciudad} (${SITIO.region}, España) que ayuda a bares, restaurantes, sidrerías y comercios a conseguir clientes con lo digital: páginas web, SEO y GEO, ficha de Google (Perfil de Empresa), cartas digitales con QR y NFC, servilleteros con la carta y la imagen del local, tótems de reseñas personalizados (madera y metacrilato con el logo del negocio), tiendas online y apps para Android.

- Dónde: ${SITIO.ciudad}. Trabaja con negocios de toda ${SITIO.region} (${ZONAS.join(', ')}), en persona o en remoto.
- Contacto: ${SITIO.correo} · ${SITIO.telefono} · ${SITIO.url}/contacto/
- Redes: ${REDES.map((r) => `${r.nombre} ${r.url}`).join(' · ')}
- Precios publicados en la web, todos «desde» y sin IVA. Tras la primera conversación se da un precio cerrado por escrito.
- El dominio va a nombre del cliente, no de Xatu Labs.

## Servicios y precios

${servicios}

## Paquetes por sector

- [Hostelería](${SITIO.url}/hosteleria/): web, ficha de Google y un tótem de reseñas, desde 690 € + IVA, una vez (por separado, 789 €). La carta digital va aparte, desde 29 € + IVA al mes, o 69 € + IVA al mes con pedidos desde la mesa. Para bares, restaurantes y sidrerías.
- [Comercios](${SITIO.url}/comercios/): web, ficha de Google, SEO y GEO y un tótem de reseñas, desde 890 € + IVA, una vez (por separado, 1.079 €). La tienda online va aparte.

## Datos útiles

- Carta digital: el cliente escanea el QR o acerca el móvil al NFC y la ve en el navegador, sin descargar ninguna app. Lleva la imagen del local, fotos, iconos de alérgenos con un filtro para ocultar platos y varios idiomas. El propio restaurante cambia platos y precios al momento.
- Pedidos desde la mesa: el cliente pide, llama al camarero o pide la cuenta desde el móvil con el QR de su mesa, sin descargar ninguna app. El local lo lleva en un panel para tablet, móvil u ordenador (carta, pedidos y mesas). No es un TPV ni emite facturas: el local sigue usando el suyo. El montaje lleva 1 o 2 días de trabajo desde que se recibe el material.
- Tótem de reseñas: cada uno se hace a medida (peana de madera y placa de metacrilato con el logo del negocio). Al acercar el móvil o escanear el QR se abre directamente la pantalla para dejar una reseña en Google. Pago único, sin cuotas.
- GEO: preparar el negocio para que lo citen los asistentes de IA (ChatGPT, Gemini, el modo IA de Google), además de salir en Google (SEO).

## Más

- [Todos los servicios](${SITIO.url}/servicios/)
- [Productos propios](${SITIO.url}/productos/): Apuntaxi (cuaderno de carreras para taxistas, Android) y Bulo (juego de estrategia satírico, Android).
- [Quiénes somos](${SITIO.url}/sobre-nosotros/)
- [Contacto](${SITIO.url}/contacto/)
`;
  return new Response(texto, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
