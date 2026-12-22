# Los 12 principios medidos sobre una toma ya puesta en la linea de tiempo. Lee las curvas; no mueve el fotograma ni cambia nada. Usa _curvas (partes/vida.py)
# principios_(n,c,T) -> [(clave, fotograma o None, aviso)]. Mide si el principio ESTA, no si la actuacion es buena: eso se mira en CAST
PRINCIPIOS_=dict(estirar="1 Estirar y encoger",anticipacion="2 Anticipación",escena="3 Puesta en escena",poses="4 Pose a pose",solapada="5 Acción solapada",lentas="6 Entradas y salidas lentas",arcos="7 Arcos",secundaria="8 Acción secundaria",ritmo="9 Ritmo",exageracion="10 Exageración",solido="11 Dibujo sólido",atractivo="12 Atractivo")
MANDA_=("ojos","parpados","cejas","boca","cabeza","cuerpo")
CARA_=dict(cejas=("int","ext","arco","ceno"),boca=("mandibula","comisura","mejilla","boca_lados","boca_lado","boca_estrecha","labio_sup","labio_alza","labio_baja","arruga"))
def mide_(n,T):
    """curvas de la toma sin la vida automatica: la respiracion y la deriva taparian lo que se ha animado"""
    O=bpy.data.objects; i0=T.get("inicio",101); N=T["fin"]; A=O[n+"_rig"]; FA=_curvas(A); FK=_curvas(O[n+"_face"].data.shape_keys); gr=math.degrees; X=range(-12,N+1); G=O[n+"_gaze.L"]; FG=_curvas(G); U={L:_curvas(O[f"{n}_lid-up.{L}"]) for L in "LR"}; D={L:_curvas(O[f"{n}_lid-low.{L}"]) for L in "LR"}; BR={L:_curvas(O[f"{n}_brow.{L}"].data.shape_keys) for L in "LR"}
    mods=[m for C in(FA,FK) for f in C.values() for m in f.modifiers if not m.mute]
    v=lambda C,p,i,f,d=0:C[p,i].evaluate(f) if (p,i) in C else d
    for m in mods: m.mute=True
    try:
        hu={}
        for k in("torso","neck","head"): R=A.data.bones[k].matrix_local.to_3x3(); hu[k]=(R,R.inverted())
        cab=[];hue=[];tor=[];est=[];oj=[];pa=[];ce=[];bo=[]
        for f in X:
            g=i0+f; M=Matrix.Identity(3)
            for k,(R,I) in hu.items():
                M=M@R@Euler([v(FA,f'pose.bones["{k}"].rotation_euler',i,g) for i in range(3)],"ZXY").to_matrix()@I
                if k=="torso": x=M@Vector((1,0,0)); y=M@Vector((0,1,0)); tor.append((gr(math.atan2(x.y,x.x)),-gr(math.asin(x.z)),-gr(math.asin(y.z))))
            hue.append([gr(v(FA,'pose.bones["head"].rotation_euler',i,g)) for i in(1,0,2)]); x=M@Vector((1,0,0)); y=M@Vector((0,1,0)); cab.append((gr(math.atan2(x.y,x.x)),-gr(math.asin(x.z)),-gr(math.asin(y.z)))); est.append(v(FA,'pose.bones["head"].scale',1,g,1))
            q=Vector([v(FG,"location",i,g,G.location[i]) for i in range(3)])+G.parent.location-O[n+"_eye.L"].location; oj.append((gr(math.atan2(q.y,q.x)),gr(math.atan2(q.z,q.x))))
            pa.append([-gr(v(C[L],"rotation_euler",1,g))/30 for L in "LR" for C in(U,D)]); ce.append([v(BR[L],f'key_blocks["{k}"].value',0,g) for L in "LR" for k in CARA_["cejas"]])
            bo.append([v(FK,f'key_blocks["{k}.{L}"].value',0,g,v(FK,f'key_blocks["{k}"].value',0,g)) for L in "LR" for k in CARA_["boca"]])
    finally:
        for m in mods: m.mute=False
    return {k:np.array(x,float) for k,x in dict(cabeza=cab,hueso=hue,cuerpo=tor,estira=est,ojos=oj,parpados=pa,cejas=ce,boca=bo).items()}
