// Lo que se guarda: video, tira, imagen e informe, guardados en la carpeta salida.
import { resolveColors } from '../vendor/syx/syx-colors.js';
const W = 1280, H = 720;
const dosCifras = n => String(n).padStart(2, '0');
export const sello = () => { const d = new Date(); return [d.getFullYear(), dosCifras(d.getMonth() + 1), dosCifras(d.getDate())].join('-') + '_' + [d.getHours(), d.getMinutes(), d.getSeconds()].map(dosCifras).join(''); };

export async function guarda(nombre, datos) {
  const r = await fetch('salida/' + nombre, { method: 'POST', body: datos }).catch(() => null); if (r?.ok) return true;
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(datos instanceof Blob ? datos : new Blob([datos])), download: nombre }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); return false;
}
function rotulo(x, txt, px, py, letra) {
  const [tinta, papel] = resolveColors(['--semantic-color-text-primary', '--semantic-color-bg-primary']); x.font = `${letra}px Inter, Arial, sans-serif`; const w = x.measureText(txt).width;
  x.fillStyle = papel; x.fillRect(px, py, w + letra, letra * 1.7); x.fillStyle = tinta; x.textBaseline = 'middle'; x.fillText(txt, px + letra / 2, py + letra * .88);
}
const lienzo2d = (w, h) => { const c = Object.assign(document.createElement('canvas'), { width: w, height: h }); return [c, c.getContext('2d')]; };
const aPng = c => new Promise(r => c.toBlob(r, 'image/png'));
const compas = (p, f) => p.compases.findLast(c => c.f <= f)?.nombre ?? '';
const texto = (e, f) => [`${f}/${e.p.fin - e.p.inicio}`, compas(e.p, f)].filter(Boolean).join('  ');

export const imagen = (e, f) => e.aTamano(W, H, async ve => { const [c, x] = lienzo2d(W, H); x.drawImage(ve(f), 0, 0); rotulo(x, texto(e, f), 24, 24, 22); return aPng(c); });

export const tira = (e, a, b) => e.aTamano(480, 400, async ve => {
  const n = Math.min(12, b - a + 1), col = Math.min(4, n), [c, x] = lienzo2d(480 * col, 400 * Math.ceil(n / col));
  for (let i = 0; i < n; i++) { const f = Math.round(a + (b - a) * (n > 1 ? i / (n - 1) : 0)), px = i % col * 480, py = Math.floor(i / col) * 400; x.drawImage(ve(f), px, py); rotulo(x, texto(e, f), px + 12, py + 12, 16); }
  return aPng(c);
});

// Fotograma a fotograma con WebCodecs, no a tiempo real: salen todos, aunque el equipo vaya cargado.
export const video = (e, a, b, fps, avisa) => e.aTamano(W, H, async ve => {
  const base = { width: W, height: H, bitrate: 12e6, framerate: fps }; let codec;
  for (const c of ['vp09.00.31.08', 'vp8']) if ((await VideoEncoder.isConfigSupported({ ...base, codec: c }).catch(() => ({}))).supported) { codec = c; break; }
  if (!codec) throw new Error('El navegador no sabe codificar WebM');
  const [c, x] = lienzo2d(W, H), B = []; let fallo;
  const cod = new VideoEncoder({ output: t => { const d = new Uint8Array(t.byteLength); t.copyTo(d); B.push({ d, ms: Math.round(t.timestamp / 1000), clave: t.type === 'key' }); }, error: er => { fallo = er; } });
  cod.configure({ ...base, codec });
  for (let f = a; f <= b && !fallo; f++) {
    x.drawImage(ve(f), 0, 0); rotulo(x, texto(e, f), 24, 24, 22);
    const v = new VideoFrame(c, { timestamp: Math.round((f - a) * 1e6 / fps), duration: Math.round(1e6 / fps) }); cod.encode(v, { keyFrame: (f - a) % Math.round(fps) === 0 }); v.close();
    avisa(f - a, b - a); while (cod.encodeQueueSize > 4) await new Promise(r => setTimeout(r, 4)); await new Promise(r => setTimeout(r));
  }
  await cod.flush(); cod.close(); if (fallo || B.length !== b - a + 1) throw fallo ?? new Error('Faltan fotogramas');
  return { datos: webm(B, fps, codec === 'vp8' ? 'V_VP8' : 'V_VP9'), ext: 'webm' };
});

