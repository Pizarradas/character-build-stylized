// La escena three.js: carga el GLB, lo coloca en un fotograma exacto y lo dibuja (color, linea, silueta o malla).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { resolveColors } from '../vendor/syx/syx-colors.js';

const CEBOLLA = [-4, 4];           // fotogramas vecinos que se calcan
const SIN_LINEA = /freckles|nose-shine/;  // detalles que ensucian el calco

// Cada pieza se pinta de un color plano unico; la linea sale donde cambia ese color.
const TRAZO = {
  vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `uniform sampler2D mapa;uniform vec2 px;uniform vec3 tinta;uniform float fuerza;varying vec2 u;
  void main(){vec4 c=texture2D(mapa,u);float n=0.;
    for(int i=0;i<12;i++){float a=float(i)*.5235988;float r=i%2==0?1.:1.8;vec4 d=abs(texture2D(mapa,u+vec2(cos(a),sin(a))*px*r)-c);n+=step(.004,max(max(d.r,d.g),max(d.b,d.a)));}
    gl_FragColor=vec4(tinta,smoothstep(0.,5.,n)*fuerza);
    #include <colorspace_fragment>
  }`,
};

const redondo = m => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <clipping_planes_fragment>', 'if(length(gl_PointCoord-.5)>.5)discard;\n#include <clipping_planes_fragment>'); }; return m; };

