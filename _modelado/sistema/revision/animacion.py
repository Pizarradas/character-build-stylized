# Repaso de una toma ya puesta en la linea de tiempo. Lee las curvas, no mueve el fotograma ni cambia nada.
# repasa_(n,c,T) -> [avisos]; los fotogramas se cuentan desde el inicio de la toma, como en la ficha
def repasa_(n,c,T):
    O=bpy.data.objects; i0=T.get("inicio",101); N=T["fin"]; A=O[n+"_rig"]; FA=_curvas(A); FK=_curvas(O[n+"_face"].data.shape_keys); av=[]
    val=lambda C,p,i,f,d=0:C[p,i].evaluate(f) if (p,i) in C else d
    ro=lambda k,i,f:val(FA,f'pose.bones["{k}"].rotation_euler',i,f)
    def gira(f):
        M=Matrix.Identity(3)
        for k in("torso","neck","head"): R=A.data.bones[k].matrix_local.to_3x3(); M=M@R@Euler([ro(k,i,f) for i in range(3)],"ZXY").to_matrix()@R.inverted()
        return M
    G=O[n+"_gaze.L"]; ey=O[n+"_eye.L"].location; FG=_curvas(G); U=_curvas(O[n+"_lid-up.L"]); UR=_curvas(O[n+"_lid-up.R"]); gr=math.degrees
    X=range(N+1); mi=[]; lo=[]; up=[]; upr=[]; nz=[]
    for f in X:
        g=i0+f; v=(Vector([val(FG,"location",i,g,G.location[i]) for i in range(3)])+G.parent.location-ey).normalized(); M=gira(g); w=M@v
        lo.append((gr(math.atan2(v.y,v.x)),gr(math.asin(v.z)))); mi.append(gr(math.atan2(w.y,w.x))); up.append(-gr(val(U,"rotation_euler",1,g))); upr.append(-gr(val(UR,"rotation_euler",1,g))); nz.append(M@Vector((1.1,0,0)))
    fijo=lambda f:any(x[0]<=f<=x[1] for x in T.get("contacto",[])); d=[b-a for a,b in zip(mi,mi[1:])]; ab=lambda f:up[f]>0 and upr[f]>0
    # 1 mirada: golpes al reves y barridos lentos
    for f in range(len(d)-1):
        if d[f]*d[f+1]<0 and min(abs(d[f]),abs(d[f+1]))>6 and ab(f+1): av.append(f"f{f+1}: los ojos dan un golpe al reves ({mi[f]:.0f}, {mi[f+1]:.0f}, {mi[f+2]:.0f} grados)")
    f=0
    while f<N:
        s=lo[f+1][0]-lo[f][0]; e=f
        while e<N and (lo[e+1][0]-lo[e][0])*s>0 and abs(lo[e+1][0]-lo[e][0])>1.5 and not fijo(e) and ab(e): e+=1
        if e-f>=4 and abs(lo[e][0]-lo[f][0])>10: av.append(f"f{f}-{e}: la mirada tarda {e-f} fotogramas en un cambio de {abs(lo[e][0]-lo[f][0]):.0f} grados; pon una clave de mirada 2 fotogramas antes de la llegada")
        f=max(e,f+1)
    # 2 claves de mirada que caen en el mismo fotograma
    V={}
    for x in T["cara"]:
        s=x.get("solo")
        if s and "mirada" not in s: continue
        k=0 if s else {**T.get("desfase",{}),**x.get("desfase",{})}.get("mirada",0)
        if k is None: continue                                                # esa entrada no guarda la mirada
        k+=x["f"]; y=x.get("mas",{}).get("yaw")
        if k in V and V[k][1]!=y and not fijo(k): av.append(f"f{k}: dos claves de mirada en el mismo fotograma (entradas {V[k][0]} y {x['f']}); gana la ultima")
        V[k]=(x["f"],y)
    # 3 parpadeos y ojos tapados
    f=0
    while f<=N:
        if up[f]<-5 and upr[f]<-5:
            e=f
            while e<N and up[e+1]<-5 and upr[e+1]<-5: e+=1
            if e-f+1>5: av.append(f"f{f}-{e}: ojos cerrados {e-f+1} fotogramas; un parpadeo son de 1 a 4")
            f=e
        f+=1
    q=0
    for f in X:
        q=q+1 if ab(f) and max(up[f],upr[f])-lo[f][1]<11 else 0
        if q==8 and "parpado" not in T.get("adrede",[]): av.append(f"f{f-7}: el parpado tapa la pupila de los dos ojos; sube `up` o baja `pitch` si la mirada importa ahi")
    # 4 voz: cada acento necesita la boca abierta
    for fr,h in zip(T.get("frases",[]),T.get("habla",{}).get("frases",[])):
        a=[f for f,b,w in h["claves"] if b in "aeiou" and w>=1]
        if len(a)<len(fr.get("acentos",[])): av.append(f"«{fr['texto']}»: {len(fr['acentos'])} acentos y solo {len(a)} vocales abiertas")
        for f in a:
            m=max(val(FK,'key_blocks["mandibula"].value',0,i0+f+k) for k in(-1,0,1))
            if m<.12: av.append(f"f{f}: acento con la boca cerrada ({m:.2f})")
    # 5 cuerpo
    rg=lambda k:max(max(ro(k,i,i0+f) for f in X)-min(ro(k,i,i0+f) for f in X) for i in(1,2)); h,t=gr(rg("head")),gr(rg("torso"))
    if h>8 and t<.5 and "torso" not in T.get("adrede",[]): av.append(f"el torso no acompana: la cabeza recorre {h:.0f} grados y los hombros {t:.1f}")
    v=[(b-a).length for a,b in zip(nz,nz[1:])]; q=0
    for f,x in enumerate(v):
        q=q+1 if x<.0002 else 0
        if q==4: av.append(f"f{f-3}: cabeza congelada; deja `vida.deriva` o anade una clave")
    for f in range(2,len(v)-2):
        a,b=max(v[max(0,f-4):f]),max(v[f+1:f+5]); p,r=nz[f]-nz[max(0,f-3)],nz[min(N,f+4)]-nz[f+1]
        if v[f]<v[f-1] and v[f]<=v[f+1] and min(a,b)>.03 and v[f]<.45*min(a,b) and p.length and r.length and p.normalized().dot(r.normalized())>.6: av.append(f"f{f}: la cabeza frena a mitad de un movimiento; sobra una clave o falta pasarla de largo")
    return av
