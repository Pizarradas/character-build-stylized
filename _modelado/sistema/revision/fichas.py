# Revisa los datos antes de construir: campos, controles y tomas mal escritos se aceptaban en silencio y no hacian nada
import difflib
CAMPOS_=set("""desc piel labio iris pelo ceja_color pestanas barba_color peinado peinado_op cuello orejas ceja escala arrugas barba bigote barba_grosor gafas pos craneo E labios pestanas_ver cuenca ojeras parpado parpado_inf canto nariz parpado_tono
 ceja_recta ceja_plana ceja_fuera ceja_forma menton raya_radio rabillo iris_tam raya brillo ceja_radios oreja rubor marcas camiseta traje forma extra vuelo cuello_atras voz vida gestos toma poses""".split())
def huella_voz_(T): return [T["fin"],*([x["f"],x["texto"],x.get("ritmo"),x.get("tono",0),x.get("volumen",1),x.get("acentos",[])] for x in T["frases"])]
def voz_vieja_(T,h):
    """la voz grabada no es la de estas frases (texto, sitio, ritmo, tono, volumen o acentos)"""
    return [x["texto"] for x in h.get("frases",[])]!=[x["texto"] for x in T["frases"]] or ("huella" in h and h["huella"]!=huella_voz_(T))
OBLIGA_=("desc","piel","labio","iris","pelo","E")
OTROS_=set("up low roll roll_inf yaw pitch ojo int ext arco ceno iris parpado ceja".split())      # controles que no son claves de forma de la matriz
GRUPOS_T_=("parpados","mirada","ojos","cejas","boca"); MANDAN_=("ojos","parpados","cejas","boca","cabeza","cuerpo"); ESTRES_T_=(301,600)
def cerca_(x,L):
    p=difflib.get_close_matches(str(x),[str(y) for y in L],1,.6); return f"; ¿querías decir «{p[0]}»?" if p else ""
def controles_():
    """claves de forma de todas las piezas de la matriz; vacio si la matriz no esta en la escena"""
    C={k.name.split(".")[0] for o in bpy.data.objects if o.name.startswith("base_") and o.data and getattr(o.data,"shape_keys",None) for k in o.data.shape_keys.key_blocks[1:]}
    return C|OTROS_ if C else set()
def _con(G,C,donde): return [f"{donde}: no existe el control «{k}»"+cerca_(k.split(".")[0],C) for k in G if C and k.split(".")[0] not in C]
def valida_ficha_(c,C,peinados):
    e=[f"no existe el campo «{k}»"+cerca_(k,CAMPOS_) for k in c if k not in CAMPOS_]
    if c.get("peinado") and c["peinado"] not in peinados: e.append(f"no existe el peinado «{c['peinado']}»"+cerca_(c["peinado"],peinados)+"; hay: "+", ".join(sorted(peinados)))
    e+=_con(c.get("E",{}),C,"E")
    for g,G in c.get("gestos",{}).items(): e+=_con(G,C,f"gesto «{g}»")
    if c.get("toma"):
        e+=["toma: "+x for x in valida_toma_(c["toma"],c.get("gestos",{}),C)]; i=c["toma"].get("inicio",101); f=14+20*len(c.get("gestos",{}))
        if c.get("gestos") and f>=i: e.append(f"los gestos ocupan hasta el fotograma {f} y la toma empieza en el {i}: se pisan; pon `inicio` en {f//50*50+51} o más")
    return e
def valida_toma_(T,gestos,C):
    e=[f"falta `{k}`" for k in("fin","cara") if k not in T]
    if e: return e
    G={**gestos,**T.get("gestos",{})}; N=T["fin"]
    for g,x in T.get("gestos",{}).items(): e+=_con(x,C,f"gesto «{g}»")
    for x in T["cara"]:
        d=f"cara f{x.get('f')}"
        if not 0<=x.get("f",-1)<=N: e.append(f"{d}: fuera de la toma (0–{N})")
        if x.get("g") and x["g"] not in G: e.append(f"{d}: no existe el gesto «{x['g']}»"+cerca_(x["g"],G))
        e+=[f"{d}: `solo` no admite «{k}»"+cerca_(k,GRUPOS_T_) for k in x.get("solo",[]) if k not in GRUPOS_T_]+_con(x.get("mas",{}),C,d)
    for x in T.get("cuerpo",[]):
        d=f"cuerpo f{x.get('f')}"; e+=[f"{d}: no existe «{k}»"+cerca_(k,("cabeza","cuello","torso","estira","sube")) for k in x if k not in("f","cabeza","cuello","torso","estira","sube")]
        if not 0<=x.get("f",-1)<=N: e.append(f"{d}: fuera de la toma (0–{N})")
    for x in T.get("compases",[]):
        if x.get("manda") and x["manda"] not in MANDAN_: e.append(f"compás «{x.get('nombre')}»: `manda` no admite «{x['manda']}»"+cerca_(x["manda"],MANDAN_)+"; hay: "+", ".join(MANDAN_))
        if not 0<=x.get("f",-1)<=N: e.append(f"compás «{x.get('nombre')}»: fuera de la toma (0–{N})")
    if T.get("frases"):
        if voz_vieja_(T,T.get("habla",{})): e.append("las frases han cambiado desde que se grabó la voz, o no se ha grabado; repite P.voz")
    return e
def pisan_(L):
    """L: [(nombre, inicio, fin)] de tomas sueltas que conviven en la misma linea de tiempo"""
    L=sorted([*L,("la prueba de estrés",*ESTRES_T_)],key=lambda x:x[1]); return [f"«{a[0]}» ({a[1]}–{a[2]}) y «{b[0]}» ({b[1]}–{b[2]}) se pisan en la línea de tiempo; cambia `inicio`" for a,b in zip(L,L[1:]) if b[1]<=a[2]+8]
