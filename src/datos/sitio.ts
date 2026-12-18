// Datos comunes de la web.

export const SITIO = {
  nombre: 'Xatu Labs',
  url: 'https://xatulabs.es',
  correo: 'hola@xatulabs.es',
  telefono: '611 80 21 98',
  telefonoEnlace: 'tel:+34611802198',
  ciudad: 'Oviedo',
  region: 'Asturias',
};

/** Redes con icono en la web. */
export const REDES = [
  { red: 'instagram', nombre: 'Instagram', url: 'https://www.instagram.com/xatulabs/' },
] as const;

/** Perfiles de Xatu Labs fuera de la web (sameAs de los datos estructurados). Ver DIRECTORIOS.md. */
export const PERFILES = [
  ...REDES.map((r) => r.url),
  'https://www.cronoshare.com/croner-5674481-xatu-labs',
];

/** Dónde trabajamos en persona (el resto, en remoto). Alimenta los datos estructurados y la página de contacto. */
export const ZONAS = ['Oviedo', 'Gijón', 'Avilés', 'Siero', 'Langreo', 'Mieres', 'Llanes', 'Villaviciosa', 'Cangas de Onís', 'Cangas del Narcea'];

/** Demostración pública de los pedidos desde la mesa (restaurante inventado, pago simulado). */
export const DEMO_MESA = 'https://carta-xatulabs.pages.dev/casa-xatu/m/5';

/** Enlace de correo con el asunto ya puesto. */
export function correoCon(asunto: string): string {
  return `mailto:${SITIO.correo}?subject=${encodeURIComponent(asunto)}`;
}

export const MENU = [
  { href: '/hosteleria/', texto: 'Hostelería' },
  { href: '/comercios/', texto: 'Comercios' },
  { href: '/servicios/', texto: 'Servicios' },
  { href: '/productos/', texto: 'Productos' },
  { href: '/sobre-nosotros/', texto: 'Quiénes somos' },
];

/** Páginas que van al sitemap. Las demás llevan noindex (demos y borradores). */
export const PUBLICAS = [
  '/',
  '/hosteleria/',
  '/comercios/',
  '/servicios/',
  '/servicios/carta-digital/',
  '/servicios/pedidos-en-mesa/',
  '/servicios/totem-resenas/',
  '/servicios/paginas-web/',
  '/servicios/tiendas-online/',
  '/servicios/seo-y-geo/',
  '/servicios/ficha-de-google/',
  '/servicios/apps-y-juegos/',
  '/productos/',
  '/productos/apuntaxi/',
  '/productos/apuntaxi/privacidad/',
  '/productos/bulo/',
  '/sobre-nosotros/',
  '/contacto/',
  '/aviso-legal/',
  '/privacidad/',
];
