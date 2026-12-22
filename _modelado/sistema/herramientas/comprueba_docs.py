"""Comprueba la documentacion contra el codigo: python herramientas/comprueba_docs.py   Sale con 1 si algo no cuadra. No cambia nada."""
import ast, os, re, sys

SIS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAIZ = os.path.dirname(os.path.dirname(SIS)); mal = []
FUERA = {".git", "copias", "laminas", "_archivo", "vendor", "node_modules", "salida", "modelos", "__pycache__", "fonts"}


def lee(*p):
    with open(os.path.join(*p), encoding="utf-8") as f: return f.read()


def ancla(t): return re.sub(r"[^\w\- ]", "", t.strip().lower()).replace(" ", "-")


# 1. funciones publicas <-> docs/referencia.md
F = {x.name: [a.arg for a in x.args.args] for x in ast.parse(lee(SIS, "personajes.py")).body if isinstance(x, ast.FunctionDef) and not x.name.startswith("_")}
D = {m[1]: m[2] for m in re.finditer(r"^\| `P\.(\w+)\((.*?)\)` \|", lee(RAIZ, "docs", "referencia.md"), re.M)}
mal += [f"referencia.md: falta P.{x}" for x in F if x not in D] + [f"referencia.md: P.{x} ya no existe" for x in D if x not in F]
for x in F.keys() & D.keys():
    a = [y.split("=")[0].strip() for y in re.split(r",\s*(?![^\[]*\])", D[x]) if y.strip() and "*" not in y]
    if a != F[x]: mal.append(f"referencia.md: P.{x} recibe {F[x]}, no {a}")
# 2. campos de la ficha <-> LEEME.md
L = lee(SIS, "LEEME.md"); C = re.search(r'CAMPOS_=set\("""(.*?)"""', lee(SIS, "revision", "fichas.py"), re.S)[1].split()
mal += [f"LEEME.md: falta el campo `{c}`" for c in C if f"`{c}`" not in L and f'`"{c}"' not in L and c != "poses"]
# 3. funciones que se nombran, enlaces y rutas personales
for d, ds, fs in os.walk(RAIZ):
    ds[:] = [x for x in ds if x not in FUERA]
    for f in fs:
        if not f.endswith((".md", ".py", ".js", ".mjs", ".json", ".html", ".scss", ".cmd", ".ps1")): continue
        t = lee(d, f); q = os.path.relpath(os.path.join(d, f), RAIZ)
        if m := re.search(r"[A-Z]:\\+(Users|Mi unidad)\b|/home/\w+|[\w.]+@gmail", t):
            if f != os.path.basename(__file__): mal.append(f"{q}: ruta o dato personal «{m[0]}»")
        if not f.endswith(".md"): continue
        for b in re.findall(r"```mermaid\n(.*?)```", t, re.S):             # 4. diagramas: archivos y clases que nombran
            for r in sorted(set(re.findall(r"\b(?:matriz|partes|revision|extras|herramientas|js)/\w+\.\w+", b))):
                if not any(os.path.exists(os.path.join(x, *r.split("/"))) for x in (SIS, os.path.join(RAIZ, "cast"))): mal.append(f"{q}: un diagrama nombra {r}, que no existe")
            mal += [f"{q}: un diagrama usa la clase {k} sin definirla" for k in sorted(set(re.findall(r":::(\w+)", b)) - set(re.findall(r"classDef (\w+)", b)))]
        if f != "CHANGELOG.md": mal += [f"{q}: P.{x} no existe" for x in sorted(set(re.findall(r"\bP\.([a-z_]\w*)", t)) - F.keys())]
        for e in re.findall(r"\]\((?!https?:|mailto:)([^)\s]+)\)", re.sub(r"```.*?```", "", t, flags=re.S)):
            r, _, h = e.partition("#"); r = os.path.normpath(os.path.join(d, r)) if r else os.path.join(d, f)
            if not os.path.exists(r): mal.append(f"{q}: enlace roto {e}")
            elif h and h not in {ancla(x) for x in re.findall(r"^#+ (.+)$", lee(r), re.M)}: mal.append(f"{q}: no hay apartado #{h}")
print("\n".join(mal) if mal else "Documentacion al dia."); sys.exit(bool(mal))