export class Escena {
  constructor(lienzo, alMover) {
    this.r = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, alpha: true, preserveDrawingBuffer: true });
    this.r.setPixelRatio(Math.min(devicePixelRatio, 2)); this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap; this.r.autoClear = false;
    this.lienzo = lienzo; this.s = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(24, 1, .1, 60);
    this.dibujo = 'color'; this.cebolla = false; this.verArco = false; this.f = 0; this.camara = 'frente';
    this.hemi = new THREE.HemisphereLight(0xffffff, 0xd6c6c2, 2); this.s.add(this.hemi);
    const sol = this.sol = new THREE.DirectionalLight(0xfff1e6, 2.6); sol.position.set(-2.6, 4, 5); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -.0006; sol.shadow.normalBias = .012; sol.shadow.radius = 5;
    Object.assign(sol.shadow.camera, { left: -2.5, right: 2.5, top: 2.5, bottom: -2.5, near: .5, far: 14 }); this.s.add(sol, sol.target);
    const contra = new THREE.DirectionalLight(0xdcecff, 1); contra.position.set(3, 2.5, -4); this.s.add(contra);
    this.o = new OrbitControls(this.cam, lienzo); this.o.enableDamping = false; this.o.enablePan = true; this.o.minDistance = 1.2; this.o.maxDistance = 14;
    this.o.addEventListener('start', () => { this.camara = 'libre'; alMover(); }); this.o.addEventListener('change', () => this.pide());
    this.rt = new THREE.WebGLRenderTarget(4, 4, { magFilter: THREE.NearestFilter, minFilter: THREE.NearestFilter });
    this.trazo = new THREE.ShaderMaterial({ ...TRAZO, uniforms: { mapa: { value: this.rt.texture }, px: { value: new THREE.Vector2() }, tinta: { value: new THREE.Color() }, fuerza: { value: 1 } }, transparent: true, depthTest: false, depthWrite: false });
    this.hoja = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.trazo); this.hoja.frustumCulled = false; this.sHoja = new THREE.Scene(); this.sHoja.add(this.hoja); this.plana = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.silueta = new THREE.MeshBasicMaterial(); this.malla = new THREE.MeshBasicMaterial({ wireframe: true, transparent: true, opacity: .45 });
    this.arco = new THREE.Group(); this.arco.renderOrder = 10; this.arco.visible = false; this.s.add(this.arco);
    this.colores(); new ResizeObserver(() => this.mide()).observe(lienzo.parentElement); this.mide();
  }
  colores() {
    const [papel, grafito, futuro, pasado] = resolveColors(['--semantic-color-bg-secondary', '--semantic-color-text-primary', '--semantic-color-primary-strong', '--semantic-color-secondary-strong']);
    this.c = Object.fromEntries(Object.entries({ papel, grafito, futuro, pasado }).map(([k, v]) => [k, new THREE.Color(v)]));
    this.silueta.color.copy(this.c.grafito); this.malla.color.copy(this.c.grafito); this.trazaArco(); this.pide();
  }
  mide() { const c = this.lienzo.parentElement; const w = c.clientWidth, h = c.clientHeight; if (!w || !h || this.grabando) return; this.tam(w, h); if (this.m && this.p) this.dibuja(); else this.pide(); }
  tam(w, h) { this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.encuadra(); const p = this.r.getDrawingBufferSize(new THREE.Vector2()); this.rt.setSize(p.x, p.y); this.trazo.uniforms.px.value.set(1 / p.x, 1 / p.y).multiplyScalar(this.r.getPixelRatio() * .8); }

  async carga(url, datos, vigente = () => true) {
    const g = await new GLTFLoader().loadAsync(url); if (!vigente()) return false;
    if (this.m) { this.s.remove(this.m); this.m.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); o.userData.id.dispose(); } }); }
    this.m = g.scene; this.datos = datos; this.mix = new THREE.AnimationMixer(this.m); this.clips = g.animations; this.accion = null; this.piezas = []; let k = 0;
    const caja = new THREE.Box3(), cara = new THREE.Box3(), t = new THREE.Box3(); this.m.updateMatrixWorld(true);
    this.m.traverse(o => {
      if (!o.isMesh) return;
      o.frustumCulled = false; o.castShadow = o.receiveShadow = true; k++;     // la caja de three incluye los morphs a tope: no sirve para encuadrar
      o.userData.id = new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB((k * .381966) % 1 * .8 + .1, (k * .7548777) % 1 * .8 + .1, (k * .5698403) % 1 * .8 + .1, THREE.LinearSRGBColorSpace), side: THREE.DoubleSide });
      let a = o, fino = false, cabeza = false, pelo = false; while (a) { fino ||= SIN_LINEA.test(a.name); cabeza ||= a.name === 'head'; pelo ||= /^hair/.test(a.name); a = a.parent; }
      o.userData.fino = fino; o.userData.mat = o.material; this.piezas.push(o);
      t.setFromBufferAttribute(o.geometry.attributes.position).applyMatrix4(o.matrixWorld); caja.union(t); if (cabeza && !pelo) cara.union(t);
    });
    this.s.add(this.m); const mide = c => ({ centro: c.getCenter(new THREE.Vector3()), tam: c.getSize(new THREE.Vector3()) }); this.cajas = { todo: mide(caja), cara: mide(cara.isEmpty() ? caja : cara) }; this.encuadra(); return true;
  }
  plano(p) { this.p = p; this.mix.stopAllAction(); const c = this.clips.find(c => c.name === p.id); this.accion = c ? this.mix.clipAction(c).play() : null; this.f = 0; }
  coloca(f) { if (this.accion) { this.accion.time = f / this.datos.fps; this.mix.update(0); } this.m.updateMatrixWorld(true); }
  ve(f) { this.f = f; this.trazaArco(); this.pide(); }

  encuadra(id = this.camara) {
    this.camara = id; if (!this.cajas || id === 'libre') return;
    const [giro, sube, zoom] = { frente: [0, .04, 1.22], tres: [-.6, .08, 1.22], perfil: [-Math.PI / 2, .02, 1.22], cara: [0, 0, 1.28] }[id], { centro, tam } = this.cajas[id === 'cara' ? 'cara' : 'todo'];
    const alto = Math.max(tam.y, Math.max(tam.x, tam.z) / this.cam.aspect) * zoom, d = alto / 2 / Math.tan(THREE.MathUtils.degToRad(this.cam.fov / 2)) + (id === 'cara' ? tam.z / 2 : 0), c = centro;
    this.o.target.copy(c); this.cam.position.set(c.x + Math.sin(giro) * d, c.y + Math.sin(sube) * d, c.z + Math.cos(giro) * d); this.o.update(); this.pide();
  }
  haceArco() {                              // se crea una vez: materiales nuevos en cada fotograma obligarian a recompilar
    const op = { vertexColors: true, depthTest: false, transparent: true }, geo = n => new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)).setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3), 3)), g = geo(25);
    this.arco.add(new THREE.Line(g, new THREE.LineBasicMaterial(op)), new THREE.Points(g, redondo(new THREE.PointsMaterial({ ...op, size: 7, sizeAttenuation: false }))), new THREE.Points(geo(1), redondo(new THREE.PointsMaterial({ ...op, size: 12, sizeAttenuation: false }))));
    this.arco.children.forEach(o => { o.renderOrder = 10; o.frustumCulled = false; });
  }
  trazaArco() {
    if (!this.p?.nariz || !this.verArco) return;
    if (!this.arco.children.length) this.haceArco();
    const N = this.p.nariz, a = Math.max(0, this.f - 12), b = Math.min(N.length - 1, this.f + 12), [l, , p] = this.arco.children.map(o => o.geometry);
    const pon = (g, i, f, c) => { g.attributes.position.setXYZ(i, ...N[f]); g.attributes.color.setXYZ(i, c.r, c.g, c.b); };
    for (let f = a; f <= b; f++) pon(l, f - a, f, f < this.f ? this.c.pasado : f > this.f ? this.c.futuro : this.c.grafito);
    pon(p, 0, this.f, this.c.grafito); l.setDrawRange(0, b - a + 1); for (const g of [l, p]) g.attributes.position.needsUpdate = g.attributes.color.needsUpdate = true;
  }
  pide() { this.sucio = true; }
  viste(q) { for (const o of this.piezas) { o.material = q(o); } }
  calco(f, tinta, fuerza) {
    this.coloca(f); const arco = this.arco.visible; this.arco.visible = false; for (const o of this.piezas) { o.material = o.userData.id; o.visible = !o.userData.fino; }
    this.r.shadowMap.autoUpdate = false;   // apagar las sombras del todo obligaria a rehacer los materiales en cada fotograma
    this.r.setRenderTarget(this.rt); this.r.setClearColor(0, 0); this.r.clear(); this.r.render(this.s, this.cam); this.r.setRenderTarget(null); this.r.shadowMap.autoUpdate = true;
    for (const o of this.piezas) o.visible = true; this.arco.visible = arco;
    this.trazo.uniforms.tinta.value.copy(tinta); this.trazo.uniforms.fuerza.value = fuerza; this.r.render(this.sHoja, this.plana);
  }
  dibuja() {
    if (!this.m) return; this.sucio = false; const r = this.r, n = this.p.fin - this.p.inicio;
    r.setRenderTarget(null); r.setClearColor(this.c.papel, this.grabando && !this.sinPapel ? 1 : 0); r.clear();   // en pantalla el papel es CSS y se ven las perforaciones
    this.coloca(this.f); this.arco.visible = false;
    if (this.dibujo !== 'linea') { this.viste(o => this.dibujo === 'silueta' ? this.silueta : this.dibujo === 'malla' ? this.malla : o.userData.mat); r.render(this.s, this.cam); }
    if (this.cebolla) for (const d of CEBOLLA) if (this.f + d >= 0 && this.f + d <= n) this.calco(this.f + d, d < 0 ? this.c.pasado : this.c.futuro, 1);
    if (this.dibujo === 'linea') this.calco(this.f, this.c.grafito, 1);
    if (this.verArco) { this.coloca(this.f); this.arco.visible = true; const v = this.m.visible; this.m.visible = false; r.shadowMap.autoUpdate = false; r.render(this.s, this.cam); r.shadowMap.autoUpdate = true; this.m.visible = v; }
    if (this.cebolla || this.dibujo === 'linea') this.coloca(this.f);
  }
  // Cara en reposo y sin fondo, para la lista de personajes. Deja la camara y el dibujo como estaban.
  async retrato() {
    const a = { f: this.f, camara: this.camara, dibujo: this.dibujo, cebolla: this.cebolla, verArco: this.verArco }, p = this.cam.position.clone(), t = this.o.target.clone();
    Object.assign(this, { camara: 'cara', dibujo: 'color', cebolla: false, verArco: false, sinPapel: true });
    try { return await this.aTamano(160, 160, async ve => ve(0).toDataURL('image/webp', .85)); }
    finally { Object.assign(this, a, { sinPapel: false }); if (a.camara === 'libre') { this.o.target.copy(t); this.cam.position.copy(p); this.o.update(); } else this.encuadra(); this.ve(a.f); }
  }
  // Dibuja a un tamano fijo, sin depender de la ventana, y devuelve la pantalla a como estaba.
  async aTamano(w, h, tarea) {
    const pr = this.r.getPixelRatio(); this.grabando = true; this.r.setPixelRatio(1); this.tam(w, h);
    try { return await tarea(f => { this.f = f; this.trazaArco(); this.dibuja(); return this.lienzo; }); } finally { this.grabando = false; this.r.setPixelRatio(pr); this.mide(); }
  }
}
