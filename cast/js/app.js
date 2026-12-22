import { Escena } from './escena.js';
import { Carta } from './carta.js';
import * as S from './salida.js';
import { voz } from './voz.js';
import './paneles.js';
import { showToast } from '../vendor/syx/syx-toast.js';

const $ = i => document.getElementById(i), el = (t, c, h = {}) => Object.assign(document.createElement(t), { className: c }, h);
const memoria = { lee: k => { try { return localStorage.getItem('cast-' + k); } catch { return null; } }, pon: (k, v) => { try { localStorage.setItem('cast-' + k, v); } catch { /* sin memoria */ } } };
const json = async u => { const r = await fetch(u, { cache: 'no-store' }); if (!r.ok) throw new Error(u); return r.json(); };
export const E = { f: 0, a: 0, b: 0, vel: 1, anda: false, notas: [], ocupado: false };
let d, p, t0 = 0, f0 = 0;
export const escena = new Escena($('lienzo'), () => { document.querySelector('[name=camara][value=libre]').checked = true; });
const carta = new Carta($('carta'), f => { para(); ve(f); });

// El compas actual se marca en la lista y en la carta, y la lista se desplaza sola para que se vea.
let compas = -1;
function marca(i) {
  for (const b of document.querySelectorAll('#compases button, .cast-carta__compas')) { if (+b.dataset.i === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); }
  const b = $('compases').children[i]; if (!b) return;
  let c = $('compases'); const eje = c.scrollWidth > c.clientWidth ? 'x' : 'y'; if (eje === 'y') c = c.closest('.org-app-shell__sidebar'); const q = b.getBoundingClientRect(), k = c.getBoundingClientRect();
  if (eje === 'x') c.scrollLeft += q.left < k.left ? q.left - k.left : Math.max(0, q.right - k.right); else if (c.scrollHeight > c.clientHeight) c.scrollTop += q.top < k.top ? q.top - k.top : Math.max(0, q.bottom - k.bottom);
}

// ── Tiempo ─────────────────────────────────────────────
const total = () => p.fin - p.inicio;
function ve(f) {
  E.f = Math.min(total(), Math.max(0, f)); escena.ve(E.f);
  $('c-f').textContent = E.f; $('c-resto').textContent = `de ${total()}, ${(E.f / d.fps).toFixed(2).replace('.', ',')} s`; $('c-blender').textContent = `${p.inicio + E.f} en Blender`; $('nota-f').textContent = E.f;
  carta.ve(E.f, E.a, E.b, `${E.f} de ${total()}`);
  const i = p.compases.findLastIndex(c => c.f <= E.f); if (i !== compas) marca(compas = i);
}
function boton() { const t = E.anda ? 'Parar' : 'Reproducir'; $('t-play').title = t; $('t-play').setAttribute('aria-label', t); $('t-glifo').setAttribute('d', E.anda ? 'M3 1h4v14H3zM9 1h4v14H9z' : 'M3 1l11 7-11 7z'); }
function reloj() { t0 = performance.now(); f0 = E.f; if (E.anda) voz.suena(E.f / d.fps, E.vel); }
function anda() { if (E.ocupado || E.b <= E.a) return; if (E.f < E.a || E.f >= E.b) ve(E.a); E.anda = true; reloj(); boton(); }
function para() { E.anda = false; voz.para(); boton(); }
function paso(n) { para(); ve(E.f + n); }
function clave(s) { const K = [...new Set([0, total(), ...Object.values(p.pistas).flat()])].sort((x, y) => x - y); para(); ve((s > 0 ? K.find(k => k > E.f) : K.findLast(k => k < E.f)) ?? E.f); }
function tramo(a, b) { E.a = a; E.b = b; $('m-todo').disabled = a === 0 && b === total(); textoSalida(); ve(E.f); if (E.anda) { ve(Math.min(b, Math.max(a, E.f))); reloj(); } }
function textoSalida() { $('salida-texto').textContent = `${E.a === 0 && E.b === total() ? 'Plano entero' : `Del ${E.a} al ${E.b}`}, en ${conCarpeta ? 'salida' : 'Descargas'}.`; }
requestAnimationFrame(function bucle(t) {
  requestAnimationFrame(bucle); if (!p || E.ocupado) return;
  if (E.anda) {
    const n = E.b - E.a + 1; let f = f0 + Math.floor((t - t0) / 1000 * d.fps * E.vel);
    if (f > E.b) { if ($('bucle').checked) { f = E.a + (f - E.a) % n; ve(f); reloj(); } else { f = E.b; para(); } }
    if (f !== E.f && f >= f0 - n) ve(Math.max(E.a, f));
  }
  if (escena.sucio) escena.dibuja();
});