def _giros(P,mn=9):
    """movimientos de cabeza: tramos seguidos en el mismo sentido -> [(desde, hasta, recorrido, velocidad maxima)]"""
    d=np.diff(P,axis=0); s=np.linalg.norm(d,axis=1); R=[]; a=0
    while a<len(s):
        if s[a]<.35: a+=1; continue
        b=a
        while b+1<len(s) and s[b+1]>=.35 and d[b+1]@d[b]>0: b+=1
        r=float(np.linalg.norm(P[b+1]-P[a]))
        if r>=mn: R.append((a,b+1,r,float(s[a:b+1].max())))
        a=b+1
    return R
def principios_(n,c,T):
    W=mide_(n,T); N=T["fin"]; z=12; P=W["cabeza"]; TO=W["cuerpo"]; ES=W["estira"]; av=[]; ad=T.get("adrede",[]); di=lambda k,f,t:k in ad or av.append((k,f,t)); FR=[(h["claves"][0][0],h["claves"][-1][0]) for h in T.get("habla",{}).get("frases",[])]; habla=lambda f:any(a-2<=f<=b+2 for a,b in FR)
    C=sorted(T.get("compases",[]),key=lambda x:x["f"]); cie=np.array([max(p[0],p[2])<0 for p in W["parpados"]]); LAT=("cejas","boca","parpados")
    cara=lambda f:np.concatenate([W["cejas"][z+f]*.5,W["boca"][z+f]*(0 if habla(f) else .7),W["parpados"][z+f]*.4])
    GI=_giros(P); FU=[g for g in GI if g[3]>=3 and g[1]-g[0]<=14]
    # 1 estirar: dentro de lo que la cara aguanta y sin quedarse deformada
    if ES.min()<.9 or ES.max()>1.12: di("estirar",int((abs(ES-1)).argmax())-z,f"`estira` llega a {ES[abs(ES-1).argmax()]:.2f}; fuera de 0.90–1.12 se nota el truco")
    q=0
    for f in range(N+1):
        q=q+1 if abs(ES[z+f]-1)>.028 else 0
        if q==13: di("estirar",f-12,"la cabeza se queda estirada o encogida; vuelve a 1 en 3 o 4 fotogramas")
    # 2 anticipacion, 6 aceleracion, 7 arcos y 5 solape: movimiento a movimiento
    for a,b,r,v in FU:
        u=(P[b]-P[a])/r; w=max(0,a-10); f=a-z
        if f<3: continue
        contra=float(((P[w:a+1]-P[a])@u).max()); ojos=W["ojos"][w:a+3]; g=np.ptp(ojos,axis=0).max()
        if ES[b]>.965 and contra<max(1,.07*r) and ES[w:a+3].min()>.988 and not cie[w:a+3].any() and g<5: di("anticipacion",f,f"la cabeza sale {r:.0f} grados sin avisar; antes, 3–6 fotogramas en sentido contrario, un `estira` de 0.96, o los ojos primero")
        x=P[a:b+1,:2]; l=x[-1]-x[0]; h=float(np.hypot(*l))
        if abs(l[0])>=14 and h and np.abs((x[:,0]-x[0,0])*l[1]-(x[:,1]-x[0,1])*l[0]).max()/h<.025*h: di("arcos",f,f"giro de {abs(l[0]):.0f} grados en línea recta; baja o sube la cabeza 3–6 grados a mitad de camino")
    for a,b,r,v in _giros(W["hueso"]):                                        # se mide en el hueso: cuello y torso llegan mas tarde y suavizarian el golpe
        s=np.linalg.norm(np.diff(W["hueso"][a:b+1],axis=0),axis=1)
        if len(s)>=3 and v>=1.5 and a>=z and min(s[0],s[-1])>.72*s.max(): di("lentas",a-z,f"la cabeza arranca y para en seco ({s[0]:.1f}, {s.max():.1f} y {s[-1]:.1f} grados por fotograma); deja que salga y llegue frenando")
    ve=lambda M:np.linalg.norm(np.diff(M,axis=0),axis=1); ca,to=ve(W["hueso"]),ve(TO)      # cuantos fotogramas tarda el torso en repetir lo que hace la cabeza
    if ca.max()>2 and to.max()>.3 and max(range(-3,7),key=lambda j:float((ca[8:-8]*to[8+j:len(to)-8+j]).sum()))<1: di("solapada",None,"cabeza y torso llegan siempre en el mismo fotograma; usa `retraso` {\"cuello\": 1, \"torso\": 2}")
    # 8 secundaria: el cuerpo acompana, no compite ni desaparece
    e=lambda M:float(np.linalg.norm(np.ptp(M[z:],axis=0))); h,t=e(P),e(TO)
    if h>10 and t>.75*h: di("secundaria",None,f"el torso se mueve casi tanto como la cabeza ({t:.0f} y {h:.0f} grados); compite con ella")
    if h>10 and t<.05*h and "torso" not in ad: di("secundaria",None,f"los hombros no acompañan ({t:.1f} grados frente a {h:.0f}); 20–35 % de la cabeza")
    V={**dict(respira=1,deriva=1),**(c.get("vida") or {}),**(T.get("vida") or {})}
    if not V["respira"] or not V["deriva"]: di("secundaria",None,"sin respiración o deriva en las pausas: el personaje se queda de piedra")
    pb=[f for f in range(N) if cie[z+f+1] and not cie[z+f]]; g=[0,*pb,N]; h=max(range(len(g)-1),key=lambda i:g[i+1]-g[i])
    if g[h+1]-g[h]>110: di("secundaria",g[h],f"{g[h+1]-g[h]} fotogramas sin parpadear; pon uno donde cambie de idea")
    # compases: que siente, con que fuerza y que parte manda
    if not C: di("escena",None,"la toma no tiene `compases`: sin saber qué pasa en cada momento no se puede juzgar"); return av
    fin=[x["f"] for x in C[1:]]+[N]; H=[]; sin=[x["nombre"] for x in C if not x.get("siente") or x.get("fuerza") is None or x.get("manda") not in MANDA_]
    if sin: di("escena",None,"falta la intención (`siente`, `fuerza` 0–1 y `manda`: "+", ".join(MANDA_)+") en: "+", ".join(sin))
    for x,b in zip(C,fin):                                                    # pose sostenida: el tramo mas quieto del compas
        a=x["f"]; m=min(6,max(1,b-a-1)); s=[float(np.linalg.norm(np.diff(P[z+f:z+f+m+1],axis=0),axis=1).mean()+4*abs(np.diff(W["cejas"][z+f:z+f+m+1],axis=0)).max(1).mean()) for f in range(a+min(4,(b-a)//3),max(a+min(4,(b-a)//3)+1,b-m+1))]; f=a+min(4,(b-a)//3)+int(np.argmin(s)); H.append((min(N,f+m//2),min(s)))
    paso=lambda x,b:x.get("paso") or b-x["f"]<=9                              # un compas de paso (anticipacion) no sostiene pose
    dist=[0]
    for i in range(1,len(C)):
        f0,f1=H[i-1][0],H[i][0]; dist.append(float(np.linalg.norm(P[z+f1]-P[z+f0])/12+np.linalg.norm(cara(f1)-cara(f0))))
    for i,(x,b) in enumerate(zip(C,fin)):
        f,s=H[i]; a=x["f"]; q=x.get("fuerza") or 0; nm=f"«{x['nombre']}»"
        if not paso(x,b):
            if b-a>=12 and s>2.6: di("escena",a,f"{nm} no se detiene en ninguna pose 6 fotogramas; no da tiempo a leer la idea")
            if q>=.4 and abs(P[z+f][0])<2.5 and abs(P[z+f][1])<2.5 and abs(P[z+f][2])<1.2: di("solido",f,f"{nm} acaba recta y de frente; un ladeo de 2–10 grados le da volumen")
            if q>=.4:
                d=sum(float(np.abs(M[:M.size//2]-M[M.size//2:]).sum()) for M in(W[k][z+f] for k in LAT))
                if d<.12 and abs(P[z+f][2])<3: di("atractivo",f,f"{nm} tiene los dos lados de la cara iguales y la cabeza recta; sube más una ceja, tuerce la boca o ladea")
        if i and dist[i]<.35 and not(paso(x,b) or paso(C[i-1],a)): di("poses",f,f"{nm} casi no se distingue del compás anterior; cambia la pose o une los dos")
        w=slice(max(0,z+a-6),z+min(N,a+14)+1)
        if q>=.7 and np.ptp(ES[w])<.03: di("estirar",a,f"{nm} es fuerte y la cabeza ni se encoge ni se estira; 0.95 al anticipar y 1.05 al estallar")
        if i and q>=.6 and not paso(x,b):                                     # se pasa de la pose y vuelve
            k=0; f1=min(f,a+22)
            for M in(P/12,W["cejas"]*.5,W["boca"]*.7,W["parpados"]*.4):
                o=M[z+max(0,a-8)]; u=M[z+f1]-o; l=float(np.linalg.norm(u))
                if l>.15: k=max(k,float(((M[z+a:z+f1+1]-o)@u/l).max())/l)
            if k<1.03 and np.ptp(ES[w])<.05: di("exageracion",a,f"{nm} llega justa a su pose; pásala un 10–15 % (`fuerza` 1.1) y asienta en 3")
        if i and x.get("manda") in MANDA_ and not paso(x,b):                  # la parte que manda sale antes o a la vez que la cabeza y el cuerpo
            sal={}
            for k in MANDA_:
                j=9 if k==x["manda"] else 4; M=W[k][max(0,z+a-j):z+min(N,a+12)+1]*(1 if k in("ojos","cabeza","cuerpo") else 15); v=np.linalg.norm(np.diff(M,axis=0),axis=1)
                if v.max()>.5: sal[k]=int(np.argmax(v>.3*v.max()))-j
            y=[k for k in("cabeza","cuerpo") if k!=x["manda"] and k in sal]
            if x["manda"] not in sal: di("solapada",a,f"{nm}: manda «{x['manda']}» y no se mueve")
            elif y and sal[x["manda"]]>max(sal[k] for k in y)+3: di("solapada",a,f"{nm}: manda «{x['manda']}» y sale {sal[x['manda']]-max(sal[k] for k in y)} fotogramas después que el resto")
    # 9 ritmo y 10 fuerza: que el plano no vaya siempre al mismo paso ni con la misma energia
    L=[b-x["f"] for x,b in zip(C,fin)]
    if len(L)>=4 and np.std(L)/np.mean(L)<.12: di("ritmo",None,f"todos los compases duran casi lo mismo ({min(L)}–{max(L)} fotogramas); alarga la pausa que importa y acorta el paso")
    du=[b-a for a,b,_,_ in FU]
    if len(du)>=5 and len(set(du))==1: di("ritmo",None,f"los {len(du)} movimientos rápidos duran {du[0]} fotogramas; varía")
    qs=[x.get("fuerza") or 0 for x in C]
    if not sin and len(C)>=3:
        if max(qs)-min(qs)<.25: di("exageracion",None,"todos los compases tienen casi la misma `fuerza`: sin contraste no hay emoción")
        i=max(range(1,len(C)),key=lambda j:qs[j])
        if len(C)>3 and dist[i]<np.median(dist[1:])*.8 and not paso(C[i],fin[i]): di("exageracion",C[i]["f"],f"«{C[i]['nombre']}» es el momento más fuerte y es de los que menos cambian; llévalo más lejos")
    # 6 en la cara: un cambio grande de ceja en un solo fotograma salta
    d=np.abs(np.diff(W["cejas"][z:],axis=0)).max(1)
    for f in np.nonzero(d>1.1)[0]: di("lentas",int(f),f"la ceja salta {d[f]:.1f} en un fotograma; un cambio de cejas dura de 3 a 10"); break
    return av
