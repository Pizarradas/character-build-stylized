# Hablar. Una toma con `frases` lleva voz: P.voz(id) la graba con Windows y apunta que boca toca en cada fotograma (tomas/<id>.habla.json).
# Los valores se SUMAN a la boca en reposo de cada personaje: asi la misma frase sirve para una boca grande y para una diminuta.
VISEMAS_={"a":dict(mandibula=.80,boca_lados=.20,labio_alza=.15,labio_baja=.10),"e":dict(mandibula=.50,boca_lados=.45,comisura=.18,labio_alza=.22,labio_baja=.22),
 "i":dict(mandibula=.24,boca_lados=.60,comisura=.32,labio_alza=.32,labio_baja=.34),"o":dict(mandibula=.66,boca_estrecha=.62,l_morrito=.45),"u":dict(mandibula=.34,boca_estrecha=1.0,l_morrito=.85),
 "m":dict(mandibula=0,comisura=-.04),"f":dict(mandibula=.10,labio_alza=.40,d_alto=-.15),"t":dict(mandibula=.22,labio_alza=.16,labio_baja=.22,lengua_arriba=.9),
 "s":dict(mandibula=.10,boca_lados=.30,labio_alza=.30,labio_baja=.36,comisura=.12),"k":dict(mandibula=.30,labio_alza=.12,labio_baja=.14),"aire":dict(mandibula=.20,labio_alza=.10)}
SAPI_={1:"a",2:"a",3:"o",4:"e",5:"e",6:"i",7:"u",8:"o",9:"a",10:"o",11:"a",12:"k",13:"t",14:"t",15:"s",16:"s",17:"t",18:"f",19:"t",20:"k",21:"m"}
BOCA_={k for v in VISEMAS_.values() for k in v}
def claves_habla(ev,acentos,f0,fin):
    """ev: [(fotograma real, visema SAPI, fuerza 0-1)] de una frase -> [[fotograma, boca, fuerza]]. Primero el ritmo: la mandibula solo se abre del todo en los acentos."""
    V=[(t,SAPI_.get(v,"k"),e) for t,v,e in ev if v]; K=[[f0-4,"cierra",0],[f0-2,"aire",1]]
    vo=[(round(t-.4),b,1.0 if i in acentos else .42+.22*e) for i,(t,b,e) in enumerate(V) if b in "aeiou"]
    la=[(round(t-1),b) for t,b,_ in V if b in("m","f")]; out={}
    for f,b,q in vo:
        c=[x for x in out if abs(x-f)<2]                                  # diptongos y silabas pegadas: gana la mas abierta
        if c and max(out[x][1] for x in c)>=q: continue
        for x in c: del out[x]
        out[f]=(b,q)
    for i,(f,b) in enumerate(la):                                         # el golpe de voz manda: si una M lo pisa, la vocal se adelanta uno y la M espera
        g=next((x for x in(f,f+1) if out.get(x,("",0))[1]>=1),None)
        if g is not None: v=out.pop(g); [out.pop(x,None) for x in(f-1,f,f+1)]; out[f-1]=v; la[i]=(f+1,b)
    for f,b in la:                                                        # M, B, P: cerrada dos fotogramas y antes del sonido
        for x in(f,f+1): out[x]=(b,1.0)
    for t,b,_ in V:
        if b in("t","s","k"):
            f=round(t-.5)
            if all(abs(f-x)>=2 for x in out): out[f]=(b,.9)
    K+=[[f,b,round(q,2)] for f,(b,q) in sorted(out.items()) if f>f0-2]; u=max(K[-1][0]+2,round(fin)); return K+[[u,"cierra",.35],[u+3,"cierra",0]]
REDONDA_=("boca_estrecha","l_morrito")
def _vecinas(K,i,k):
    """redondez que una consonante hereda de las vocales de al lado: los labios ya van camino de la siguiente"""
    s=0
    for d in(-1,1):
        j=i+d
        while 0<=j<len(K) and abs(K[j][0]-K[i][0])<=5:
            if K[j][1] in "aeiou": s+=VISEMAS_[K[j][1]].get(k,0)*K[j][2]/2; break
            j+=d
    return .8*s
def habla(n,c,T,i0,toca):
    """guarda en la linea de tiempo la boca de cada frase; `animo` es lo que pone la emocion encima"""
    E=c.get("E",{}); e0=E.get("boca_estrecha",0)
    for fr,K in zip(T["frases"],T["habla"]["frases"]):
        for i_,(f,b,q) in enumerate(K["claves"]):
            G=dict(VISEMAS_["m"] if b=="cierra" else VISEMAS_[b])
            if b not in("a","e","i","o","u","cierra"):
                for k in REDONDA_:
                    x=_vecinas(K["claves"],i_,k)
                    if x: G[k]=max(G.get(k,0),x)
            ab=G.get("mandibula",0)*q*fr.get("abre",1); M={k:v*q for k,v in G.items()}; M["mandibula"]=min(1.1,ab)
            if b=="cierra": M["mandibula"]=.12*q
            for k,v in fr.get("animo",{}).items():
                if b in("m","f") and k.split(".")[0] in("mandibula","labio_alza","labio_baja","boca_lados","l_comisura"): continue      # M, B, P y F cierran de verdad, aunque grite
                M[k]=M.get(k,0)+v
            H={}
            for k in {x.split(".")[0] for x in M}:
                for z in((".L",".R") if any(k+l in D for l in(".L",".R") for D in(E,M)) else ("",)): H[k+z]=E.get(k+z,E.get(k,0))+M.get(k,0)+(M.get(k+z,0) if z else 0)
            if e0>.5: H["boca_estrecha"]=H.get("boca_estrecha",e0)-.45*min(1,ab)      # boca diminuta: al hablar fuerte se suelta un poco
            H["boca_estrecha"]=max(0,min(1.3,H.get("boca_estrecha",e0))) if e0 or "boca_estrecha" in H else 0
            aplica(n,c,H,1.0,i0+f,toca,{g:None for g in GRUPOS_ if g!="boca"})
