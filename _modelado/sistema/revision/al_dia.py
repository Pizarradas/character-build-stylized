# De que version salio cada cosa. Dos huellas por personaje, en <n>_root["al_dia"]:
#   hecho   = lo que se uso para hacerlo (ficha, codigo, matriz, tomas). Si ya no coincide con los archivos, esta anticuado.
#   piezas y tramos = como quedo (mallas y claves de animacion). Si ya no coincide con la escena, lo ha retocado alguien a mano.
import ast, hashlib
CONSTRUYE_=("cara","piezas","mechones","pestanas","seguir","acople","vinculos","esqueleto"); ANIMA_=("gestos","toma","habla","vida","esqueleto")
NO_FICHA_=("desc","pos","gestos","toma","voz","vuelo"); NO_TOMA_=("nombre","compases","adrede"); POSAN_=("eye.","lid-","gaze","glint")      # su sitio lo mueven los gestos


def _redondo(x):
    if isinstance(x,dict): return {str(k):_redondo(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [_redondo(v) for v in x]
    return round(float(x),3)+0. if isinstance(x,(int,float)) and not isinstance(x,bool) else x
def huella_(x): return hashlib.md5(x if isinstance(x,bytes) else json.dumps(_redondo(x),sort_keys=True).encode()).hexdigest()[:10]
def codigo_(*rel,peinado=None):
    """huella de lo que hace el codigo: ni comentarios ni espacios. De los peinados (p_*) solo cuenta el propio y los que use"""
    r=[]
    for f in rel:
        with open(_p(f),encoding="utf-8") as a: B=ast.parse(a.read()).body
        PE={x.name:x for x in B if isinstance(x,ast.FunctionDef) and x.name.startswith("p_")} if f=="partes/persona.py" else {}; usa,cola=set(),["p_"+str(peinado)]
        while cola:
            q=cola.pop()
            if q in PE and q not in usa: usa.add(q); cola+=[y.id for y in ast.walk(PE[q]) if isinstance(y,ast.Name)]
        r+=[ast.dump(x) for x in B if not (isinstance(x,ast.FunctionDef) and x.name in PE and x.name not in usa) and not (isinstance(x,ast.Expr) and isinstance(x.value,ast.Constant))]
    return huella_("|".join(r).encode())
def _malla(d,k=None):
    q=d.vertices if k is None else k.data; a=np.empty(len(q)*3,np.float32); q.foreach_get("co",a); return (np.round(a,4)+0.).astype(np.float32).tobytes()


def base_():
    """huellas de lo que construye la matriz"""
    m=[_malla(bpy.data.objects[o].data) for o in("source_head","source_head-sockets") if o in bpy.data.objects]
    return dict(matriz=huella_([codigo_(*sorted("matriz/"+f for f in os.listdir(_p("matriz")) if f.endswith(".py"))),*map(huella_,m)]),limites=codigo_("partes/limites.py"))
def hecho_(n,c,viva,reg_base):
    """huellas de lo que construye al personaje, segun los archivos de ahora"""
    x=[f"extras/{c['extra']}.py"] if c.get("extra") else []; x+=["partes/poses.py"] if c.get("poses") else []
    r=dict(ficha=huella_({k:v for k,v in c.items() if k not in NO_FICHA_}),construccion=codigo_("partes/persona.py",*(f"partes/{p}.py" for p in CONSTRUYE_),*x,peinado=c.get("peinado")),
        matriz=huella_([reg_base.get("matriz")]),cuello=codigo_("partes/herencia.py"),limites=codigo_("partes/limites.py"))
    if c.get("vuelo") is not None: r["pelo"]=huella_([c["vuelo"],codigo_("partes/vuelo.py")])
    if c.get("poses"): return r
    cod=codigo_(*(f"partes/{p}.py" for p in ANIMA_)); tope=[json.loads(bpy.data.objects[f"{n}_brow.{L}"].get("tope") or "{}") for L in "LR"]; cara=[c.get("E"),tope,c.get("brillo"),c.get("parpado_inf")]
    G=viva.get("gestos") or {}; r["t:gestos"]=huella_([cod,cara,list(G),G]); r["t:estres"]=huella_([codigo_("partes/estres.py","partes/gestos.py","partes/esqueleto.py"),cara])
    for t,Q in {"toma":viva.get("toma"),**viva.get("tomas",{})}.items():
        if not Q: continue
        g={**G,**Q.get("gestos",{})}; us={x["g"] for x in Q["cara"] if x.get("g")}
        r["t:"+t]=huella_([cod,cara,{k:v for k,v in Q.items() if k not in(*NO_TOMA_,"gestos")},{k:g.get(k) for k in us},sorted({k for x in g.values() for k in x})])
    return r


def piezas_(n):
    """huella de la forma de cada pieza"""
    r={}
    for o in del_dueno(n):
        p=o.name[len(n)+1:]; d=o.data
        if p=="root" or p.startswith("hair-rig"): continue
        L=[o.type.encode()]
        if o.type=="MESH":
            sk=d.shape_keys; L.append(_malla(d)); L+=[k.name.encode()+_malla(d,k) for k in sorted(sk.key_blocks[1:],key=lambda k:k.name) if k.name!="iris"] if sk else []
        elif o.type=="CURVE": L.append(repr([[round(v,4)+0. for v in(*q.co[:3],q.radius)] for s in d.splines for q in(s.bezier_points if s.type=="BEZIER" else s.points)]+[round(d.bevel_depth,4)]).encode())
        elif o.type=="ARMATURE": L.append(repr([(b.name,[round(v,4)+0. for v in(*b.head_local,*b.tail_local)]) for b in d.bones]).encode())
        ad=o.animation_data                                                 # lo que se anima o sigue a un controlador cambia con el fotograma
        if not p.startswith(POSAN_) and not(ad and(ad.action or len(ad.drivers))): L.append(repr([round(v,4)+0. for v in(*o.location,*o.rotation_euler,*o.scale)]).encode())
        for m in getattr(d,"materials",None) or []:
            q=m and m.node_tree and next((x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"),None)
            if q: L.append(repr([round(v,3) for v in q.inputs["Base Color"].default_value]).encode())
        r[p]=huella_(b"|".join(L))
    return r
def rangos_(n,viva):
    """{tramo: (primer fotograma, ultimo)} de lo que puede haber en la linea de tiempo"""
    r={}
    if viva.get("gestos"): r["gestos"]=(1,14+20*len(viva["gestos"]))
    for t,Q in {"toma":viva.get("toma"),**viva.get("tomas",{})}.items():
        if Q: r[t]=(Q.get("inicio",101)-1,Q.get("inicio",101)+Q["fin"]+6)
    e=json.loads(bpy.data.objects[n+"_root"].get("estres") or "null")
    if e: r["estres"]=(e["inicio"],e["fin"])
    return r
def tramos_(n,viva):
    """huella de las claves de cada tramo. El pelo no cuenta: se recalcula solo"""
    K=[]
    for o in del_dueno(n):
        if o.name.startswith(n+"_hair-rig"): continue
        for a in(o,getattr(o.data,"shape_keys",None) if o.data else None):
            if a and a.animation_data and a.animation_data.action: K+=[(o.name,f.data_path,f.array_index,round(q.co.x,2),round(q.co.y,3)+0.) for l in a.animation_data.action.layers for s in l.strips for b in s.channelbags for f in b.fcurves for q in f.keyframe_points]
    K.sort(); r={}
    for t,(a,b) in rangos_(n,viva).items():
        q=[k for k in K if a<=k[3]<=b]
        if q and(t!="gestos" or any("_brow" in k[0] for k in q)): r[t]=huella_(repr(q).encode())
    return r
