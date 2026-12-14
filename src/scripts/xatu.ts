// Los xatus de la web ([data-xatu]): miran al cursor, parpadean de vez en cuando y, los que se asoman (.asoma),
// salen al entrar en pantalla y se esconden si el cursor se les acerca demasiado.
// data-giro: grados que está girado el xatu (los que se asoman por un lateral), para mirar bien al cursor.
// data-xatu-gira: además de los ojos, gira un poco la cabeza.

const menos = matchMedia('(prefers-reduced-motion: reduce)').matches;

export function guinar(raiz: Element) {
  const ojo = raiz.querySelector('.xatu-ojo--guino');
  if (!ojo) return;
  ojo.classList.remove('guinando');
  void ojo.getBoundingClientRect();
  ojo.classList.add('guinando');
}

interface Ojo { blanco: SVGPathElement; pupila: SVGCircleElement }
interface X { raiz: HTMLElement; ojos: Ojo[]; giro: number; cabeza: SVGGElement | null; gira: boolean; asoma: boolean; hasta: number }

const xatus: X[] = Array.from(document.querySelectorAll<HTMLElement>('[data-xatu]')).map((raiz) => ({
  raiz,
  giro: (Number(raiz.dataset.giro ?? 0) * Math.PI) / 180,
  gira: raiz.hasAttribute('data-xatu-gira'),
  asoma: raiz.classList.contains('asoma'),
  cabeza: raiz.querySelector<SVGGElement>('.xatu-cabeza'),
  ojos: Array.from(raiz.querySelectorAll<SVGGElement>('.xatu-ojo')).map((g) => ({
    blanco: g.querySelector<SVGPathElement>('path')!,
    pupila: g.querySelector<SVGCircleElement>('.xatu-pupila')!,
  })),
  hasta: 0,
}));

if (xatus.length) {
  let mx = innerWidth / 2, my = innerHeight / 3, pendiente = false;

  const mirar = () => {
    pendiente = false;
    const ahora = performance.now();
    for (const x of xatus) {
      const rr = x.raiz.getBoundingClientRect();
      if (rr.bottom < -80 || rr.top > innerHeight + 80) continue;
      for (const o of x.ojos) {
        const r = o.blanco.getBoundingClientRect();
        if (!r.width) continue;
        const dx = mx - (r.left + r.width / 2), dy = my - (r.top + r.height / 2);
        const d = Math.hypot(dx, dy) || 1;
        // De la pantalla al dibujo: deshacer el giro del xatu.
        const lx = dx * Math.cos(x.giro) + dy * Math.sin(x.giro);
        const ly = -dx * Math.sin(x.giro) + dy * Math.cos(x.giro);
        const k = Math.min(1, d / 220) * 3.6;
        o.pupila.setAttribute('transform', `translate(${((lx / d) * k).toFixed(2)} ${((ly / d) * k * 0.85).toFixed(2)})`);
      }
      if (x.gira && x.cabeza && !menos) {
        const gx = Math.max(-1, Math.min(1, (mx - (rr.left + rr.width / 2)) / (innerWidth / 2)));
        x.cabeza.style.transform = `rotate(${(gx * 6).toFixed(2)}deg)`;
      }
      // Si el cursor se acerca mucho, se agacha un rato.
      if (x.asoma && !menos && x.raiz.classList.contains('visto')) {
        const cerca = Math.hypot(mx - (rr.left + rr.width / 2), my - (rr.top + rr.height / 2)) < 110;
        if (cerca) {
          x.raiz.classList.add('agachado');
          x.hasta = ahora + 1600;
          setTimeout(() => { if (performance.now() >= x.hasta) x.raiz.classList.remove('agachado'); }, 1650);
        }
      }
    }
  };
  const pedir = () => { if (!pendiente) { pendiente = true; requestAnimationFrame(mirar); } };
  addEventListener('pointermove', (e) => { mx = e.clientX; my = e.clientY; pedir(); }, { passive: true });
  addEventListener('scroll', pedir, { passive: true });
  pedir();

  // Los que se asoman salen cuando su sitio entra en pantalla (con un poco de retraso, para que se note).
  const asoman = xatus.filter((x) => x.asoma).map((x) => x.raiz);
  if (menos || !('IntersectionObserver' in window)) asoman.forEach((el) => el.classList.add('visto'));
  else {
    const obs = new IntersectionObserver((entradas) => {
      for (const e of entradas) {
        if (!e.isIntersecting) continue;
        const el = e.target as HTMLElement;
        obs.unobserve(el);
        setTimeout(() => { el.classList.add('visto'); pedir(); }, 700);
      }
    }, { threshold: 0, rootMargin: '0px 0px -15% 0px' });
    asoman.forEach((el) => obs.observe(el));
  }

  // Parpadeo de vez en cuando, cada uno a su ritmo.
  if (!menos) {
    for (const x of xatus) {
      const parpadear = () => {
        x.ojos.forEach((o) => {
          const g = o.blanco.parentElement!;
          g.classList.remove('parpadea');
          void g.getBoundingClientRect();
          g.classList.add('parpadea');
        });
        setTimeout(parpadear, 3000 + Math.random() * 5000);
      };
      setTimeout(parpadear, 2000 + Math.random() * 4000);
    }
  }
}
