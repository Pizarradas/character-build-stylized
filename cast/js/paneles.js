// Paneles a medida: un tirador por panel. Arrastrar cambia el tamano, pasarse del minimo lo cierra y el doble clic vuelve al inicial.
const raiz = document.documentElement, CLAVE = 'cast-paneles', rem = () => parseFloat(getComputedStyle(raiz).fontSize);
const ESCENA = { ancho: 20, alto: 12 };   // rem que siempre le quedan a la escena
const $ = i => document.getElementById(i), mide = (i, eje) => $(i).getBoundingClientRect()[eje === 'x' ? 'width' : 'height'];
const P = {
  lateral: { eje: 'x', signo: 1, min: 10, cerca: () => mide('p-lateral', 'x') },
  notas: { eje: 'x', signo: -1, min: 14, cerca: () => mide('p-notas', 'x') },
  carta: { eje: 'y', signo: -1, min: 5, cerca: () => mide('p-carta', 'y') },
};
let G = {}; try { G = JSON.parse(localStorage.getItem(CLAVE)) ?? {}; } catch { /* sin memoria */ }
const guarda = () => { try { localStorage.setItem(CLAVE, JSON.stringify(G)); } catch { /* sin memoria */ } };
const visible = k => $('tira-' + k).getClientRects().length > 0, ancho = k => visible(k) ? P[k].cerca() : 0;
const espacio = { lateral: () => innerWidth - ancho('notas'), notas: () => innerWidth - ancho('lateral'), carta: () => [...document.querySelectorAll('.cast-barra')].reduce((h, b) => h - b.offsetHeight, $('p-escena').parentElement.clientHeight) };
const maximo = k => Math.max(P[k].min * rem(), espacio[k]() - ESCENA[P[k].eje === 'x' ? 'ancho' : 'alto'] * rem());

function aplica(k) {
  const g = G[k]; raiz.toggleAttribute(`data-${k}-cerrado`, !!g?.cerrado);
  if (g?.cerrado) raiz.style.setProperty(`--cast-p-${k}`, '0px'); else if (g?.t) raiz.style.setProperty(`--cast-p-${k}`, g.t + 'px'); else raiz.style.removeProperty(`--cast-p-${k}`);
}
function cuenta(k) {
  if (!visible(k)) return; const t = $('tira-' + k), n = Math.round(P[k].cerca());
  t.setAttribute('aria-valuemin', 0); t.setAttribute('aria-valuemax', Math.round(maximo(k))); t.setAttribute('aria-valuenow', G[k]?.cerrado ? 0 : n); t.setAttribute('aria-valuetext', G[k]?.cerrado ? 'Cerrado' : `${n} píxeles`);
}
const cuentaTodo = () => Object.keys(P).forEach(cuenta);
function pon(k, px, cierra = true) {
  const min = P[k].min * rem(), antes = G[k]?.t;
  if (cierra && px < min / 2) G[k] = { t: antes, cerrado: true }; else { const max = maximo(k); G[k] = { t: Math.round(Math.min(max, Math.max(min, px))) }; }
  aplica(k); cuentaTodo();
}
const abre = k => { G[k] = { t: G[k]?.t }; aplica(k); ajusta(); }, cierra = k => { G[k] = { t: G[k]?.t, cerrado: true }; aplica(k); cuentaTodo(); };
// Si la ventana encoge, lo guardado se recorta para que la escena no desaparezca.
function ajusta() { for (const k in P) if (visible(k) && G[k]?.t && !G[k].cerrado) { const m = maximo(k); if (P[k].cerca() > m + 1) { raiz.style.setProperty(`--cast-p-${k}`, m + 'px'); } } cuentaTodo(); }

for (const k in P) {
  const t = $('tira-' + k), { eje, signo } = P[k], pos = e => eje === 'x' ? e.clientX : e.clientY; let a = null;
  t.onpointerdown = e => { if (e.button) return; e.preventDefault(); t.focus({ focusVisible: false }); t.setPointerCapture(e.pointerId); a = { p: pos(e), t: G[k]?.cerrado ? 0 : P[k].cerca(), estaba: !!G[k]?.cerrado, guardado: G[k]?.t, movido: false }; };
  t.onpointermove = e => { if (!a) return; const q = (pos(e) - a.p) * signo; if (!a.movido && Math.abs(q) < 4) return; if (!a.movido) { a.movido = true; raiz.setAttribute('data-arrastra', eje); } pon(k, a.t + q); };
  const suelta = () => { if (!a) return; const b = a; a = null; raiz.removeAttribute('data-arrastra'); if (!b.movido && b.estaba) abre(k); else if (b.movido && G[k]?.cerrado) G[k].t = b.guardado; guarda(); };
  t.onpointerup = t.onpointercancel = t.onlostpointercapture = suelta;
  t.ondblclick = () => { delete G[k]; aplica(k); ajusta(); guarda(); };
  t.onkeydown = e => {
    const mas = eje === 'x' ? (signo > 0 ? 'ArrowRight' : 'ArrowLeft') : 'ArrowUp', menos = eje === 'x' ? (signo > 0 ? 'ArrowLeft' : 'ArrowRight') : 'ArrowDown', n = P[k].cerca(), min = P[k].min * rem();
    const f = { [mas]: () => G[k]?.cerrado ? abre(k) : pon(k, n + 16), [menos]: () => { if (!G[k]?.cerrado) n <= min + 1 ? cierra(k) : pon(k, n - 16, false); }, Home: () => pon(k, min), End: () => pon(k, maximo(k)), Enter: () => G[k]?.cerrado ? abre(k) : cierra(k) }[e.key];
    if (!f) return; e.preventDefault(); e.stopPropagation(); f(); guarda();
  };
  aplica(k);
}
addEventListener('resize', () => { Object.keys(P).forEach(aplica); ajusta(); }); ajusta();
