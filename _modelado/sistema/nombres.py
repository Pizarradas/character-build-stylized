"""Nombres, colecciones y limpieza. Unica fuente de la nomenclatura: <dueno>_<pieza>[.L|.R]"""
import bpy
FIJOS = ("base", "source", "setup", "shared")          # duenos que no son personajes
GRUPOS = (                                             # subcoleccion -> comienzos de pieza
    ("rig", ("rig", "gaze", "cranium", "shape", "shape-nose", "brow-taper", "brow-profile", "hair-root", "hair-profile", "hair-taper", "hair-rig", "hair-sway")),
    ("eyes", ("eye", "lid", "lash", "brow", "liner", "glint")),
    ("hair", ("hair", "beard", "moustache")),
    ("face", ("face", "nose", "lip", "teeth", "tongue", "ear", "neck", "line")),
    ("extras", ("",)))                                 # gafas, ropa y cualquier pieza nueva
COLOR = dict(rig="COLOR_08", eyes="COLOR_05", hair="COLOR_03", face="COLOR_01", extras="COLOR_06")
COMUNES = ("white", "dark", "mouth", "teeth", "gum", "tongue")


def dueno(nombre): return nombre.split("_", 1)[0]
def pieza(nombre): return nombre.split("_", 1)[1] if "_" in nombre else nombre
def grupo(nombre):
    p = pieza(nombre)
    return next(g for g, cs in GRUPOS if p.startswith(cs))


def col(nombre, padre=None, color=None):
    """Coleccion por nombre; la crea dentro de `padre` si no existe."""
    c = bpy.data.collections.get(nombre)
    if c is None:
        c = bpy.data.collections.new(nombre)
        (padre or bpy.context.scene.collection).children.link(c)
        if color: c.color_tag = color
    return c


def todos(c): return list(c.objects) + [o for q in c.children for o in todos(q)]
def del_dueno(d): return [o for o in bpy.data.objects if o.name.startswith(d + "_")]


def casa(d):
    """Coleccion principal de un dueno."""
    if d == "base": return col("BASE", color="COLOR_04")
    if d == "source": return col("SOURCES", color="COLOR_02")
    if d == "setup": return col("SETUP", color="COLOR_08")
    if d.startswith("lib-"): return col("HAIR-" + d[4:], col("HAIR", color="COLOR_03"))
    return col("CH-" + d, col("CHARACTERS", color="COLOR_05"))


def coloca(d):
    """Reparte las piezas de un dueno en sus subcolecciones. Conserva lo que estuviera oculto."""
    obs = del_dueno(d); oc = {o: o.hide_get() for o in obs}; C = casa(d); raiz = bpy.data.objects.get(d + "_root")
    for g in ("face", "eyes", "hair", "extras", "rig"):
        for o in obs:
            if o is raiz or d in ("source", "setup"): destino = C
            elif d.startswith("lib-"): destino = col(f"{C.name}_rig", C, COLOR["rig"]) if grupo(o.name) == "rig" else C
            elif grupo(o.name) == g: destino = col(f"{C.name}_{g}", C, COLOR[g])
            else: continue
            if list(o.users_collection) != [destino]:
                for q in list(o.users_collection): q.objects.unlink(o)
                destino.objects.link(o)
            if raiz and o is not raiz and o.parent is None: o.parent = raiz
    for o, h in oc.items():
        if o.name in bpy.context.view_layer.objects: o.hide_set(h)
    return C


def nombra_datos(obs):
    """Mallas, curvas, claves y acciones se llaman como su objeto (sin lado si la comparten dos)."""
    pares = []; vistos = set()
    for o in sorted(obs, key=lambda o: o.name):
        d = o.data
        if d and d.name_full not in vistos:
            vistos.add(d.name_full); n = o.name if d.users == 1 else o.name.removesuffix(".L").removesuffix(".R"); pares.append((d, n))
            sk = getattr(d, "shape_keys", None)
            if sk:
                pares.append((sk, n))
                if sk.animation_data and sk.animation_data.action: pares.append((sk.animation_data.action, n + "_keys"))
        if o.animation_data and o.animation_data.action: pares.append((o.animation_data.action, o.name))
    pares = [(d, n) for d, n in pares if d.name != n]
    for i, (d, _) in enumerate(pares): d.name = f"_tmp_{i}"
    for d, n in pares: d.name = n


def _firma(m):
    r = lambda v: round(v, 4) if isinstance(v, float) else [round(x, 4) for x in v] if hasattr(v, "__len__") and not isinstance(v, str) else v
    f = [r(m.diffuse_color), r(m.roughness), r(m.metallic)]
    if m.node_tree:
        for q in m.node_tree.nodes: f.append((q.type, [r(i.default_value) for i in q.inputs if hasattr(i, "default_value")]))
        f.append(len(m.node_tree.links))
    return repr(f)


def comparte():
    """Un solo material shared_* para lo que es identico en todos (dientes, lengua...). Si difiere, se queda el suyo."""
    n = 0
    for k in COMUNES:
        ms = [m for m in bpy.data.materials if pieza(m.name) == k and dueno(m.name) not in FIJOS]
        S = bpy.data.materials.get("shared_" + k)
        if S is None:
            g = {}
            for m in ms: g.setdefault(_firma(m), []).append(m)
            mejor = max(g.values(), key=len, default=[])
            if len(mejor) < 2: continue
            S = mejor[0]; S.name = "shared_" + k; ms.remove(S)
        f = _firma(S)
        for m in ms:
            if _firma(m) == f: m.user_remap(S); bpy.data.materials.remove(m); n += 1
    return n


def purga(solo=None):
    """`solo`: limita a un dueno. Quita los datos que no usa nadie (mallas, curvas, materiales, acciones). Respeta los protegidos con escudo."""
    q = []
    for _ in range(4):
        n = len(q)
        for k in ("meshes", "curves", "lattices", "armatures", "materials", "actions"):
            d = getattr(bpy.data, k)
            for x in list(d):
                if x.users == 0 and not x.use_fake_user and (solo is None or dueno(x.name) == solo): q.append(x.name); d.remove(x)
        if len(q) == n: break
    return q


def revisa_nombres():
    """Lista lo que se sale de la norma."""
    import re
    R = []; norma = re.compile(r"^[a-z0-9-]+_[a-z0-9]+(-[a-z0-9]+)*(\.[LR])?$")
    for o in bpy.data.objects:
        if not norma.match(o.name): R.append("nombre: " + o.name); continue
        C = casa(dueno(o.name)) if dueno(o.name) in FIJOS or bpy.data.objects.get(dueno(o.name) + "_root") or o.name.startswith("lib-") else None
        if C is None: R.append("sin dueno: " + o.name)
        elif o not in todos(C) or len(o.users_collection) != 1: R.append("mal colocado: " + o.name)
        if o.data and o.data.name not in (o.name, o.name[:-2]): R.append(f"dato: {o.name} > {o.data.name}")
    for m in bpy.data.materials:
        if "_" not in m.name or m.name[-4:-3] == ".": R.append("material: " + m.name)
    for k in ("meshes", "curves", "materials", "actions"):
        R += [f"sin usar ({k}): {x.name}" for x in getattr(bpy.data, k) if x.users == 0 and not x.use_fake_user]
    return R
