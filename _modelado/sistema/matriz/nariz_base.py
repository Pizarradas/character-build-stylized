# La nariz de la plantilla es el objeto "nose" (93 v), con su forma intacta. Aqui: etiquetas, dos controles mas y el contorno por donde sale de la piel
NZ=bpy.data.objects["base_nose"]; _n=dict(globals()); exec(codigo("matriz/nariz.py"),_n)
_m,_t,_=_n["hacer_nariz"](); assert len(_m.vertices)==len(NZ.data.vertices)
_dif=max((a.co-b.co).length for a,b in zip(_m.vertices,NZ.data.vertices)); assert _dif<1e-3,_dif
bpy.data.meshes.remove(_m); TN=_t; IN={(t,s):i for i,(t,s) in TN.items()}; fila=_n["fila"]; NZ["etiquetas"]=json.dumps({str(i):t for i,t in TN.items()})
if NZ.data.shape_keys.animation_data: NZ.data.shape_keys.animation_data_clear()
for k in NZ.data.shape_keys.key_blocks[1:]: k.value=0
VN=[v.co.copy() for v in NZ.data.vertices]; VEN={i:[] for i in range(len(VN))}
for e in NZ.data.edges: a,b=e.vertices; VEN[a].append(b); VEN[b].append(a)
def relaja(P,libres,n,tras=None):
    for _ in range(n):
        N_={i:sum((P[j] for j in VEN[i]),Vector())/len(VEN[i]) for i in libres}
        for i,q in N_.items(): P[i]=tras(i,q) if tras else q
def pon_clave(nombre,P,lo,hi):
    k=NZ.data.shape_keys.key_blocks.get(nombre) or NZ.shape_key_add(name=nombre,from_mix=False); k.slider_min,k.slider_max=lo,hi; k.value=0
    for i,p in enumerate(P): k.data[i].co=p
# las claves originales se recalculan desde nariz.py; el borde oculto se queda bajo la piel hasta el tope del control
_tmp=bpy.data.objects.new("_k",NZ.data.copy()); _tmp.shape_key_clear(); _n["claves"](_tmp,_n["tags"] if "tags" in _n else TN,_n["hacer_nariz"]()[2])
BOR=[i for i,(t,s) in TN.items() if t[0]=="c" or t=="m2" or fila(t)==0]
for k0 in _tmp.data.shape_keys.key_blocks[1:]:
    P=[p.co.copy() for p in k0.data]; mx=k0.slider_max
    for i in BOR:
        d=P[i]-VN[i]
        if d.length<1e-6: continue
        if fila(TN[i][0])==0 and k0.name=="n_puente_ancho": d*=.30
        if fila(TN[i][0])==0: d.x=min(d.x,0)
        q=VN[i]+d*mx; d.x=min(d.x,(sx(q.y,q.z)-sx(VN[i].y,VN[i].z))/mx); P[i]=VN[i]+d
    pon_clave(k0.name,P,k0.slider_min,k0.slider_max)
_d=_tmp.data; bpy.data.objects.remove(_tmp); bpy.data.meshes.remove(_d)
def cierra(P):                                                            # el fondo oscuro de cada fosa se reduce a un punto, a ras
    for s in (1,-1):
        f_=[i for i,(t,q) in TN.items() if q==s and t[0]=="n" and t[-1]=="f"]; c=sum((P[i] for i in f_),Vector())/len(f_)
        for i in f_: P[i]=c+(P[i]-c)*.03
        for i in [i for i,(t,q) in TN.items() if q==s and t[0]=="n" and t[-1]=="i"]: P[i]=c+(P[i]-c)*.07
# sin fosas: el interior, a ras
P=[p.copy() for p in VN]; relaja(P,[i for i,(t,s) in TN.items() if t[0]=="n" and t[-1] in "if"],200); cierra(P); pon_clave("n_sin_fosas",P,0,1)
# de bola: esfera limpia, sin fosas, con el puente relajado
CBN,RBN=Vector((.80,0,-.545)),.180; P=[p.copy() for p in VN]; esf=lambda q:CBN+(q-CBN).normalized()*RBN
for i,(t,s) in TN.items():
    f=fila(t)
    if t[0] in "0agb" and f<6 and f>=2:
        az=math.radians({"0":0,"a":34,"g":68,"b":102}[t[0]]); el=math.radians({2:56,3:24,4:-8,5:-40}[f]); P[i]=CBN+RBN*Vector((math.cos(az)*math.cos(el),s*math.sin(az)*math.cos(el),math.sin(el)))
    elif t[0]=="c" and f>=1: P[i]=Vector((min(VN[i].x,.60),s*(0,.075,.085,.125,.130,.095)[f],(0,-.23,-.42,-.50,-.585,-.655)[f]))
    elif t=="m2": P[i]=Vector((.60,0,-.675))
