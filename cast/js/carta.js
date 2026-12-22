// La carta de rodaje: compases, regla, claves por control y el cabezal.
const FILAS = { cabeza: 'Cabeza', cuello: 'Cuello', torso: 'Torso', cejas: 'Cejas', parpados: 'Párpados', mirada: 'Mirada', boca: 'Boca' };
const nuevo = (t, c, h = {}) => Object.assign(document.createElement(t), { className: c }, h);
const en = (o, x, w) => { o.style.setProperty('--cast-x', `${x * 100}%`); if (w !== undefined) o.style.setProperty('--cast-w', `${w * 100}%`); return o; };

export class Carta {
  constructor(caja, ir) { this.caja = caja; this.ir = ir; }
  monta(plano) {
    const n = this.n = Math.max(1, plano.fin - plano.inicio), C = [];
    const fila = (titulo, clase = '', alta = false) => { const t = nuevo('div', 'cast-carta__titulo' + (alta ? ' cast-carta__titulo--alta' : ''), { textContent: titulo }), p = nuevo('div', 'cast-carta__pista ' + clase); C.push(t, p); return p; };
    const b = fila('Compases', 'cast-carta__pista--lisa', true);
    plano.compases.forEach((c, i) => { const f = plano.compases[i + 1]?.f ?? n, x = en(nuevo('button', 'cast-carta__compas', { type: 'button', title: `${c.nombre}, fotograma ${c.f}` }), c.f / n, (f - c.f) / n); x.dataset.i = i; x.append(nuevo('span', 'cast-carta__rotulo', { textContent: c.nombre })); x.onclick = () => this.ir(c.f); b.append(x); });
    const r = fila('Fotograma', 'cast-carta__pista--lisa'), paso = n > 200 ? 25 : n > 60 ? 10 : 5;
    for (let f = 0; f <= n; f += paso) r.append(en(nuevo('span', 'cast-carta__numero', { textContent: f }), f / n));
    for (const [k, v] of Object.entries(FILAS)) { if (!plano.pistas[k]?.length) continue; const p = fila(v); for (const f of plano.pistas[k]) p.append(en(nuevo('span', 'cast-carta__clave'), f / n)); }
    this.notas = fila('Notas');
    const T = nuevo('div', 'cast-carta__tiempo'); this.antes = nuevo('span', 'cast-carta__fuera'); this.despues = nuevo('span', 'cast-carta__fuera'); this.cabezal = nuevo('span', 'cast-carta__cabezal');
    this.mando = nuevo('input', 'cast-carta__mando', { type: 'range', min: 0, max: n, step: 1, value: 0 }); this.mando.setAttribute('aria-label', 'Fotograma'); this.mando.oninput = () => this.ir(+this.mando.value);
    // El pomo nativo tiene anchura y descuadra el clic: el puntero se resuelve aqui con la posicion exacta.
    const a = e => { const q = T.getBoundingClientRect(); this.ir(Math.round(Math.min(1, Math.max(0, (e.clientX - q.left) / q.width)) * n)); };
    this.mando.onpointerdown = e => { if (e.button) return; e.preventDefault(); this.mando.focus({ focusVisible: false }); this.mando.setPointerCapture(e.pointerId); a(e); }; this.mando.onpointermove = e => { if (this.mando.hasPointerCapture(e.pointerId)) a(e); };
    T.append(this.antes, this.despues, this.cabezal, this.mando); this.caja.replaceChildren(...C, T);
  }
  ponNotas(N) { this.notas.replaceChildren(...N.map(x => en(nuevo('span', 'cast-carta__clave cast-carta__clave--nota'), x.f / this.n))); }
  ve(f, a, b, texto) { en(this.cabezal, f / this.n); en(this.antes, 0, a / this.n); en(this.despues, b / this.n, 1 - b / this.n); this.mando.value = f; this.mando.setAttribute('aria-valuetext', texto); }
}