// ── Listas ─────────────────────────────────────────────
function enlaces(ul, L, actual, elige) {
  ul.replaceChildren(...L.map(x => { const li = el('li', ''), a = el('a', 'org-app-shell__link', { href: '#' + x.ruta, title: x.nombre }); a.append(el('span', 'cast-recorte', { textContent: x.nombre })); if (x.id === actual) a.setAttribute('aria-current', 'page'); a.onclick = e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); elige(x.id); }; li.append(a); return li; }));
}
const nombre = x => x[0].toUpperCase() + x.slice(1);
function reparto(actual) {
  $('personajes').replaceChildren(...indice.map(x => {
    const li = el('li', ''), a = el('a', 'cast-reparto__enlace', { href: '#' + x }), foto = el('span', 'cast-reparto__foto'), img = el('img', 'cast-reparto__imagen', { alt: '', width: 160, height: 160 });
    img.onerror = () => foto.replaceChildren(x[0].toUpperCase()); img.src = guardado(x)?.u ?? `modelos/${x}.webp`; foto.append(img); a.append(foto, el('span', 'cast-reparto__nombre', { textContent: nombre(x) })); if (x === actual) a.setAttribute('aria-current', 'page');
    a.onclick = e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); if (x !== d?.id) cambiaPersonaje(x); }; li.append(a); return li;
  }));
}
const guardado = x => { try { return JSON.parse(memoria.lee('retrato-' + x)); } catch { return null; } };
// El retrato se hace aqui, con el personaje en reposo, y se renueva cada vez que se vuelve a exportar.
async function retrata() { if (guardado(d.id)?.g === d.generado) return; const u = await escena.retrato(); memoria.pon('retrato-' + d.id, JSON.stringify({ g: d.generado, u })); const i = document.querySelector('#personajes [aria-current] img'); if (i) i.src = u; }
// Mismo plano, fotograma y tramo al cambiar de personaje: asi se comparan.
async function cambiaPersonaje(x) { const andaba = E.anda, foco = document.activeElement?.closest?.('#personajes'); await abre(x, p.id, E.f, false); if (foco) document.querySelector('#personajes [aria-current]')?.focus(); if (andaba) anda(); }
function salto(f, nombre, nota) { const b = el('button', 'cast-lista__salto', { type: 'button' }); b.append(el('span', 'cast-lista__cifra', { textContent: f }), el('span', 'cast-lista__nombre', { textContent: nombre })); if (nota) b.append(el('span', 'cast-lista__nota', { textContent: nota })); b.onclick = () => { para(); ve(f); }; return b; }
function pintaNotas() {
  const N = E.notas.filter(n => n.plano === p.id).sort((x, y) => x.f - y.f); $('sin-notas').hidden = N.length > 0; $('s-informe').disabled = !E.notas.length;
  $('notas').replaceChildren(...N.map(n => {
    const li = el('li', 'cast-lista__fila'), x = el('button', 'atom-btn atom-btn--tertiary atom-btn--size-sm atom-btn--circle', { type: 'button', title: 'Borrar nota' }); x.setAttribute('aria-label', `Borrar la nota del fotograma ${n.f}`); x.append(el('span', 'atom-icon atom-icon--lc-trash'));
    x.onclick = () => { E.notas = E.notas.filter(m => m !== n); guardaNotas(); pintaNotas(); $('nota').focus(); }; li.append(salto(n.f, n.texto), x); return li;
  })); carta.ponNotas(N);
}
function guardaNotas() {
  const t = JSON.stringify({ personaje: d.id, notas: E.notas }, null, 1); memoria.pon('notas-' + d.id, t);
  fetch(`salida/notas-${d.id}.json`, { method: 'POST', body: t }).then(r => { if (!r.ok) throw 0; }).catch(() => conCarpeta && showToast('La nota está en este navegador, pero no ha llegado a la carpeta salida.', { tone: 'warning' }));
}

