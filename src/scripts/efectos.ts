// Efectos de la web: aparición al hacer scroll, notas y flechas que se dibujan, móvil que sigue al ratón, foco de luz
// en el héroe y en las tarjetas, y botones magnéticos. Sin librerías.
// Todo se apaga si el sistema pide menos movimiento, y lo del ratón solo va con ratón (no en pantallas táctiles).

const raiz = document.documentElement;
const menosMovimiento = matchMedia('(prefers-reduced-motion: reduce)').matches;
const conRaton = matchMedia('(hover: hover) and (pointer: fine)').matches;
raiz.classList.add('js');

/* ---------- 1. Aparecer al entrar en pantalla ---------- */
const QUE_APARECE = [
  '.seccion-cabeza', '.puerta', '.tarjeta', '.pasos li', '.objetivo', '.app', '.juego', '.precio', '.faq details',
  '.prueba-qr', '.servilletero', '.lista-check li', '.llamada .envoltura > *', '.documento h2',
];
const QUE_SE_DIBUJA = ['.nota', '.etiqueta', '.flecha-mano'];

function marcar() {
  const aparecen = document.querySelectorAll<HTMLElement>(QUE_APARECE.join(','));
  aparecen.forEach((el) => {
    el.classList.add('revelar');
    const hermanos = el.parentElement ? Array.from(el.parentElement.children) : [];
    el.style.setProperty('--i', String(Math.min(hermanos.indexOf(el), 6)));
  });
  const dibujan = document.querySelectorAll<HTMLElement>(QUE_SE_DIBUJA.join(','));
  dibujan.forEach((el) => el.classList.add('dibujar'));
  const todos = [...aparecen, ...dibujan];
  if (menosMovimiento || !('IntersectionObserver' in window)) {
    todos.forEach((el) => el.classList.add('visto'));
    return;
  }
  const obs = new IntersectionObserver((entradas) => {
    for (const e of entradas) {
      if (e.isIntersecting) {
        e.target.classList.add('visto');
        obs.unobserve(e.target);
      }
    }
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
  aparecen.forEach((el) => obs.observe(el));
  // Lo que se dibuja empieza recortado del todo y el observador no lo «vería»: se mira a su contenedor.
  const porPadre = new Map<Element, HTMLElement[]>();
  dibujan.forEach((el) => {
    const padre = el.parentElement ?? el;
    porPadre.set(padre, [...(porPadre.get(padre) ?? []), el]);
  });
  const obsPadres = new IntersectionObserver((entradas) => {
    for (const e of entradas) {
      if (e.isIntersecting) {
        porPadre.get(e.target)?.forEach((el) => el.classList.add('visto'));
        obsPadres.unobserve(e.target);
      }
    }
  }, { threshold: 0 });
  porPadre.forEach((_, padre) => obsPadres.observe(padre));
  // Red de seguridad: si un salto de scroll pasa por encima de algo sin que llegue a verse, se muestra igual.
  let mirando = false;
  addEventListener('scroll', () => {
    if (mirando) return;
    mirando = true;
    requestAnimationFrame(() => {
      mirando = false;
      todos.forEach((el) => {
        if (!el.classList.contains('visto') && el.getBoundingClientRect().top < innerHeight) el.classList.add('visto');
      });
    });
  }, { passive: true });
}
marcar();

if (!menosMovimiento && conRaton) {
  /* ---------- 2. Móvil (y tótem) que siguen al ratón ---------- */
  const inclinables = Array.from(document.querySelectorAll<HTMLElement>('[data-inclinar], .maqueta, .totem'));
  const estado = new Map(inclinables.map((el) => [el, { x: 0, y: 0, ox: 0, oy: 0 }]));
  let pendiente = false;
  addEventListener('pointermove', (ev) => {
    for (const el of inclinables) {
      const r = el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) continue;
      const s = estado.get(el)!;
      s.ox = Math.max(-1, Math.min(1, (ev.clientX - (r.left + r.width / 2)) / (innerWidth / 2)));
      s.oy = Math.max(-1, Math.min(1, (ev.clientY - (r.top + r.height / 2)) / (innerHeight / 2)));
    }
    if (!pendiente) { pendiente = true; requestAnimationFrame(animarInclinacion); }
  }, { passive: true });
  function animarInclinacion() {
    let sigue = false;
    for (const el of inclinables) {
      const s = estado.get(el)!;
      s.x += (s.ox - s.x) * 0.12;
      s.y += (s.oy - s.y) * 0.12;
      el.style.setProperty('--ry', `${(s.x * 9).toFixed(2)}deg`);
      el.style.setProperty('--rx', `${(-s.y * 7).toFixed(2)}deg`);
      el.style.setProperty('--brillo', `${(50 + s.x * 30).toFixed(1)}%`);
      if (Math.abs(s.ox - s.x) > 0.002 || Math.abs(s.oy - s.y) > 0.002) sigue = true;
    }
    pendiente = sigue;
    if (sigue) requestAnimationFrame(animarInclinacion);
  }

  /* ---------- 3. Foco de luz en el héroe y en las tarjetas ---------- */
  document.querySelectorAll<HTMLElement>('.heroe, .puerta, .tarjeta, .objetivo, .llamada').forEach((el) => {
    el.classList.add('con-foco');
    el.addEventListener('pointermove', (ev) => {
      const r = el.getBoundingClientRect();
      el.style.setProperty('--fx', `${ev.clientX - r.left}px`);
      el.style.setProperty('--fy', `${ev.clientY - r.top}px`);
    }, { passive: true });
  });

  /* ---------- 4. Botones magnéticos ---------- */
  document.querySelectorAll<HTMLElement>('.boton').forEach((b) => {
    b.addEventListener('pointermove', (ev) => {
      const r = b.getBoundingClientRect();
      const dx = (ev.clientX - (r.left + r.width / 2)) / r.width;
      const dy = (ev.clientY - (r.top + r.height / 2)) / r.height;
      b.style.transform = `translate(${(dx * 8).toFixed(1)}px, ${(dy * 6).toFixed(1)}px)`;
    });
    b.addEventListener('pointerleave', () => { b.style.transform = ''; });
  });
}
import './xatu';
