"""Generador de personajes. En Blender:
    import sys; sys.path.insert(0, r"<carpeta>\\_modelado\\sistema"); import personajes as P
    P.lista()   P.ficha_nueva("noa", desde="priya")   P.crear("noa")   P.crear("noa", rehacer=True)   P.quitar("noa")   P.ordenar()   P.revisar()
"""
import bpy, bmesh, math, json, random, os, time, contextlib
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

AQUI = os.path.dirname(os.path.abspath(__file__))
COPIAS = os.path.join(os.path.dirname(AQUI), "copias")


def codigo(rel):
    r = os.path.join(AQUI, *rel.split("/"))
    with open(r, encoding="utf-8") as f: return compile(f.read(), rel, "exec")


def _p(rel): return os.path.join(AQUI, *rel.split("/"))
def _lee(rel):
    with open(_p(rel), encoding="utf-8") as f: return json.load(f)


exec(codigo("nombres.py"))                             # dueno, pieza, coloca, purga, revisa_nombres...


def _ns(**k):
    """Espacio de nombres limpio para cada construccion: nada se arrastra de un personaje a otro."""
    n = dict(bpy=bpy, bmesh=bmesh, math=math, json=json, random=random, np=np, Vector=Vector, Matrix=Matrix, Euler=Euler, BVHTree=BVHTree, KDTree=KDTree,
             codigo=codigo, pieza=pieza, dueno=dueno, del_dueno=del_dueno, casa=casa, coloca=coloca, __builtins__=__builtins__)
    n.update(k); return n


def copia(etiqueta):
    os.makedirs(COPIAS, exist_ok=True); b = os.path.splitext(os.path.basename(bpy.data.filepath))[0] or "sin_titulo"
    r = os.path.join(COPIAS, f"{b}_{time.strftime('%Y%m%d-%H%M%S')}_{etiqueta}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=r, copy=True); return r


def _ruta(n): return os.path.join(AQUI, "fichas", n + ".json")
def ficha(n):
    if not os.path.exists(_ruta(n)): raise FileNotFoundError(f"no hay ficha de '{n}'{_ns_datos()['cerca_'](n, fichas())}. Hay: {', '.join(fichas())}")
    with open(_ruta(n), encoding="utf-8") as f: return json.load(f)


def _ns_datos():
    ns = _ns(); exec(codigo("revision/fichas.py"), ns); return ns


def _hay(n):
    """para y lo dice claro si el personaje no esta en la escena"""
    if n + "_root" not in bpy.data.objects: ficha(n); raise RuntimeError(f"{n} no está en la escena; ponlo con P.crear(\"{n}\")")


def _peinados():
    import re
    with open(_p("partes/persona.py"), encoding="utf-8") as f: return set(re.findall(r"def p_(\w+)", f.read()))


def fichas(): return sorted(x[:-5] for x in os.listdir(os.path.join(AQUI, "fichas")) if x.endswith(".json"))
def en_escena(): return sorted(dueno(o.name) for o in bpy.data.objects if o.name.endswith("_root") and dueno(o.name) not in FIJOS)
def lista(): return {n: ("en escena" if n in en_escena() else "solo ficha") + " - " + ficha(n).get("desc", "") for n in fichas()}


def _valida(n):
    import re
    if not re.fullmatch(r"[a-z][a-z0-9]*", n) or n in FIJOS: raise ValueError(f"'{n}': usa solo minusculas sin acentos ni guiones, y no {FIJOS}")


def ficha_nueva(n, desde="priya", **cambios):
    """Crea fichas/<n>.json a partir de otra. `cambios` sustituye campos; E y craneo se mezclan."""
    _valida(n)
    if os.path.exists(_ruta(n)): raise FileExistsError(f"ya hay ficha de {n}")
    f = ficha(desde); f.pop("pos", None); f.pop("extra", None)
    d = _ns_datos(); e = d["valida_ficha_"]({**cambios}, d["controles_"](), _peinados())
    if e: raise ValueError("; ".join(e))
    for k, v in cambios.items(): f[k] = {**(f.get(k) or {}), **v} if k in ("E", "craneo") and v else v
    with open(_ruta(n), "w", encoding="utf-8") as a: a.write(_json(f))
    return _ruta(n)


def _json(f): return "{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in f.items()) + "\n}\n"


