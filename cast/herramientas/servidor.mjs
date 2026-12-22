// Servidor local de CAST. Solo escucha en este equipo y solo escribe en la carpeta salida.
import http from 'node:http'; import fs from 'node:fs/promises'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const raiz = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), salida = path.join(raiz, 'salida');
const puerto = Number(process.env.CAST_PUERTO || 4178), url = `http://localhost:${puerto}/`, abrir = !process.argv.includes('--sin-abrir');
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.md': 'text/markdown; charset=utf-8', '.glb': 'model/gltf-binary', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp', '.wav': 'audio/wav', '.webm': 'video/webm', '.mp4': 'video/mp4' };
const PUBLICO = /^(index\.html|(css|js|fonts|modelos|vendor|salida)\/[\w./-]+)$/, NOMBRE = /^[a-z0-9][a-z0-9_-]{0,80}\.(png|webm|mp4|md|json)$/, LIMITE = 300e6;
const navegador = () => abrir && spawn('cmd', ['/c', 'start', '""', url], { windowsVerbatimArguments: true, stdio: 'ignore' });
const fin = (r, c, t = '') => { r.writeHead(c, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' }); r.end(t); };

const servidor = http.createServer(async (q, r) => {
  try {
    if (![`localhost:${puerto}`, `127.0.0.1:${puerto}`].includes(q.headers.host)) return fin(r, 403, 'Solo en este equipo');
    const ruta = decodeURIComponent(new URL(q.url, url).pathname).slice(1) || 'index.html';
    if (q.method === 'POST') {
      if (q.headers.origin !== `http://${q.headers.host}`) return fin(r, 403, 'Origen no permitido');
      await fs.mkdir(salida, { recursive: true });
      if (ruta === 'abrir-salida') { spawn('explorer', [salida], { stdio: 'ignore' }); return fin(r, 204); }
      const n = ruta.replace(/^salida\//, '');
      if (!ruta.startsWith('salida/') || !NOMBRE.test(n)) return fin(r, 400, 'Nombre no valido');
      const P = []; let t = 0;
      for await (const p of q) { t += p.length; if (t > LIMITE) return fin(r, 413, 'Demasiado grande'); P.push(p); }
      await fs.writeFile(path.join(salida, n), Buffer.concat(P)); return fin(r, 201, n);
    }
    if (q.method !== 'GET' && q.method !== 'HEAD') return fin(r, 405);
    const f = path.resolve(raiz, ruta);
    if (!PUBLICO.test(ruta) || !f.startsWith(raiz + path.sep)) return fin(r, 404, 'No existe');
    const d = await fs.readFile(f).catch(e => { if (/^salida\/notas-[\w-]+\.json$/.test(ruta) && e.code === 'ENOENT') return Buffer.from('null'); throw e; });
    r.writeHead(200, { 'Content-Type': TIPOS[path.extname(f)] || 'application/octet-stream', 'Content-Length': d.length, 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff', 'X-Salida': 'si' });
    r.end(q.method === 'HEAD' ? undefined : d);
  } catch (e) { if (!r.headersSent) fin(r, e.code === 'ENOENT' ? 404 : 500, e.code === 'ENOENT' ? 'No existe' : 'Error'); }
});
servidor.on('error', async e => {
  if (e.code !== 'EADDRINUSE') throw e;
  const t = await fetch(url).then(r => r.text()).catch(() => '');
  if (t.includes('<title>CAST')) { console.log('CAST ya estaba abierto en ' + url); navegador(); } else { console.error(`El puerto ${puerto} esta ocupado por otro programa. Prueba: set CAST_PUERTO=4179`); process.exitCode = 1; }
});
servidor.listen(puerto, '127.0.0.1', () => { console.log(`CAST en ${url}\nCierra esta ventana para pararla.`); navegador(); });
