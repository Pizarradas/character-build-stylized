// Voz guia de los planos hablados. Se descodifica entera al abrir el plano: arranca en el fotograma exacto.
let ctx, pista, sonando, pedido = 0;
export const voz = {
  activa: true,
  async carga(ruta) {
    this.para(); pista = null; const turno = ++pedido; if (!ruta) return;
    try { const r = await fetch(ruta, { cache: 'no-store' }); if (!r.ok) return; ctx ??= new AudioContext(); const b = await ctx.decodeAudioData(await r.arrayBuffer()); if (turno === pedido) pista = b; } catch (e) { console.warn('Sin voz', e); }
  },
  suena(s, vel) {
    this.para(); if (!this.activa || !pista || s >= pista.duration) return;
    ctx.resume(); sonando = ctx.createBufferSource(); sonando.buffer = pista; sonando.playbackRate.value = vel; sonando.connect(ctx.destination); sonando.start(0, Math.max(0, s));
  },
  para() { if (sonando) { sonando.stop(); sonando.disconnect(); sonando = null; } },
  get sonando() { return !!sonando; },
};