// ── Carga ──────────────────────────────────────────────
let pedido = 0, conCarpeta = false;
async function abre(id, plano, f = 0, entero = true) {
  para(); $('espera').hidden = false; $('espera').textContent = `Cargando a ${nombre(id)}…`; const turno = ++pedido;
  try {
    const nuevo = await json(`modelos/${id}.json`); if (!await escena.carga(`modelos/${id}.glb?v=${encodeURIComponent(nuevo.generado)}`, nuevo, () => turno === pedido)) return; d = nuevo;
    const local = () => { try { return JSON.parse(memoria.lee('notas-' + id))?.notas ?? []; } catch { return []; } };
    E.notas = await json(`salida/notas-${id}.json`).then(x => x?.notas ?? local(), local);
    if (turno !== pedido) return; reparto(id); cambia(plano, f, entero); await retrata(); $('espera').hidden = true;
  } catch (e) { if (turno !== pedido) return; console.error(e); $('espera').textContent = `No se ha podido cargar a ${nombre(id)}. Expórtalo otra vez en Blender con P.web("${id}").`; }
}
function cambia(id, f = 0, entero = true) {
  para(); p = d.planos.find(x => x.id === id) ?? d.planos[0]; escena.plano(p); E.f = 0; carta.monta(p); voz.carga(p.voz && `modelos/${p.voz}?v=${encodeURIComponent(d.generado)}`); $('voz').disabled = !p.voz; $('voz').closest('label').title = p.voz ? '' : 'Este plano no tiene voz';
  enlaces($('planos'), d.planos.map(x => ({ id: x.id, ruta: `${d.id}/${x.id}`, nombre: x.nombre })), p.id, x => cambia(x)); history.replaceState(null, '', `#${d.id}/${p.id}`);
  $('compases').replaceChildren(...p.compases.map((c, i) => { const li = el('li', 'cast-lista__fila'), b = salto(c.f, c.nombre, c.nota); b.dataset.i = i; li.append(b); return li; })); compas = -1;
  if (entero) tramo(0, total()); else tramo(Math.min(E.a, total()), Math.min(E.b, total())); pintaNotas(); ve(f);
}

// ── Mandos ─────────────────────────────────────────────
$('t-play').onclick = () => E.anda ? para() : anda(); $('t-ant').onclick = () => paso(-1); $('t-sig').onclick = () => paso(1); $('t-clave-ant').onclick = () => clave(-1); $('t-clave-sig').onclick = () => clave(1);
const entrada = () => tramo(E.f, Math.max(E.b, E.f)), fin = () => tramo(Math.min(E.a, E.f), E.f); $('m-entrada').onclick = entrada; $('m-salida').onclick = fin; $('m-todo').onclick = () => tramo(0, total());
const radios = (n, h) => document.querySelectorAll(`[name=${n}]`).forEach(r => { r.onchange = () => h(r.value); });
radios('camara', v => escena.encuadra(v)); radios('dibujo', v => { escena.dibujo = v; escena.pide(); }); radios('velocidad', v => { E.vel = +v; reloj(); });
$('cebolla').onchange = e => { escena.cebolla = e.target.checked; leyenda(); }; $('arco').onchange = e => { escena.verArco = e.target.checked; escena.trazaArco(); leyenda(); };
function leyenda() { $('leyenda').hidden = !escena.cebolla && !escena.verArco; escena.pide(); }
const oscuro = matchMedia('(prefers-color-scheme: dark)'), modo = () => document.documentElement.dataset.theme ?? (oscuro.matches ? 'dark' : 'light');
$('oscuro').checked = modo() === 'dark'; $('oscuro').onchange = e => { const m = e.target.checked ? 'dark' : 'light'; document.documentElement.dataset.theme = m; memoria.pon('modo', m); escena.colores(); }; oscuro.onchange = () => { $('oscuro').checked = modo() === 'dark'; escena.colores(); };
voz.activa = $('voz').checked = memoria.lee('voz') !== 'no'; $('voz').onchange = e => { voz.activa = e.target.checked; memoria.pon('voz', voz.activa ? 'si' : 'no'); if (!voz.activa) voz.para(); else if (E.anda) reloj(); };
$('atajos').checked = memoria.lee('atajos') !== 'no'; $('atajos').onchange = e => memoria.pon('atajos', e.target.checked ? 'si' : 'no');
$('form-nota').onsubmit = e => { e.preventDefault(); const t = $('nota').value.trim(); if (!t) return; E.notas.push({ plano: p.id, f: E.f, blender: p.inicio + E.f, texto: t }); $('nota').value = ''; guardaNotas(); pintaNotas(); showToast(`Nota guardada en el fotograma ${E.f}${conCarpeta ? '' : ', solo en este navegador'}.`, { tone: 'success' }); };
$('nota').onfocus = para; $('nota').onkeydown = e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); $('form-nota').requestSubmit(); } };