relaja(P,[i for i,(t,s) in TN.items() if t[0] in "0agb" and fila(t)==1],40)
relaja(P,[i for i,(t,s) in TN.items() if t[0]=="n" or t in("m1","mx")],300,lambda i,q:esf(q)); cierra(P)
pon_clave("n_bola",P,0,1.1)
# contorno: r(angulo) alrededor de un centro, por donde la nariz corta la piel
ZC=-.43; NB=240; METE=.018
def contorno(clave=None):
    t=bpy.data.objects.new("_c",NZ.data.copy()); bpy.context.scene.collection.objects.link(t); q=t.modifiers.new("s","SUBSURF"); q.levels=3
    for k in t.data.shape_keys.key_blocks[1:]: k.value=1 if k.name==clave else 0
    bpy.context.view_layer.update(); e=t.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); V_c=[v.co.copy() for v in m.vertices]; E_c=[tuple(x.vertices) for x in m.edges]; e.to_mesh_clear()
    d=t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(d)
    h=[v.x-sx(v.y,v.z) for v in V_c]; R={}
    for a,b in E_c:
        if (h[a]>0)!=(h[b]>0):
            p=V_c[a].lerp(V_c[b],h[a]/(h[a]-h[b])); r=math.hypot(p.y,p.z-ZC); an=math.atan2(p.y,p.z-ZC); i=int((an/(2*math.pi)%1)*NB)
            if r>R.get(i,(0,))[0]: R[i]=(r,an%(2*math.pi))
    L=sorted((an,r) for r,an in R.values()); X=[a for a,_ in L]; Y_=[r for _,r in L]; X=[X[-1]-2*math.pi]+X+[X[0]+2*math.pi]; Y_=[Y_[-1]]+Y_+[Y_[0]]
    A=np.linspace(0,2*math.pi,721); r=np.interp(A,X,Y_)
    for _ in range(6): r[:-1]=(np.roll(r[:-1],1)+2*r[:-1]+np.roll(r[:-1],-1))/4; r[-1]=r[0]
    return np.stack([r*np.sin(A),ZC+r*np.cos(A)],1)                          # arriba -> lado +Y -> abajo -> lado -Y
OBJ_A=[math.atan2(y,z-ZC) for y,z in ((0,-.15),(.045,-.16),(.085,-.195),(.112,-.29),(.14,-.40),(.18,-.50),(.205,-.60),(.168,-.68),(.078,-.70),(0,-.70))]
def en_fr(H,fr):
    s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]); s/=s[-1]; return np.stack([np.interp(fr,s,H[:,0]),np.interp(fr,s,H[:,1])],1)
C0=contorno(); _h=C0[:361]; _s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(_h,axis=0),axis=1))]); _s/=_s[-1]
FRA=np.interp(OBJ_A,np.linspace(0,math.pi,361),_s); FRA[-1]=1
def bucle(clave=None):
    """18 puntos de jaula (y,z) en el orden de RING: el bucle con pliegue pasa justo por el contorno"""
    C=C0 if clave is None else contorno(clave); D=en_fr(C[:361],FRA); I_=en_fr(C[360:][::-1],FRA); T=np.concatenate([D,I_[1:-1][::-1]]); P=T.copy()
    c_=T.mean(0); v_=T-c_; T=T-v_/np.linalg.norm(v_,axis=1)[:,None]*METE; P=T.copy()      # algo hacia dentro: la nariz tapa el bucle
    for _ in range(40): P+=T-(np.roll(P,1,0)+4*P+np.roll(P,-1,0))/6
    return P
B_BASE=bucle(); NARIZ["c"]=[(0,0 if i in(0,9) else float(B_BASE[i][0]),float(B_BASE[i][1])) for i in range(10)]