def _hueco():
    """Primer sitio libre de la rejilla de personajes (filas de 4)."""
    oc = [o.location for o in bpy.data.objects if o.name.endswith("_root")]
    i = 0
    while True:
        p = Vector((-5.0 * (i // 4), 5.5 + 3.0 * (i % 4), 0))
        if all((p - q).length > 1.5 for q in oc): return p
        i += 1


def _sin_modo():
    if bpy.context.mode != "OBJECT": raise RuntimeError("Sal del modo Edicion antes")


# ── Al dia ─────────────────────────────────────────────
_ANOTA = []                                             # si una orden llama a otra, solo la de fuera escribe el registro


def _dia():
    ns = _ns(os=os, _p=_p); exec(codigo("revision/al_dia.py"), ns); return ns


def _reg(n):
    o = bpy.data.objects.get("base_face" if n == "base" else n + "_root"); return json.loads(o["al_dia"]) if o and o.get("al_dia") else {}


def _tocado(n, d, viva, reg):
    """piezas y tramos que ya no estan como los dejo el sistema"""
    P_, T_ = d["piezas_"](n), d["tramos_"](n, viva); a, b = reg.get("piezas", {}), reg.get("tramos", {})
    return {x for x in {*P_, *a} if P_.get(x) != a.get(x)} | set(reg.get("retocado", [])), {t for t in T_ if t in b and T_[t] != b[t]} | {t for t in reg.get("a_mano", []) if t in T_}


@contextlib.contextmanager
def _anota(n, *hecho, nuevo=False):
    """envuelve lo que cambia a un personaje: apunta con que version se ha hecho, sin confundirlo con un retoque a mano"""
    if n in FIJOS or n + "_root" not in bpy.data.objects and not nuevo: yield; return
    if _ANOTA: _ANOTA[-1].update(hecho); yield; return
    d = _dia(); reg = {} if nuevo else _reg(n); pz, tr = _tocado(n, d, _viva(n), reg) if reg else (set(), set()); _ANOTA.append(set(hecho))
    try: yield
    except BaseException: _ANOTA.pop(); raise
    h = _ANOTA.pop()
    if reg or nuevo: _sella(n, d, reg, h, pz, tr)


def _sella(n, d, reg, h=None, pz=(), tr=()):
    """h: lo que se acaba de hacer; None = todo"""
    v = _viva(n); H = d["hecho_"](n, ficha(n), v, _reg("base")); Z = d["tramos_"](n, v); ya = reg.get("hecho", {}); q = {}
    for k, x in H.items():
        if k.startswith("t:") and k[2:] not in Z: continue
        if h is None or k in h or k not in ya: q[k] = x
        else: q[k] = ya[k]
    puesto = {k[2:] for k in h or () if k.startswith("t:")}
    bpy.data.objects[n + "_root"]["al_dia"] = json.dumps(dict(hecho=q, piezas=d["piezas_"](n), tramos=Z, retocado=sorted(pz), a_mano=sorted(set(tr) - puesto)), ensure_ascii=False)


_QUE = dict(ficha="la ficha ha cambiado y el personaje no se ha rehecho", construccion="el código que lo construye ha cambiado", matriz="la matriz es más nueva que el personaje", cuello="el código que coloca el cuello ha cambiado", limites="las correcciones (partes/limites.py) han cambiado", pelo="el campo `vuelo` o el código del pelo ha cambiado")


def _viejo(n):
    """claves del registro que no coinciden con los archivos de ahora; None = no hay registro"""
    d = _dia(); reg = _reg(n)
    if not reg: return None
    H = d["base_"]() if n == "base" else d["hecho_"](n, ficha(n), _viva(n), _reg("base")); return [k for k, x in reg.items() if H.get(k) != x] if n == "base" else [k for k, x in reg["hecho"].items() if k in H and H[k] != x]


def al_dia(n=None):
    """Que se ha quedado anticuado: cambios en fichas, tomas, correcciones o matriz que aun no han llegado a la escena. {} = todo al dia. No cambia nada; lo arregla P.actualiza()."""
    if n: _hay(n)
    r = {}; b = _viejo("base")
    if b is None: r["matriz"] = ["no se sabe de qué versión es: P.da_por_bueno()"]
    elif b: r["matriz"] = ["ha cambiado " + ("matriz/ o la cabeza original" if "matriz" in b else "partes/limites.py") + " y no se ha vuelto a construir: P.actualiza()"]
    for m in [n] if n else [x for x in en_escena() if x in fichas()]:
        v = _viejo(m)
        if v is None: r[m] = [f"no se sabe de qué versión es: P.da_por_bueno(\"{m}\"), o P.crear(\"{m}\", rehacer=True)"]
        elif v: r[m] = [(_QUE[k] if k in _QUE else f"«{k[2:]}» ha cambiado y en la línea de tiempo sigue la versión anterior") + f": P.actualiza(\"{m}\")" for k in v]
    return r


def retoques(n=None):
    """Lo que no esta como lo dejo el sistema: piezas cambiadas o anadidas a mano y tramos de animacion con claves movidas. No es un error: P.actualiza no lo pisa sin permiso."""
    r = {}; d = _dia()
    for m in [n] if n else [x for x in en_escena() if x in fichas()]:
        _hay(m); reg = _reg(m)
        if reg and any(q := _tocado(m, d, _viva(m), reg)): r[m] = {k: sorted(x) for k, x in zip(("piezas", "animacion"), q) if x}
    return r


def da_por_bueno(n=None):
    """Declara que lo que hay en la escena corresponde a los archivos de ahora, sin rehacer nada. Para personajes sin registro o cambios de codigo que no les afectan. Conserva la lista de retoques."""
    if n: _hay(n)
    d = _dia(); b = bpy.data.objects["base_face"]
    if not n or not _reg("base"): b["al_dia"] = json.dumps(d["base_"]())
    for m in [n] if n else [x for x in en_escena() if x in fichas()]: reg = _reg(m); _sella(m, d, reg, None, *(_tocado(m, d, _viva(m), reg) if reg else ()))


def _pon(n, T_):
    """vuelve a poner esos tramos de la linea de tiempo, y solo esos"""
    R = bpy.data.objects[n + "_root"]; v = _viva(n); de = R.get("ensayo"); c = _adapta(n, de) if de else ficha(n); G = _gestos()
    with _anota(n, *("t:" + t for t in T_)):
        if "gestos" in T_ and c.get("gestos"): G.en_tiempo(n, c)
        if "toma" in T_ and c.get("toma"): G.toma(n, c)
        for t in T_:
            if t in v["tomas"]: G.toma(n, c, v["tomas"][t])
        if "estres" in T_: G.estres(n, ficha(n))
        pelo(n); nombra_datos(del_dueno(n))
    _vigila(n)


def actualiza(n=None, pierde_retoques=False, con_copia=True):
    """Pone al dia lo que diga P.al_dia(), y solo eso: voz, matriz, personajes y animacion, en ese orden. Guarda antes una copia.
    Lo que obligaria a perder retoques a mano no lo toca y lo devuelve en `pendiente`; con pierde_retoques=True lo rehace. No guarda el .blend."""
    _sin_modo()
    if n: _hay(n)
    d = _ns_datos(); VZ = [t for t in tomas() if _lee(f"tomas/{t}.json").get("frases") and d["voz_vieja_"](_lee(f"tomas/{t}.json"), _lee(f"tomas/{t}.habla.json") if os.path.exists(_p(f"tomas/{t}.habla.json")) else {})]
    if not VZ and not al_dia(n): return {}
    if con_copia: copia("antes_actualizar")
    sc = bpy.context.scene; fr = sc.frame_current; pre = sc.use_preview_range, sc.frame_preview_start, sc.frame_preview_end; r, pend = {}, {}
    for t in VZ: voz(t); r.setdefault("voz", []).append(t)
    b = _viejo("base") or []
    if "matriz" in b: rehacer_matriz(False); r["matriz"] = ["reconstruida"]
    elif b: esquina("base"); hereda_ojos("base"); hereda_cejas("base"); bpy.data.objects["base_face"]["al_dia"] = json.dumps(_dia()["base_"]()); r["matriz"] = ["correcciones"]
    for m in [n] if n else [x for x in en_escena() if x in fichas()]:
        v = _viejo(m); H = []
        if v is None: pend[m] = al_dia(m)[m]; continue
        if {"ficha", "construccion"} & {*v}:
            q = retoques(m).get(m)
            if q and not pierde_retoques: pend[m] = [_QUE[k] for k in v if k in ("ficha", "construccion")] + [f"rehacerlo perdería: {', '.join(sum(q.values(), []))}. Si no importa: P.actualiza(\"{m}\", pierde_retoques=True)"]
            else:
                R = bpy.data.objects[m + "_root"]; de = R.get("ensayo"); T_ = list(_reg(m)["tramos"]); sitio = R.location.copy(); crear(m, rehacer=True, con_copia=False); bpy.data.objects[m + "_root"].location = sitio; H.append("rehecho")
                if de: bpy.data.objects[m + "_root"]["ensayo"] = de
                if T_: _recupera(m, de, T_)
                r[m] = H; continue
        if {"matriz", "cuello"} & {*v} or "limites" in v and ficha(m).get("poses"): hereda(m, cuello="cuello" in v); H.append("matriz" if "matriz" in v else "cuello" if "cuello" in v else "correcciones")
        elif "limites" in v: limites(m); H.append("correcciones")
        if "pelo" in v: pelo(m, rehace=True); H.append("pelo")
        T_ = [k[2:] for k in _viejo(m) if k.startswith("t:")]; a = set(retoques(m).get(m, {}).get("animacion", [])) if not pierde_retoques else set()
        if a & {*T_}: pend.setdefault(m, []).append(f"tienen claves movidas a mano y no se han tocado: {', '.join(sorted(a & {*T_}))}. Si no importa: P.actualiza(\"{m}\", pierde_retoques=True)")
        if T_ := [t for t in T_ if t not in a]: _pon(m, T_); H += T_
        if H: r[m] = H
    sc.use_preview_range, sc.frame_preview_start, sc.frame_preview_end = pre; sc.frame_set(fr)
    if {"matriz", "correcciones"} & {x for k, L in r.items() if k != "matriz" for x in L}: print('P.actualiza: ha cambiado la malla; repasa con P.comprueba(completo=True)')
    return {**r, **({"pendiente": pend} if pend else {})}


def _recupera(n, de, T_):
    """tras rehacer un personaje: lo que llevaba en la linea de tiempo"""
    R = bpy.data.objects[n + "_root"]; c = _adapta(n, de) if de else {**ficha(n), "tomas": _sueltas(n)}; G = _gestos()
    with _anota(n, *("t:" + t for t in T_)):
        if de and "gestos" in T_: G.en_tiempo(n, c)
        if de and "toma" in T_: G.toma(n, c)
        for t in T_:
            if t in c["tomas"]: G.toma(n, c if de else ficha(n), c["tomas"][t])
        if "estres" in T_: G.estres(n, ficha(n))
        pelo(n); nombra_datos(del_dueno(n))
    _vigila(n)


def quitar(n, con_copia=True):
    """Retira un personaje entero de la escena. La ficha se queda."""
    _sin_modo(); _valida(n)
    obs = del_dueno(n)
    if not obs: return 0
    if con_copia: copia("antes_quitar_" + n)
    for o in obs: bpy.data.objects.remove(o)
    C = bpy.data.collections.get("CH-" + n)
    for c in ([*C.children_recursive, C] if C else []):
        if not todos(c): bpy.data.collections.remove(c)   # si dentro hay algo ajeno, se respeta
    purga(n); return len(obs)


def crear(n, rehacer=False, con_copia=True):
    """Construye el personaje desde su ficha y la matriz. Si ya existe, exige rehacer=True: se pierden los retoques a mano."""
    _sin_modo(); _valida(n); c = ficha(n)
    if n in en_escena() and not rehacer: raise RuntimeError(f"{n} ya esta en la escena; usa rehacer=True (se pierden sus retoques a mano)")
    d = _ns_datos(); e = d["valida_ficha_"](c, d["controles_"](), _peinados() | {str(c.get("peinado"))} if c.get("extra") else _peinados())
    if not c.get("poses"): e += [f"falta el campo obligatorio «{k}»" for k in d["OBLIGA_"] if k not in c] + (["«vuelo» necesita un «peinado»"] if c.get("vuelo") is not None and not c.get("peinado") and not c.get("extra") else [])
    if e: raise ValueError(f"la ficha de {n} tiene errores y no se ha tocado nada:\n  - " + "\n  - ".join(e))      # antes de quitar al que hay
    ruta = copia("antes_crear_" + n) if con_copia else None
    try: return _monta(n, c)
    except Exception as x:
        quitar(n, False); purga(n); raise RuntimeError(f"no se ha podido construir {n} ({type(x).__name__}: {x}). Lo que quedaba a medias se ha retirado" + (f"; la copia de antes está en {ruta}" if ruta else "")) from x


def _monta(n, c):
    with _anota(n, nuevo=True): return _construye(n, c)


def _construye(n, c):
    vl = bpy.context.view_layer; act = vl.objects.active; act = act.name if act else None; fr = bpy.context.scene.frame_current
    sitio = bpy.data.objects[n + "_root"].location.copy() if n + "_root" in bpy.data.objects else None; quitar(n, False)
    C = casa(n); ns = _ns(PER=n, col=C, FICHA=c)
    exec(codigo("partes/persona.py"), ns)
    if c.get("extra"): exec(codigo(f"extras/{c['extra']}.py"), ns)
    CT = ns["banco"](n, c) if c.get("poses") else ns["persona"](n, c)
    CT.location = c["pos"] if c.get("pos") else sitio or _hueco()
    if not c.get("poses"): ns["ajustes"](n, c, CT)
    if "despues" in ns: ns["despues"](n, CT)
    if c.get("camiseta"): ns["camiseta"](n, c, CT)
    if c.get("traje"): ns["traje"](n, c, CT)
    if c.get("rubor"): ns["rubor"](n, c, CT)
    if c.get("menton"): ns["menton"](n, c, CT)
    if c.get("marcas"): ns["marcas"](n, c, CT)
    vl.update(); ns["seguir"](n)
    if c.get("craneo") is not None: ns["craneo"](n, c["craneo"])
    if c.get("forma"): ns["forma"](n, c["forma"])
    vl.update(); F = bpy.data.objects[n + "_face"]; fs = ns.get("FRAMES", ())
    ns["cejas"](F, n, fs); ns["mirada"](n, fs)
    if not c.get("poses") and (c.get("ceja_forma") or not c.get("ceja_radios")):      # de serie: ceja asentada y con puntas redondas
        ns["ceja_ajustada"](n, {"ceja_forma": [[0, .45], [.05, .95], [.35, 1.1], [.8, .72], [1, .2]], **c}, CT)
    if not c.get("poses"): limites(n)
    if c.get("gestos"): _gestos().en_tiempo(n, c)
    _gestos().esqueleto(n)
    if not c.get("poses"): ns2 = _ns(); exec(codigo("partes/limites.py"), ns2); ns2["cuello_ropa"](n)      # necesita el esqueleto
    if c.get("toma"): _gestos().toma(n, c)
    if c.get("poses"): hereda_ojos(n); hereda_cejas(n)                     # el banco de poses no pasa por `limites`
    if not c.get("poses"): esquina(n)                                      # otra vez: ya con el tamano final de los parpados
    pelo(n)
    coloca(n); comparte(); nombra_datos(del_dueno(n)); purga(n)
    bpy.context.scene.frame_set(fr); vl.update()
    if act and act in vl.objects: vl.objects.active = vl.objects[act]
    return len(del_dueno(n))


def _gestos():
    import types
    m = types.SimpleNamespace(); ns = _ns()
    for p in ("gestos", "esqueleto", "habla", "vida", "toma", "estres"): exec(codigo(f"partes/{p}.py"), ns)
    for k in ("aplica", "en_tiempo", "esqueleto", "postura", "toma", "estres"): setattr(m, k, ns[k])
    return m


def gesto(n, g=None, fuerza=1.0, **extra):
    """Pone una expresion de la ficha (campo `gestos`), o un diccionario de controles. Sin nombre, vuelve al reposo. fuerza: 0.5 la suaviza, 1.3 la exagera."""
    _hay(n); c = ficha(n); d = _ns_datos(); L = c.get("gestos", {})
    if isinstance(g, str) and g not in L: raise ValueError(f"{n} no tiene el gesto '{g}'{d['cerca_'](g, L)}. Tiene: {', '.join(L) or 'ninguno'}")
    G = {} if g is None else dict(g if isinstance(g, dict) else L[g]); G.update(extra); e = d["_con"](G, d["controles_"](), "gesto")
    if e: raise ValueError("; ".join(e))
    R = bpy.data.objects[n + "_root"]; antes = [k for k in R.get("gesto_toca", "").split(",") if k]; todos_ = {k for g_ in c.get("gestos", {}).values() for k in g_}
    _gestos().aplica(n, c, G, fuerza, None, {*antes, *todos_}); R["gesto_toca"] = ",".join(sorted(G)); return G      # lo que movio el gesto anterior vuelve a su sitio


def gestos(n):
    """{expresion: fotograma} de un personaje."""
    return {g: 1 + 20 * i for i, g in enumerate(["reposo", *ficha(n).get("gestos", {})])}


def postura(n, f=None, **h):
    """Cabeza, cuello y torso: P.postura("vera", cabeza=[giro, cabeceo, ladeo], cuello=[..], torso=[..], estira=1.05). Con f= lo guarda en ese fotograma. Sin nada, vuelve al reposo."""
    _hay(n); _gestos().postura(n, f, **(h or dict(cabeza=[0] * 3, cuello=[0] * 3, torso=[0] * 3, estira=1, sube=0))); bpy.context.view_layer.update()


def esqueleto(n):
    """Anade el esqueleto a un personaje que ya estaba en escena, sin rehacerlo."""
    _sin_modo()
    with _anota(n): _gestos().esqueleto(n); coloca(n); nombra_datos(del_dueno(n))


def toma(n, t=None):
    """Pone en la linea de tiempo el plano actuado de la ficha (campo `toma`), o una toma suelta (tomas/<t>.json), y limita a el la reproduccion."""
    _hay(n)
    with _anota(n, "t:" + (t or "toma")): return _toma(n, t)


def _toma(n, t):
    R = bpy.data.objects[n + "_root"]
    if t: X = _sueltas(n, t); c = ficha(n); T = X[t]
    else:
        c = ficha(n); T = c.get("toma")
        if not T: raise ValueError(f"la ficha de {n} no tiene `toma`. Tomas sueltas: " + ", ".join(tomas()) + f". Para probar la de otro: P.ensayo(\"{n}\")")
        if R.get("ensayo") not in (None, n): del R["ensayo"]               # deja de llevar la toma de otro
    d = _ns_datos(); e = d["valida_toma_"](T, c.get("gestos", {}), d["controles_"]())
    if e: raise ValueError(f"la toma '{t or 'toma'}' tiene errores y no se ha puesto:\n  - " + "\n  - ".join(e))
    a, b = _gestos().toma(n, c, T); pelo(n); nombra_datos(del_dueno(n)); s = bpy.context.scene; s.use_preview_range = True; s.frame_preview_start, s.frame_preview_end = a, b; s.frame_set(a); _vigila(n, t or "toma"); return a, b


def emociones():
    """Emociones con receta de actuacion para P.boceto: {emocion: que parte manda}."""
    ns = _ns(); exec(codigo("partes/emociones.py"), ns); return {k: v["manda"] for k, v in ns["EMOCIONES_"].items()}


def boceto(t, compases, nombre=None):
    """Escribe tomas/<t>.json con los 12 principios ya puestos, a partir de lo que siente el personaje: P.boceto("noticia", [("calma", 40), ("sorpresa", 45, 1), ("tristeza", 70, .6, "Lo entiende")]).
    Cada compas: (emocion, fotogramas[, fuerza 0-1[, nombre]]). Es el punto de partida: despues se afina a mano. No pisa una toma que ya exista."""
    _valida(t)
    if os.path.exists(_p(f"tomas/{t}.json")): raise FileExistsError(f"ya hay una toma '{t}'")
    ns = _ns(); exec(codigo("partes/emociones.py"), ns); L = [_lee(f"tomas/{x}.json") for x in tomas()]; i = max([1101] + [x["inicio"] + x["fin"] for x in L]); T = ns["boceto_"](nombre or t.capitalize(), compases, (i // 50 + 1) * 50 + 1)
    fila = lambda v: "[\n    " + ",\n    ".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n  ]" if isinstance(v, list) and v and isinstance(v[0], dict) else json.dumps(v, ensure_ascii=False)
    with open(_p(f"tomas/{t}.json"), "w", encoding="utf-8") as f: f.write("{\n" + ",\n".join(f"  {json.dumps(k)}: {fila(v)}" for k, v in T.items()) + "\n}\n")
    return _p(f"tomas/{t}.json")


def tomas():
    """Tomas sueltas (tomas/<id>.json): sirven para cualquier personaje."""
    return sorted(f[:-5] for f in os.listdir(_p("tomas")) if f.endswith(".json") and not f.endswith(".habla.json"))


def _toma_suelta(t):
    if t not in tomas(): raise FileNotFoundError(f"no hay toma '{t}'{_ns_datos()['cerca_'](t, tomas())}. Hay: {', '.join(tomas())}")
    return _lee(f"tomas/{t}.json")


def voz(t):
    """Graba la voz guia de una toma con `frases` (voz de Windows, sin internet) y deja tomas/<id>.wav, <id>-grave.wav y <id>.habla.json. Repetir si cambian las frases."""
    import subprocess, tempfile, wave
    ns = _ns(); [exec(codigo(f"partes/{p}.py"), ns) for p in ("gestos", "toma", "habla")]
    T = _toma_suelta(t); sr, fps, R = 16000, 24, []
    if not T.get("frases"): raise ValueError(f"la toma '{t}' no tiene `frases`: no hay nada que decir")
    tmp = tempfile.mkdtemp(); PS = _p("herramientas/voz.ps1")
    if PS.startswith("\\\\"): import shutil; PS = shutil.copy(PS, tmp)
    for reg, tono in (("", 0), ("-grave", -35)):
        A = np.zeros(int((T["fin"] + 1) / fps * sr), np.int32)
        for i, x in enumerate(T["frases"]):
            b = os.path.join(tmp, f"{t}{reg}{i}")
            with open(b + ".xml", "w", encoding="utf-8") as f: f.write(f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="es-ES"><voice name="Microsoft Helena Desktop"><prosody rate="{x.get("ritmo", "-10%")}" pitch="{x.get("tono", 0) + tono:+d}%">{x["texto"]}</prosody></voice></speak>')
            r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", PS, "-ssml", b + ".xml", "-salida", b], capture_output=True, text=True, creationflags=0x08000000)
            if not os.path.exists(b + ".json"): raise RuntimeError("La voz de Windows no responde: " + r.stderr[-300:])
            with wave.open(b + ".wav") as w: s = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.int32)
            h = sr // 100; rms = np.sqrt((s[:len(s) // h * h].reshape(-1, h).astype(float) ** 2).mean(1)); on = np.nonzero(rms > rms.max() * .04)[0]; a, z = on[0] * h, (on[-1] + 1) * h
            p = int(x["f"] / fps * sr); u = s[a:z]; m = min(len(u), len(A) - p); A[p:p + m] += (u[:m] * x.get("volumen", 1)).astype(np.int32)
            if reg: continue
            J = json.load(open(b + ".json", encoding="utf-8")); V = [v for v in J["visemas"] if v[1]]; t0, t1 = V[0][0], V[-1][0] + V[-1][2]; esc = (z - a) / sr / (t1 - t0); seg = lambda q: (q - t0) * esc      # lo que dice Windows, encajado en el sonido real
            en = [rms[min(len(rms) - 1, max(0, int((a / sr + seg(v[0]) + v[2] * esc / 2) * 100)))] / rms.max() for v in V]; W = J["palabras"] + [[1e9, ""]]; ac = set()
            for q in range(len(W) - 1):
                if W[q][1].lower() in [y.lower() for y in x.get("acentos", [])]:
                    I = [k for k, v in enumerate(V) if W[q][0] - .01 <= v[0] < W[q + 1][0] - .01 and v[1] in (1, 2, 3, 4, 6, 7, 8)]
                    I = [k for k in I if not (V[k][1] in (6, 7) and k + 1 in I)]; p_ = W[q][1].lower()      # la i y la u de un diptongo no llevan el golpe
                    if I: ac.add(I[-2] if len(I) > 1 and p_[-1] in "aeiouns" else I[-1])
            R.append(dict(texto=x["texto"], dura=round((z - a) / sr * fps, 1), encaje=round(esc, 2), claves=ns["claves_habla"]([(x["f"] + seg(v[0]) * fps, v[1], float(e)) for v, e in zip(V, en)], ac, x["f"], x["f"] + (z - a) / sr * fps)))
        pico = abs(A).max() or 1
        with wave.open(_p(f"tomas/{t}{reg}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((A / pico * 26000).astype(np.int16).tobytes())
    with open(_p(f"tomas/{t}.habla.json"), "w", encoding="utf-8") as f: json.dump(dict(huella=_ns_datos()["huella_voz_"](T), frases=R), f, ensure_ascii=False)
    import shutil; shutil.rmtree(tmp); return [(x["texto"], x["dura"], x["encaje"], len(x["claves"])) for x in R]


def _traslado(n, de):
    """como pasar a los rasgos de `n` lo escrito para `de`: lo que depende de la cara (cejas, tamano de ojo, boca) se traslada como diferencia respecto a su reposo"""
    c, o = ficha(n), ficha(de); E, B = c.get("E", {}), o.get("E", {}); DEF = dict(ojo=1, parpado=1)
    REL = ("ojo", "int", "ext", "arco", "ceno", "roll", "comisura", "boca_estrecha")
    def pasa(g):
        r = {}
        for k, v in g.items():
            b = k.split(".")[0]
            if b.startswith(("r_", "n_")): continue                      # rasgos: son de cada uno
            e = lambda D: D.get(k, D.get(b, DEF.get(b, 0)))
            r[k] = round(e(E) + v - e(B), 3) if b in REL else v
        return r
    def cara(T, G):
        for x in T["cara"]:
            if x.get("mas"): x["mas"] = pasa(x["mas"])
            ya = {k.split(".")[0] for k in (*G.get(x.get("g"), {}), *x.get("mas", {}))}
            for k in ("yaw", "pitch"):                                   # si el plano no dice adonde mira, vale la mirada de `de`: la de reposo de `n` se colaba (Luna mira de lado)
                if n != de and k not in ya: x.setdefault("mas", {})[k] = B.get(k, 0)
    q = (.8 if c.get("vuelo") is not None else .55) if c.get("cuello_atras", 1) == 0 else 1                       # melena larga: menos cabeceo y ladeo, para que no atraviese el cuerpo
    def cuerpo(T):
        for x in T.get("cuerpo", []):
            if x.get("cabeza"): a, b_, d = x["cabeza"]; x["cabeza"] = [a, b_ * q, d * q]
    return c, o, pasa, cara, cuerpo


def _sueltas(n, solo=None):
    """Tomas de tomas/<id>.json sobre los rasgos de `n`. Cada una lleva los gestos del personaje para el que se escribio (campo `de`)."""
    r = {}
    for t in ([solo] if solo else tomas()):
        X = _toma_suelta(t); c, o, pasa, cara, cuerpo = _traslado(n, X.get("de", "vera")); h = _p(f"tomas/{t}.habla.json"); G = {**o.get("gestos", {}), **X.get("gestos", {})}; X["gestos"] = {k: pasa(g) for k, g in G.items()}; cuerpo(X)
        if os.path.exists(h): X["habla"] = _lee(f"tomas/{t}.habla.json"); X["registro"] = "-" + c["voz"] if c.get("voz") else ""
        cara(X, {**o.get("gestos", {}), **X["gestos"]}); r[t] = X
    return r


def _adapta(n, de):
    """Gestos y toma de `de` sobre los rasgos de `n`, y las tomas sueltas."""
    import copy
    c, o, pasa, cara, cuerpo = _traslado(n, de)
    if not o.get("toma") or not o.get("gestos"): raise ValueError(f"la ficha de {de} no tiene `gestos` y `toma` que ensayar")
    c["gestos"] = {k: pasa(g) for k, g in o["gestos"].items()}; T = c["toma"] = copy.deepcopy(o["toma"]); cara(T, o["gestos"]); cuerpo(T); c["tomas"] = _sueltas(n); return c


def _viva(n):
    """La ficha de `n` con lo que lleva de verdad en la linea de tiempo: su toma o la que ensaya, y solo las tomas sueltas que esten puestas."""
    de = bpy.data.objects[n + "_root"].get("ensayo"); c = _adapta(n, de) if de else {**ficha(n), "tomas": _sueltas(n)}
    c["tomas"] = {t: T for t, T in c["tomas"].items() if _puesta(n, T)}; return c


def ensayo(n, de="vera"):
    """Pone en la linea de tiempo de `n` los gestos y la toma de otro personaje. P.web(n) los lleva al visor. No cambia su ficha."""
    _hay(n); c = _adapta(n, de)
    with _anota(n, "t:gestos", "t:toma", *("t:" + t for t in c["tomas"])):
        G = _gestos(); G.en_tiempo(n, c); a, b = G.toma(n, c); [G.toma(n, c, T) for T in c["tomas"].values()]; bpy.data.objects[n + "_root"]["ensayo"] = de; pelo(n); nombra_datos(del_dueno(n))
    _vigila(n); return a, b


def repasa(n):
    """Repasa las tomas puestas en la linea de tiempo: la tecnica (mirada, parpadeos, voz, cuerpo) y los 12 principios. Dice que fotograma mirar. {} = nada que corregir. No cambia nada."""
    ns = _ns(); [exec(codigo(p), ns) for p in ("partes/vida.py", "revision/animacion.py", "revision/principios.py")]
    _hay(n); c = _viva(n); r = {}
    for t, T in {"toma": c.get("toma"), **c.get("tomas", {})}.items():
        if not T or not _puesta(n, T): continue
        a = ns["repasa_"](n, c, T) + [f"{ns['PRINCIPIOS_'][k]} · " + (f"f{f}: " if f is not None else "") + x for k, f, x in ns["principios_"](n, c, T)]; r.update({t: a} if a else {})
    return r


def _puesta(n, T):
    """la toma esta en la linea de tiempo (P.toma pone solo una; P.ensayo, todas)"""
    ad = bpy.data.objects[n + "_rig"].animation_data; i = T.get("inicio", 101)
    return bool(ad and ad.action and any(i <= q.co.x <= i + T["fin"] for l in ad.action.layers for s in l.strips for b in s.channelbags for f in b.fcurves for q in f.keyframe_points))


def _vigila(n, solo=None):
    """Toda toma que se pone o se exporta pasa por P.repasa. Avisa, no impide: lo hecho a proposito se declara en `adrede`."""
    r = {t: a for t, a in repasa(n).items() if solo in (None, t)}; bpy.data.objects[n + "_root"]["principios"] = json.dumps(r, ensure_ascii=False)
    for t, a in r.items(): print(f"P.repasa {n} / {t}:", *a, sep="\n  - ")
    return r


def labios(n=None, azar=60):
    """Prueba los labios en todos los gestos, vocales, poses de estres y `azar` bocas al azar. {} = correctos. No cambia nada. Unos segundos por personaje.
    Hace falta tras tocar matriz/labios.py o las formas de la boca, no por cada animacion: la correccion depende de lo que se abre la boca."""
    _sin_modo(); ns = _ns(BVHTree=BVHTree); [exec(codigo(p), ns) for p in ("partes/estres.py", "partes/habla.py", "revision/labios.py")]
    r = {}; PE = {k: g for k, g, _ in ns["ESTRES_"]}; PE.update({"vocal " + k: g for k, g in ns["VISEMAS_"].items()}); PE.update(ns["bocas_al_azar_"](azar)); PE.update({"gesto " + k: g for f in fichas() for k, g in ficha(f).get("gestos", {}).items()})
    for m in ([n] if n else en_escena()):
        o = bpy.data.objects.get(m + "_lip-up")
        if not o or o.hide_render: continue
        x = ns["prueba_labios_"](m, PE); r.update({m: x} if x else {})
    return r


def cejas(n=None):
    """Prueba las cejas en los gestos de la ficha, los de vera y dorian y las poses de estres: codos, cejas hundidas en la piel o despegadas. {} = correctas. Deja al personaje en reposo; conserva su animacion.
    Hace falta tras tocar cejas, frente o la matriz; no por cada animacion."""
    _sin_modo(); ns = _ns(); [exec(codigo(p), ns) for p in ("partes/estres.py", "revision/cejas.py")]; r = {}; sc = bpy.context.scene; f = sc.frame_current
    PE = {k: g for k, g, _ in ns["ESTRES_"] if {"int", "ext", "arco", "ceno"} & {x.split(".")[0] for x in g}}
    for m in ([n] if n else [x for x in en_escena() if x in fichas() and not ficha(x).get("poses")]):
        G = {"reposo": {}, **PE, **{f"gesto {d} {k}": g for d in ("vera", "dorian") if d in fichas() and d != m for k, g in _adapta(m, d)["gestos"].items()}, **{"gesto " + k: g for k, g in ficha(m).get("gestos", {}).items()}}
        AD = [(a.animation_data, a.animation_data.action, getattr(a.animation_data, "action_slot", None)) for o in del_dueno(m) for a in (o, getattr(o.data, "shape_keys", None)) if a and a.animation_data and a.animation_data.action]
        for a, _, _ in AD: a.action = None
        try: x = ns["prueba_cejas_"](m, G, gesto)
        finally:
            gesto(m, {})
            for a, c, z in AD:
                a.action = c
                if z: a.action_slot = z
            sc.frame_set(f)
        if x: r[m] = x
    return r


def parpados(n=None, azar=8):
    """Prueba parpados y pestanas en ojos cerrados, muy abiertos, girados, los gestos de la ficha y `azar` poses al azar. {} = correctos. Deja al personaje en reposo; conserva su animacion.
    Hace falta tras tocar cuencas, parpados, pestanas o el campo `ojo`; no por cada animacion. Lento: medio minuto por personaje."""
    _sin_modo(); ns = _ns(); [exec(codigo(p), ns) for p in ("partes/estres.py", "revision/parpados.py")]
    PE = {"cerrado": dict(up=-14, low=-12), "cerrado inclinado": dict(up=-14, low=-12, roll=-12), "cerrado triste": dict(up=-14, low=-12, roll=14), "susto": dict(up=70, low=-70), "arriba": dict(pitch=20, up=45)}
    PE.update({k: g for k, g, _ in ns["ESTRES_"] if {"up", "low"} & {x.split(".")[0] for x in g}}); PE.update(ns["ojos_al_azar_"](azar)); r = {}; sc = bpy.context.scene; f = sc.frame_current
    for m in ([n] if n else [x for x in en_escena() if x in fichas() and not ficha(x).get("poses")]):
        AD = [(a.animation_data, a.animation_data.action, getattr(a.animation_data, "action_slot", None)) for o in del_dueno(m) for a in (o, getattr(o.data, "shape_keys", None)) if a and a.animation_data and a.animation_data.action]
        for a, _, _ in AD: a.action = None
        try: x = ns["prueba_parpados_"](m, {**PE, **{"gesto " + k: g for k, g in ficha(m).get("gestos", {}).items()}}, gesto)
        finally:
            gesto(m, {})
            for a, c, z in AD:
                a.action = c
                if z: a.action_slot = z
        r.update({m: x} if x else {})
    sc.frame_set(f); return r


def limites(n):
    """Correcciones de animacion (encias, comisuras, tope de cejas, bigote, gafas) sobre el personaje montado, sin rehacerlo. Se puede repetir."""
    with _anota(n, "limites"): return _limites(n)


def _limites(n):
    ns = _ns(ficha_=lambda x: ficha(x) if x in fichas() else {}); exec(codigo("partes/limites.py"), ns)
    sc = bpy.context.scene; f = sc.frame_current; sc.frame_set(1)          # siempre sobre la pose neutra
    try: r = ns["limites"](n)
    finally: sc.frame_set(f)
    nombra_datos(del_dueno(n)); return r


def esquina(n):
    """Solo la esquina exterior del ojo y las ojeras (clave `o_suave`). Vale para la matriz ("base"), el banco de poses y los personajes. Se puede repetir."""
    ns = _ns(ficha_=lambda x: ficha(x) if x in fichas() else {}); exec(codigo("partes/limites.py"), ns)
    sc = bpy.context.scene; f = sc.frame_current; sc.frame_set(1)          # siempre sobre la pose neutra
    try:
        with _anota(n): return ns["ojeras"](n)
    finally: sc.frame_set(f)


def hereda_ojos(n):
    """Solo parpados y pestanas: malla lisa, grosor y sujecion de la pestana al borde de la piel con el ojo muy abierto. Vale para "base", `test` y los personajes. No toca animaciones. Se puede repetir."""
    _sin_modo(); ns = _ns(ficha_=lambda x: ficha(x) if x in fichas() else {}, BVHTree=BVHTree); exec(codigo("partes/limites.py"), ns)
    sc = bpy.context.scene; f = sc.frame_current; sc.frame_set(1)
    try:
        with _anota(n): r = dict(liso=ns["parpado_liso"](n), parpados=ns["parpados_finos"](n) if n != "base" else None, pestana=ns["pestana_abierta"](n))
    finally: sc.frame_set(f)
    return r


def hereda_cejas(n):
    """Solo cejas: cada gesto las dobla en arco y no en codo. Vale para "base", `test` y los personajes. No cambia el reposo ni toca animaciones. Se puede repetir."""
    _sin_modo(); ns = _ns(ficha_=lambda x: ficha(x) if x in fichas() else {}); exec(codigo("partes/limites.py"), ns)
    sc = bpy.context.scene; f = sc.frame_current; sc.frame_set(1)
    try:
        with _anota(n): return ns["cejas_suaves"](n)
    finally: sc.frame_set(f)


def hereda_boca(n):
    """Solo labios, dientes, lengua y formas de la boca de la matriz. P.hereda ya la incluye."""
    _sin_modo(); ns = _ns(ficha_=lambda x: ficha(x) if x in fichas() else {}); exec(codigo("partes/persona.py"), ns)
    with _anota(n): r = ns["hereda_boca"](n); exec(codigo("partes/limites.py"), ns); ns["comisuras"](n); bpy.context.view_layer.update(); return r


def hereda(n, cuello=True):
    """Pasa a un personaje ya montado lo nuevo de la matriz (claves que le falten y posicion del cuello) sin rehacerlo: conserva los retoques. Se puede repetir. En el banco de poses (`test`) solo cambia ojos, cejas y boca, para no borrarle la animacion."""
    _sin_modo(); _hay(n)
    with _anota(n, "matriz", "limites", *(["cuello"] if cuello or ficha(n).get("poses") else [])): return dict(boca=hereda_boca(n), cejas=hereda_cejas(n), ojos=hereda_ojos(n)) if n in fichas() and ficha(n).get("poses") else _hereda(n, cuello)


def _hereda(n, cuello):
    ns = _ns(); exec(codigo("partes/persona.py"), ns); r = dict(claves=ns["hereda_claves"](n)); r["boca"] = ns["hereda_boca"](n); r["cuello"] = round(ns["cuello_en_sitio"](n, ficha(n).get("cuello_atras", 1) if n in fichas() else 1), 3) if cuello else None
    r["limites"] = limites(n); bpy.context.view_layer.update(); return r


def pelo(n, rehace=False):
    """Movimiento propio del pelo largo (campo `vuelo` de la ficha). Calcula el vuelo a partir de la animacion de la cabeza que haya en la linea de tiempo y lo guarda en <n>_hair-rig. crear, toma, ensayo y estres ya lo llaman; a mano solo hace falta si se retocan claves de la cabeza o el campo `vuelo`."""
    _sin_modo(); from mathutils import Quaternion
    _hay(n); c = ficha(n)
    if c.get("vuelo") is None: return None
    ns = _ns(Quaternion=Quaternion, os=os, time=time); exec(codigo("partes/vuelo.py"), ns); exec(codigo("partes/rapido.py"), ns); exec(codigo("partes/web.py"), ns)
    ar = bpy.data.objects[n + "_rig"].data; ar.pose_position = "REST"; bpy.context.view_layer.update()       # se mide siempre con el esqueleto en reposo
    try:
        nuevo = rehace or n + "_hair-rig" not in bpy.data.objects
        with _anota(n, *(["pelo"] if nuevo else [])):
            if nuevo: ns["monta_vuelo"](n, c)
            f = ns["vuela"](n, c, sorted((p["inicio"], p["fin"]) for p in ns["_planos"](n, _viva(n)) if p["id"] != "pose"))
    finally: ar.pose_position = "POSE"; bpy.context.view_layer.update()
    coloca(n); nombra_datos(del_dueno(n)); return f


def estres(n):
    """Prueba de estres: 30 poses al limite (ojos, cejas, boca, cabeza) desde el fotograma 301. Devuelve {pose: fotograma}. P.web(n) la lleva al visor."""
    _hay(n)
    with _anota(n, "t:estres"): r = _gestos().estres(n, ficha(n)); pelo(n); nombra_datos(del_dueno(n)); return r


def web(n, carpeta=None, solo=None):
    """Exporta el personaje con sus animaciones (GLB + JSON) al visor CAST. Tarda alrededor de un minuto y Blender se queda quieto mientras tanto. No cambia la escena.
    solo=["tarta"]: prueba rapida con esos planos; sustituye al archivo entero, asi que los demas no se ven en CAST hasta exportar otra vez sin `solo`."""
    _sin_modo(); from mathutils import Quaternion
    _hay(n); ns = _ns(os=os, time=time, Quaternion=Quaternion); exec(codigo("partes/rapido.py"), ns); exec(codigo("partes/web.py"), ns)
    c = _viva(n); carpeta = carpeta or os.path.join(os.path.dirname(os.path.dirname(AQUI)), "cast", "modelos"); r = ns["web"](n, c, carpeta, solo); r["repaso"] = _vigila(n); r["al_dia"] = al_dia(n)
    for k, a in r["al_dia"].items(): print(f"P.al_dia {k}: se ha exportado algo anticuado", *a, sep="\n  - ")
    import shutil
    for t, T in c.get("tomas", {}).items():                              # la voz guia viaja con los modelos
        v = _p(f"tomas/{t}{T.get('registro') or ''}.wav")
        if T.get("registro") is not None and os.path.exists(v): os.makedirs(os.path.join(carpeta, "voz"), exist_ok=True); shutil.copyfile(v, os.path.join(carpeta, "voz", os.path.basename(v)))
    return r


def notas(n=None, ve=None):
    """Notas escritas en CAST: [{personaje, plano, f, blender, compas, texto}]. P.notas("vera", ve=0) lleva la linea de tiempo al fotograma de la primera y selecciona al personaje. Se borran en CAST."""
    S = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "cast", "salida"); L = []
    for m in [n] if n else fichas():
        r = os.path.join(S, f"notas-{m}.json")
        if not os.path.exists(r): continue
        with open(r, encoding="utf-8") as f: N = (json.load(f) or {}).get("notas", [])
        c = _viva(m) if m + "_root" in bpy.data.objects else {}; TT = {"toma": c.get("toma"), **c.get("tomas", {})}
        for x in sorted(N, key=lambda x: x["blender"]): K = [k for k in (TT.get(x["plano"]) or {}).get("compases", []) if k["f"] <= x["f"]]; L.append(dict(personaje=m, plano=x["plano"], f=x["f"], blender=x["blender"], compas=K[-1]["nombre"] if K else None, texto=x["texto"]))
    if ve is not None:
        if not L: raise ValueError("no hay notas")
        x = L[ve]; _sin_modo(); _hay(x["personaje"]); s = bpy.context.scene; s.frame_set(int(x["blender"])); [o.select_set(False) for o in bpy.context.selected_objects]; o = bpy.data.objects[x["personaje"] + "_face"]
        if o.visible_get(): o.select_set(True); bpy.context.view_layer.objects.active = o
        return x
    return L


def _suyo(n, x):
    """de un aviso de P.revisar, lo que toca a `n` (y a las tomas sueltas, que son de todos)"""
    if isinstance(x, dict): return {k: v for k, v in x.items() if k == n or k == "ficha " + n or k.startswith("toma")}
    return [v for v in x if n in str(v)] if isinstance(x, (list, tuple, set)) else x


def comprueba(n=None, completo=False):
    """Todo de una vez: P.revisar, P.repasa y P.al_dia y, con completo=True, tambien labios, cejas y parpados (un minuto por personaje). {} = correcto. Sin nombre, todos."""
    if n: _hay(n)
    v = revisar(); d = {"revisar": {k: y for k, x in v.items() if (y := _suyo(n, x))} if n else v}; M = [n] if n else [m for m in en_escena() if m in fichas() and not ficha(m).get("poses")]; d["repasa"] = {m: x for m in M if (x := repasa(m))}; d["al_dia"] = al_dia(n)
    if completo:
        for k, f in dict(labios=labios, cejas=cejas, parpados=parpados).items(): d[k] = {a: b for m in M for a, b in f(m).items()}
    return {k: x for k, x in d.items() if x}


def rehacer_matriz(con_copia=True):
    """Regenera la cabeza matriz desde matriz/*.py. Despues, P.actualiza() lleva el cambio a los personajes."""
    _sin_modo()
    if con_copia: copia("antes_matriz")
    exec(codigo("matriz/matriz.py"), _ns()); esquina("base"); hereda_ojos("base"); hereda_cejas("base"); coloca("base"); nombra_datos(del_dueno("base")); purga("base"); bpy.context.view_layer.update()
    bpy.data.objects["base_face"]["al_dia"] = json.dumps(_dia()["base_"]())


def ordenar():
    """Tras anadir piezas a mano: coloca cada <dueno>_<pieza> en su coleccion y bautiza sus datos. No borra nada."""
    ds = {dueno(o.name) for o in bpy.data.objects if "_" in o.name}
    ds = [d for d in ds if d in ("base", "source", "setup") or d.startswith("lib-") or d + "_root" in bpy.data.objects]
    for d in ds: coloca(d); nombra_datos(del_dueno(d))
    return revisa_nombres()


def revisar():
    """Fichas y tomas mal escritas + norma de nombres + cada personaje contra la matriz + valores invalidos. Vacio = correcto."""
    d = _ns_datos(); C, pe, da = d["controles_"](), _peinados(), {}
    for n in fichas(): e = d["valida_ficha_"](c := ficha(n), C, pe | {str(c.get("peinado"))} if c.get("extra") else pe); da.update({"ficha " + n: e} if e else {})
    S = _sueltas("vera") if "vera" in fichas() else {}
    for t, T in S.items(): e = d["valida_toma_"](T, {}, C); da.update({"toma " + t: e} if e else {})
    e = d["pisan_"]([(t, T["inicio"], T["inicio"] + T["fin"]) for t, T in S.items() if "fin" in T]); da.update({"tomas": e} if e else {})
    ns = _ns(PERSONAJES=en_escena(), FICHAS_={n: ficha(n) for n in fichas()}, CUENCA_FIJA=[n for n in en_escena() if n in fichas() and "o_ojo" in (ficha(n).get("cuenca") or {})]); exec(codigo("revision/contra_matriz.py"), ns); r = {k: v for k, v in ns["result"].items() if v}
    exec(codigo("revision/nan.py"), ns); v = [f"{o.name}: {d.data_path}" for o in bpy.data.objects for a in (o, getattr(o.data, "shape_keys", None) if o.data else None) if a and a.animation_data for d in a.animation_data.drivers if not (d.is_valid and d.driver.is_valid)]
    return {k: x for k, x in dict(datos=da, norma=revisa_nombres(), matriz=r, nan=ns["result"], drivers=v).items() if x}
