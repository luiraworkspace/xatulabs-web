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
  /** <title> de su página: qué es y dónde, para buscadores (≤ 60 caracteres con la marca). */
  tituloSeo: string;
  /** Pregunta de precio del FAQ, como la haría el cliente en Google o a una IA. */
  preguntaPrecio: string;
  /** Precio «desde», sin IVA (p. ej. «590 €»), y la letra pequeña. Lo usan la página, sus datos estructurados y llms.txt. */
  importe: string;
  notaPrecio: string;
}

export const SERVICIOS: Servicio[] = [
  {
    slug: 'paginas-web',
    nombre: 'Páginas web',
    resumen: 'Una web rápida, clara y hecha para que te llamen o te visiten.',
    cobro: 'pago-unico',
    objetivo: 'encontrar',
    icono: 'web',
    tituloSeo: 'Diseño de páginas web en Asturias, desde 590 € · Xatu Labs',
    preguntaPrecio: '¿Cuánto cuesta una página web para mi negocio?',
    importe: '590 €',
    notaPrecio: 'Web de una sola página con todo lo esencial. Con más páginas, reservas o varios idiomas, te damos el precio cerrado en la propuesta. El dominio y el alojamiento los pagas aparte, a tu nombre.',
  },
  {
    slug: 'seo-y-geo',
    nombre: 'SEO y GEO',
    resumen: 'Que salgas en Google y en las respuestas de los asistentes de IA cuando buscan lo que haces.',
    cobro: 'pago-unico',
    objetivo: 'encontrar',
    icono: 'lupa',
    tituloSeo: 'SEO local y GEO en Asturias: Google e IA · Xatu Labs',
    preguntaPrecio: '¿Cuánto cuesta el SEO y GEO?',
    importe: '290 €',
    notaPrecio: 'Puesta a punto completa. Si quieres que sigamos cada mes (revisar, ajustar y contarte cómo vas): desde 90 € + IVA al mes.',
  },
  {
    slug: 'ficha-de-google',
    nombre: 'Ficha de Google',
    resumen: 'Tu negocio en Google Maps con horarios, fotos y reseñas al día.',
    cobro: 'pago-unico',
    objetivo: 'encontrar',
    icono: 'mapa',
    tituloSeo: 'Ficha de Google (Perfil de Empresa) en Asturias · Xatu Labs',
    preguntaPrecio: '¿Cuánto cobráis por hacerme la ficha de Google?',
    importe: '120 €',
    notaPrecio: 'Ficha nueva o puesta al día: datos, horarios, categorías, fotos y verificación.',
  },
  {
    slug: 'carta-digital',
    nombre: 'Carta digital QR y NFC',
    resumen: 'Tu carta en el móvil del cliente, con tu imagen, y la cambias tú cuando quieras.',
    cobro: 'suscripcion',
    objetivo: 'elegir',
    icono: 'carta',
    tituloSeo: 'Carta digital QR y NFC para restaurantes · Xatu Labs',
    preguntaPrecio: '¿Cuánto cuesta la carta digital?',
    importe: '29 €',
    notaPrecio: 'Alta y puesta en marcha: 99 € + IVA, una vez. Servilleteros con tu imagen y el QR de tu carta: desde 19 € + IVA cada uno.',
  },
  {
    slug: 'pedidos-en-mesa',
    nombre: 'Pedidos desde la mesa',
    resumen: 'El cliente pide y llama al camarero desde su móvil, y tú llevas los pedidos y las mesas en una tablet.',
    cobro: 'suscripcion',
    objetivo: 'elegir',
    icono: 'campana',
    tituloSeo: 'App de pedidos en mesa para bares, 69 €/mes · Xatu Labs',
    preguntaPrecio: '¿Cuánto cuesta la app de pedidos para un bar?',
    importe: '69 €',
    notaPrecio: 'Lleva la carta digital incluida. Alta y puesta en marcha: 149 € + IVA, una vez. Incluye el QR de cada mesa, listo para imprimir. Servilleteros con ese QR: aparte, desde 19 € + IVA cada uno.',
  },
  {
    slug: 'tiendas-online',
    nombre: 'Tiendas online',
    resumen: 'Vende también cuando la tienda está cerrada.',
    cobro: 'pago-unico',
    objetivo: 'elegir',
    icono: 'bolsa',
    tituloSeo: 'Tiendas online para comercios de Asturias · Xatu Labs',
    preguntaPrecio: '¿Cuánto cuesta una tienda online?',
    importe: '1.490 €',
    notaPrecio: 'La plataforma de la tienda y la pasarela de pago tienen sus propias cuotas: te las explicamos antes de empezar, sin sorpresas.',
  },
  {
    slug: 'totem-resenas',
    nombre: 'Tótem de reseñas',
    resumen: 'Madera y metacrilato con tu logo, hecho a medida, con NFC y QR que llevan al cliente directo a dejarte una reseña en Google.',
    cobro: 'pago-unico',
    objetivo: 'recomendar',
    icono: 'estrella',
    tituloSeo: 'Tótem de reseñas de Google con NFC y QR · Xatu Labs',
    preguntaPrecio: '¿Cuánto cuesta un tótem de reseñas?',
    importe: '79 €',
    notaPrecio: 'El diseño y la configuración van incluidos. Cada tótem más, para otras mesas o para otro local: desde 49 € + IVA.',
  },
  {
    slug: 'apps-y-juegos',
    nombre: 'Apps y juegos',
    resumen: 'Apps para el móvil a medida, publicadas en Google Play.',
    cobro: 'pago-unico',
    objetivo: 'a-medida',
    icono: 'movil',
    tituloSeo: 'Desarrollo de apps Android a medida en Asturias · Xatu Labs',
    preguntaPrecio: '¿Cuánto cuesta hacer una app?',
    importe: '2.900 €',
    notaPrecio: 'Cada app es distinta: después de la primera conversación te damos un precio cerrado y una fecha por escrito.',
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
