// Catálogo de servicios: alimenta la página /servicios/, las tarjetas de la portada y las páginas de sector.

export type Cobro = 'suscripcion' | 'pago-unico' | 'por-definir';

export interface Servicio {
  slug: string;
  nombre: string;
  /** Una línea: qué consigue el cliente. */
  resumen: string;
  cobro: Cobro;
  /** Para qué sirve en el embudo: que te encuentren, que te elijan o que te recomienden. */
  objetivo: 'encontrar' | 'elegir' | 'recomendar' | 'a-medida';
  icono: string;
}

export const SERVICIOS: Servicio[] = [
  {
    slug: 'paginas-web',
    nombre: 'Páginas web',
    resumen: 'Una web rápida, clara y hecha para que te llamen o te visiten.',
    cobro: 'por-definir',
    objetivo: 'encontrar',
    icono: 'web',
  },
  {
    slug: 'seo-y-geo',
    nombre: 'SEO y GEO',
    resumen: 'Que salgas en Google y en las respuestas de los asistentes de IA cuando buscan lo que haces.',
    cobro: 'por-definir',
    objetivo: 'encontrar',
    icono: 'lupa',
  },
  {
    slug: 'ficha-de-google',
    nombre: 'Ficha de Google',
    resumen: 'Tu negocio en Google Maps con horarios, fotos y reseñas al día.',
    cobro: 'por-definir',
    objetivo: 'encontrar',
    icono: 'mapa',
  },
  {
    slug: 'carta-digital',
    nombre: 'Carta digital QR y NFC',
    resumen: 'Tu carta en el móvil del cliente, con tu imagen, y la cambias tú cuando quieras.',
    cobro: 'suscripcion',
    objetivo: 'elegir',
    icono: 'carta',
  },
  {
    slug: 'tiendas-online',
    nombre: 'Tiendas online',
    resumen: 'Vende también cuando la tienda está cerrada.',
    cobro: 'por-definir',
    objetivo: 'elegir',
    icono: 'bolsa',
  },
  {
    slug: 'totem-resenas',
    nombre: 'Tótem de reseñas',
    resumen: 'Madera y metacrilato con tu logo, hecho a medida, con NFC y QR que llevan al cliente directo a dejarte una reseña en Google.',
    cobro: 'pago-unico',
    objetivo: 'recomendar',
    icono: 'estrella',
  },
  {
    slug: 'apps-y-juegos',
    nombre: 'Apps y juegos',
    resumen: 'Apps para el móvil a medida, publicadas en Google Play.',
    cobro: 'por-definir',
    objetivo: 'a-medida',
    icono: 'movil',
  },
];

export const OBJETIVOS = {
  encontrar: { titulo: 'Que te encuentren', texto: 'Cuando alguien busca lo que haces, en Google o preguntando a una IA, tienes que salir tú.' },
  elegir: { titulo: 'Que te elijan', texto: 'Una carta que da hambre o una tienda que se entiende a la primera convierten la visita en venta.' },
  recomendar: { titulo: 'Que te recomienden', texto: 'Las reseñas deciden a dónde va la gente. Pedirlas en el momento justo multiplica las que recibes.' },
  'a-medida': { titulo: 'Y lo que haga falta', texto: 'Si lo tuyo no cabe en una plantilla, hacemos la app a medida.' },
} as const;

export function servicio(slug: string): Servicio {
  const s = SERVICIOS.find((x) => x.slug === slug);
  if (!s) throw new Error(`Servicio desconocido: ${slug}`);
  return s;
}

export const COBRO_TEXTO: Record<Cobro, string> = {
  suscripcion: 'Cuota mensual con mantenimiento',
  'pago-unico': 'Pago único, sin cuotas',
  'por-definir': 'Según lo que necesites',
};

export const COBRO_CORTO: Record<Cobro, string> = {
  suscripcion: 'Cuota mensual',
  'pago-unico': 'Pago único',
  'por-definir': '',
};