async function saca(b, tarea) {
  if (E.ocupado) return; para(); const f = E.f, t = b.textContent, B = ['s-video', 's-tira', 's-imagen', 's-informe']; E.ocupado = true; B.forEach(i => $(i).setAttribute('aria-disabled', 'true'));
  try { const [nombre, datos] = await tarea(); const ok = await S.guarda(nombre, datos); showToast(ok ? `Guardado en la carpeta salida: ${nombre}` : `Descargado: ${nombre}`, { tone: 'success' }); }
  catch (e) { console.error(e); showToast('No se ha podido generar el archivo.', { tone: 'error' }); }
  finally { E.ocupado = false; b.textContent = t; B.forEach(i => $(i).removeAttribute('aria-disabled')); ve(f); }
}
const base = () => `${d.id}_${p.id}`;
$('s-video').onclick = e => saca(e.currentTarget, async () => { const b = $('s-video'), v = await S.video(escena, E.a, E.b, d.fps, (i, n) => { b.textContent = `Grabando ${Math.min(100, Math.round(i / Math.max(1, n) * 100))} %`; }); return [`${base()}_${S.sello()}.${v.ext}`, v.datos]; });
$('s-tira').onclick = e => saca(e.currentTarget, async () => [`${base()}_tira_${S.sello()}.png`, await S.tira(escena, E.a, E.b)]);
$('s-imagen').onclick = e => saca(e.currentTarget, async () => [`${base()}_f${String(E.f).padStart(3, '0')}_${S.sello()}.png`, await S.imagen(escena, E.f)]);
$('s-informe').onclick = e => saca(e.currentTarget, async () => [`${d.id}_informe_${S.sello()}.md`, S.informe(d, E.notas)]);
$('s-carpeta').onclick = () => fetch('abrir-salida', { method: 'POST' }).then(r => { if (!r.ok) throw 0; }).catch(() => showToast('Abre la carpeta cast\\salida desde el explorador.', { tone: 'info' }));

addEventListener('keydown', e => {
  if (!$('atajos').checked || !p || e.ctrlKey || e.metaKey || e.altKey || e.target.closest('textarea, summary, input:not(.cast-carta__mando, [role=switch], [type=radio])')) return;
  const enBoton = e.target.closest('button, a, [role=switch]'), k = e.key.toLowerCase();
  const A = { ' ': enBoton ? null : () => $('t-play').click(), arrowleft: () => e.shiftKey ? clave(-1) : paso(-1), arrowright: () => e.shiftKey ? clave(1) : paso(1), i: entrada, f: fin, n: () => $('nota').focus(), c: () => $('cebolla').click() }[k] ?? { 1: 'frente', 2: 'tres', 3: 'perfil', 4: 'cara' }[k];
  if (!A || (e.target.type === 'radio' && (k === ' ' || k.startsWith('arrow')))) return; e.preventDefault(); if (typeof A === 'string') document.querySelector(`[name=camara][value=${A}]`).click(); else A();
});
// Si se vuelve a exportar desde Blender, al volver a esta ventana se carga solo, en el mismo fotograma.
addEventListener('focus', async () => { if (!d || E.ocupado) return; const n = await json(`modelos/${d.id}.json`).catch(() => null); if (n && n.generado !== d.generado) { await abre(d.id, p.id, E.f, false); showToast('Nueva versión de Blender cargada.', { tone: 'success' }); } });

const indice = await fetch('modelos/indice.json', { cache: 'no-store' }).then(r => { conCarpeta = r.headers.get('X-Salida') === 'si'; return r.json(); }).catch(() => []); $('s-carpeta').hidden = !conCarpeta;
const [id, plano] = decodeURIComponent(location.hash.slice(1)).split('/');
if (indice.length) await abre(indice.includes(id) ? id : indice[0], plano); else $('espera').textContent = 'Todavía no hay personajes. En Blender: P.web("vera").';