// Contenedor WebM minimo: una pista de video y un grupo por fotograma clave.
function webm(B, fps, codec) {
  const num = (n, l = 0) => { const o = []; while (n > 0 || o.length < Math.max(1, l)) { o.unshift(n % 256); n = Math.floor(n / 256); } return o; }, txt = t => [...new TextEncoder().encode(t)];
  const junta = L => { const t = new Uint8Array(L.reduce((n, x) => n + x.length, 0)); let i = 0; for (const x of L) { t.set(x, i); i += x.length; } return t; };
  const el = (id, ...L) => { const d = junta(L), n = num(d.length, 7); return junta([num(id), [1, ...n], d]); };            // tamano siempre en 8 bytes
  const real = n => { const v = new DataView(new ArrayBuffer(8)); v.setFloat64(0, n); return new Uint8Array(v.buffer); }, grupos = [];
  for (const b of B) { if (b.clave) grupos.push([]); grupos.at(-1).push(b); }
  const info = el(0x1549A966, el(0x2AD7B1, num(1e6)), el(0x4489, real(B.length * 1000 / fps)), el(0x4D80, txt('CAST')), el(0x5741, txt('CAST')));
  const pista = el(0x1654AE6B, el(0xAE, el(0xD7, [1]), el(0x73C5, [1]), el(0x83, [1]), el(0x9C, [0]), el(0x86, txt(codec)), el(0x23E383, num(Math.round(1e9 / fps))), el(0xE0, el(0xB0, num(W)), el(0xBA, num(H)))));
  const G = grupos.map(g => el(0x1F43B675, el(0xE7, num(g[0].ms)), ...g.map(b => el(0xA3, [0x81, ...num(b.ms - g[0].ms, 2), b.clave ? 0x80 : 0], b.d))));
  // Indice de fotogramas clave: sin el, el reproductor no puede saltar. Mide siempre lo mismo, asi que se calcula dos veces.
  const indice = p => el(0x1C53BB6B, ...G.map((g, i) => el(0xBB, el(0xB3, num(grupos[i][0].ms, 4)), el(0xB7, el(0xF7, [1]), el(0xF1, num(p[i], 8)))))), ini = G.map(() => 0);
  let q = info.length + pista.length + indice(ini).length; G.forEach((g, i) => { ini[i] = q; q += g.length; });
  return new Blob([el(0x1A45DFA3, el(0x4286, [1]), el(0x42F7, [1]), el(0x42F2, [4]), el(0x42F3, [8]), el(0x4282, txt('webm')), el(0x4287, [2]), el(0x4285, [2])), el(0x18538067, info, pista, indice(ini), ...G)], { type: 'video/webm' });
}

export function informe(d, notas) {
  const L = [`# Revisión de ${d.nombre}`, '', `Exportado de Blender: ${d.generado}. Revisado: ${new Date().toLocaleString('es-ES')}.`, ''];
  for (const p of d.planos) { const N = notas.filter(n => n.plano === p.id); if (!N.length) continue; L.push(`## ${p.nombre}`, '', '| Fotograma | En Blender | Compás | Nota |', '|---|---|---|---|', ...N.map(n => `| ${n.f} | ${p.inicio + n.f} | ${compas(p, n.f)} | ${n.texto.replace(/\|/g, '/').replace(/\s*\n\s*/g, ' ')} |`), ''); }
  return L.join('\n');
}
