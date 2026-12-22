# Una toma = plano actuado que encadena gestos. Campo `toma` de la ficha; los fotogramas se cuentan desde `inicio`
GRUPOS_=("parpados","mirada","ojos","cejas","boca")
def toma(n,c,T=None):
    T=T or c["toma"]; FR=T.get("habla",{}).get("frases",[]); calla=lambda f:not any(k["claves"][0][0]<=f<=k["claves"][-1][0] for k in FR); i0=T.get("inicio",101); G={**c.get("gestos",{}),**T.get("gestos",{})}; E=c.get("E",{})
    toca={k for g in G.values() for k in g}|{k for x in T["cara"] for k in x.get("mas",{})}
    if FR: toca|=BOCA_|{k for x in T["frases"] for k in x.get("animo",{})}
    limpia_tramo(n,i0-1,i0+T["fin"]+6)
    for x in T["cara"]:
        g=G[x["g"]] if x.get("g") else {}; q=x.get("fuerza",1); H={}
        for k,v in g.items(): b=E.get(k,E.get(k.split(".")[0],DEF_.get(k.split(".")[0],0))); H[k]=b+(v-b)*q
        for k,v in x.get("mas",{}).items():
            if "." not in k: [H.pop(k+s,None) for s in(".L",".R")]
            H[k]=v
        d={**T.get("desfase",{}),**x.get("desfase",{})} if not x.get("solo") else {}
        if x.get("solo"): d={k:None for k in GRUPOS_ if k not in x["solo"]}
        if d.get("cejas",0) is not None: d["cejas."+T.get("ceja_tarda","R")]=(d.get("cejas") or 0)+1      # las dos cejas nunca llegan a la vez
        if not calla(x["f"]+(d.get("boca") or 0)): d["boca"]=None          # mientras habla, la boca es de la frase
        aplica(n,c,H,1.0,i0+x["f"],toca,d)
    if FR: habla(n,c,T,i0,toca)
    if i0>8:                                                # la zona de gestos, antes de la toma, se queda con el cuerpo en reposo
        for f in(1,i0-7): postura(n,f,None,cabeza=(0,0,0),cuello=(0,0,0),torso=(0,0,0),estira=1,sube=0)
    for x in T.get("cuerpo",[]): postura(n,i0+x["f"],T.get("retraso",{"cuello":1,"torso":2}),**{k:v for k,v in x.items() if k!="f"})
    vida(n,c,T,i0); return i0,i0+T["fin"]
