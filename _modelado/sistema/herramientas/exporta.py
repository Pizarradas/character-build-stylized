# Lo llama exporta.ps1, un Blender por personaje. Trabaja sobre una copia: no guarda nada en personajes.blend
import bpy, sys, os, time, json
sys.dont_write_bytecode = True
sistema, salida, n, completo = sys.argv[sys.argv.index("--") + 1:][:4]; sys.path.insert(0, sistema); t = time.time()
import personajes as P


def para(x): print("MAL " + json.dumps(x, ensure_ascii=True), flush=True); os._exit(4)


for m in P.en_escena():
    if m != n: P.quitar(m, False)
if n not in P.en_escena():
    try: P.crear(n, con_copia=False)
    except Exception as e: para({"crear": str(e)})
if v := P.al_dia(n): para({"anticuado": v, "solucion": f'en Blender, P.actualiza("{n}"), guarda y repite'})
# lo que ya esta en la linea de tiempo se exporta tal cual, con sus retoques; solo se anade lo que falte
hay = P._reg(n)["tramos"]
if "toma" not in hay:
    if P.ficha(n).get("toma") and P.ficha(n).get("gestos") and n != "vera": P._gestos().en_tiempo(n, P.ficha(n)); P.toma(n)
    else: P.ensayo(n)
elif bpy.data.objects[n + "_root"].get("ensayo"): [P.toma(n, t) for t in P.tomas() if t not in hay]
if "estres" not in hay: P.estres(n)
mal = P.comprueba(n, completo=completo == "1")
if mal: para(mal)
x = P.web(n, salida); print(f"HECHO {x['mb']} MB, {x['fotogramas']} fotogramas, error {x['error_max']}, {round(time.time() - t)} s", flush=True)
