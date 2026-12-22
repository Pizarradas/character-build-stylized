# Labios como piezas sueltas: nacen de los bucles de la boca y siguen los controles de la cara (mismo nombre de clave)
CL=json.loads(F["etiquetas"]); IL={(t[0],t[1]):int(i) for i,t in CL.items()}
def _lim():                                                               # superficie suavizada: los primeros vertices son los de la jaula
    bpy.context.view_layer.update(); e=F.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); r=[m.vertices[i].co.copy() for i in range(len(F.data.vertices))]; e.to_mesh_clear(); return r
KF=F.data.shape_keys.key_blocks; L0=_lim(); DL={}
for q in KF[1:]:
    x=1 if q.slider_max>=1 else q.slider_max; q.value=x; DL[q.name]=[(a_-b_)/x for a_,b_ in zip(_lim(),L0)]; q.value=0
_lim()
# mando: (que cambia)  alto, vuelo, arco de cupido, ancho util, corazon
LB0=dict(alto=1.18,vuelo=1.165,arco=0,ancho=0,cor=0,arista=1,canto=0,morro=0,com=0)
MANDOS={"r_labios_gruesos":({"alto":.6,"vuelo":.55},"ul"),"b_labio_superior":({"alto":.6,"vuelo":.55},"u"),"b_labio_inferior":({"alto":.6,"vuelo":.55},"l"),"l_volumen":({"vuelo":.6},"ul"),"l_arco":({"arco":1},"ul"),"l_ancho":({"ancho":1},"ul"),"l_corazon":({"cor":1},"ul"),
 "l_arista":({"arista":1},"ul"),"l_canto":({"canto":1},"ul"),"l_morrito":({"morro":1},"ul"),"l_comisura":({"com":1},"ul")}      # l_comisura: labio grueso tambien en la esquina, para bocas muy abiertas
LAB_=dict(u=dict(H=.100,P=.080),l=dict(H=.112,P=.074))
# seccion por planos: (alto, vuelo, fondo fijo). 0 pared interior, 1 linea de la boca, 2-5 cara vista, 6 canto, 7-9 dentro de la carne
SECS=dict(
 u=[(-.010,0,-.034),(-.012,.42,0),(.20,.74,0),(.46,1.0,0),(.66,.97,0),(.98,.44,0),(1.03,.06,-.004),(1.00,0,-.030),(.60,0,-.045),(.24,0,-.048)],
 l=[(-.008,0,-.034),(-.010,.50,0),(.10,.90,0),(.42,1.0,0),(.80,.96,0),(1.0,.64,0),(1.03,.06,-.006),(1.00,0,-.030),(.60,0,-.045),(.24,0,-.048)])
def sec(w,p):
    S_=[list(x) for x in SECS[w]]; a,c=p["arista"],p["canto"]
    if w=="u": S_[3][0]+=.03*a; S_[4][0]-=.05*a; S_[2][1]-=.07*a; S_[5][1]-=.06*a; S_[3][1]+=.05*a; S_[4][1]+=.05*a
    else: S_[2][0]-=.03*a; S_[2][1]+=.05*a; S_[4][0]+=.06*a; S_[4][1]+=.05*a; S_[3][1]-=.02*a
    S_[5][1]+=.20*c; S_[6][1]+=.04*c
    return S_
SEC=SECS["u"]
from mathutils.bvhtree import BVHTree as _BB
def _piel():
    e=F.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); t=_BB.FromPolygons([v.co.copy() for v in m.vertices],[tuple(x.vertices) for x in m.polygons]); e.to_mesh_clear(); return t
PIELT=_piel()
def labio(w,p):
    """-> [[(posicion, [(indice de cara, peso)])]] por estacion y punto"""
    out=[]; up=w=="u"; d=LAB_[w]; s_=1 if up else -1; SE=sec(w,p)
    cara=lambda n,L:L0[IL.get((n,L),IL.get((n,-L)))]
    for j in range(-5,6):
        a=abs(j); L=1 if j>=0 else -1; kk=a if up else 10-a
        col=[IL.get((f"m{r}_{kk}",L),IL.get((f"m{r}_{kk}",-L))) for r in (5,4,3,2,1)]
        u=(0,.06,.12,.17,.203,.215)[a]/.222
        t=(max(0,1-u**2.3)**(.80 if up else .70))*(1+p["ancho"]*.45*u**3)-.14*max(0,-p["ancho"])*u
        tv=max(0,1-u**2.6)**.75*(1+p["ancho"]*.30*u**3)                   # el vuelo aguanta mas hacia la comisura
        H=d["H"]*p["alto"]*t; P=d["P"]*(p["vuelo"]+p["morro"]*(.40 if up else -.22))*tv
        if up: H+=(-.010,.006,.002,0,0,0)[a]+p["arco"]*(-.018,.013,.003,-.002,0,0)[a]; P*=(.96,1,1,1,1,1)[a]
        else: H+=p["arco"]*(.004,0,-.002,0,0,0)[a]
        c=p["cor"]*(1,.45,-.10,-.20,-.10,0)[a]; H+=c*.016; P+=c*.018
        H+=p["com"]*(0,0,.006,.020,.038,0)[a]; P+=p["com"]*(0,0,.004,.012,.024,0)[a]
        H=max(H,.012) if a<5 else .015
        Q=[L0[i] for i in col]; g=lambda q:cara(f"m3_{abs(q) if up else 10-abs(q)}",1 if q>=0 else -1)
        ta=g(min(5,j+1))-g(max(-5,j-1)); n_=Vector((ta.y,-ta.x,0)).normalized()
        if a==5: n_=Vector((.75,.66*L,0)).normalized()
        dist=[0]; [dist.append(dist[-1]+(Q[i+1]-Q[i]).length) for i in range(1,4)]   # desde el filo (anillo 4) hacia fuera
        fila=[]
        for q,(h,v,f) in enumerate(SE):
            x=h*H if h>0 else h; ff=f*(1 if a<5 else .5)
            if q==0: W=[(col[0],1.)]; pos=Q[1]+n_*ff+Vector((0,0,s_*x))
            else:
                z=max(0,min(x,dist[3]-1e-6)); i=next(i for i in range(3) if z<=dist[i+1]); m=(z-dist[i])/(dist[i+1]-dist[i]); W=[(col[1+i],1-m),(col[2+i],m)]
                b=Q[1+i].lerp(Q[2+i],m)+Vector((0,0,s_*(x-z)))
                if x>z+1e-4:                                              # mas alla de los bucles de la boca: se apoya en la piel real
                    r=PIELT.ray_cast(Vector((4,b.y,b.z)),Vector((-1,0,0)))[0]
                    if r: b=r
                pos=b+n_*(v*P+ff)
                if a==5: pos+=Vector((-.66*.008,.75*L*.008,0))-n_*.005
            if a==5:                                                      # comisura: los dos labios acaban en el mismo nudo, algo mas alla de la ranura, y se hunden juntos en la piel
                W=[(col[2],1.)]; t_=math.radians(198-36*q); hz=Vector((n_.y*-L,n_.x*L,0))
                pos=Q[2]+hz*.010+n_*(.011*math.sin(t_)-.004)+Vector((0,0,s_*(.011*math.cos(t_)-.004)))
                if p["com"]: h,v,f=SECS["l"][q]; pos+=(Q[2]+hz*(h*.036 if h>0 else h)+n_*(v*.042+f*.6)-pos)*p["com"]      # misma seccion en los dos labios: se cierran en anillo
            fila.append((pos,W))
        out.append(fila)
    return out
# --- boca abierta. Las claves suman desplazamientos y no giran la seccion: con el borde casi vertical en los lados, el labio quedaba como una cinta plana con pico y un pliegue en la comisura.
# `abierta.L/.R` lo corrige: en una pose de referencia se vuelve a tender la seccion alrededor de TODO el borde (los dos labios son un anillo) y se guarda la diferencia. La mueve acople.py segun lo que se separan los labios en ese lado
REFA_={"mandibula":.95,"abertura.L":.95,"abertura.R":.95}; COMA_=0       # COMA_: valor de l_comisura con la boca abierta (limites.py lo anula: el anillo entero sale de `abierta`)
for k_,x_ in REFA_.items(): KF[k_].value=x_
LA=_lim(); PIELA=_piel()
for k_ in REFA_: KF[k_].value=0
_lim()
#        centro arriba ........... comisura ........... centro abajo
ABH=(.104,.104,.102,.094,.078,.066,.078,.098,.112,.118,.119)               # alto del labio alrededor de la boca
ABP=(.086,.086,.083,.074,.060,.052,.060,.074,.083,.087,.088)               # vuelo
ABV=(1,.40,.80,1,1,.95,0,0,0,0)                                            # vuelo de cada punto de la seccion: el canto de dentro se redondea
ABF=(0,0,0,0,0,-.004,-.020,-.022,-.012,0)                                  # y el borde de fuera entra en la piel con decision: si la corta rasante sale dentado
ABS_=(0,0,0,.12,.32,.5,.68,.88,1,1,1)                                      # 0 seccion de arriba, 1 de abajo; en la comisura, la misma para los dos
TOPE_,TOPE_B_=.03,.014
FRENTE_=.55                                                                # cuanto mira al frente el volumen del labio de abajo: a 0 crece hacia el suelo y deja una repisa en punta
def _anillo_abierto():
    pos=lambda r,i:LA[IL.get((f"m{r}_{min(i,20-i)}",1 if i<=10 else -1),IL.get((f"m{r}_{min(i,20-i)}",-1 if i<=10 else 1)))]
    A={r:[pos(r,i%20).copy() for i in range(20)] for r in(4,3,2,1)}; ce=lambda i:min(abs(i-5),abs(i-15))
    for _ in range(3):                                                     # la esquina de la boca se redondea
        for r in A:
            q=A[r]; A[r]=[q[i].lerp((q[i-1]+q[(i+1)%20])/2,(.5,.35,.12)[ce(i)] if ce(i)<3 else 0) for i in range(20)]
    T=[(A[4][(i+1)%20]-A[4][i-1]).normalized() for i in range(20)]; h=[A[2][i]-A[4][i] for i in range(20)]; h=[(a-t*a.dot(t)).normalized() for a,t in zip(h,T)]
    for _ in range(2): h=[(h[i]*2+h[i-1]+h[(i+1)%20]).normalized() for i in range(20)]
    h=[(a-t*a.dot(t)).normalized() for a,t in zip(h,T)]; n=[a.cross(t).normalized() for a,t in zip(h,T)]; n=[x if x.x>0 else -x for x in n]
    n=[x.lerp(Vector((1,0,0)),FRENTE_*ABS_[min(i,20-i)]).normalized() for i,x in enumerate(n)]
    return A,h,n
_AN=_anillo_abierto()
def abierto(w,fino=0):
    """la seccion tendida alrededor de la boca abierta, en el mismo orden que labio(). fino 1 = r_labios_gruesos -1; fino -1 = r_labios_gruesos 1"""
    A,h,n=_AN; su,sl=sec("u",LB0),sec("l",LB0); fa,fv=1-fino*.6/1.18,1-fino*.42/1.165
    def fila(kk,lado):
        i=(kk if lado>0 else 20-kk)%20; m=ABS_[kk]; H,P=ABH[kk]*fa,ABP[kk]*fv; Q=[A[r][i] for r in(4,3,2,1)]; d=[0]; f_=[]
        for a,b in zip(Q,Q[1:]): d.append(d[-1]+(b-a).length)
        H=min(H,d[3]+TOPE_*(1-m)+TOPE_B_*m)                                # no pasa del ultimo bucle de la boca, que sigue la cara de cada personaje: mas abajo pisaria el pliegue de la barbilla
        for e_,(a,b) in enumerate(zip(su,sl)):
            x,v,f=(p*(1-m)+q*m for p,q in zip(a,b)); x=x*H if x>0 else x; v*=ABV[e_]; f+=ABF[e_]
            if x<=0: b_=Q[0]+h[i]*x
            elif x<d[3]: k=next(k for k in range(3) if x<=d[k+1]); b_=Q[k].lerp(Q[k+1],(x-d[k])/(d[k+1]-d[k]))
            else: b_=Q[3]+(Q[3]-Q[2]).normalized()*(x-d[3]); b_=PIELA.find_nearest(b_)[0] or b_
            f_.append(b_+n[i]*(v*P+f))
        return f_
    out=[]
    for j in range(-5,6):
        lado=1 if j>=0 else -1; kk=abs(j) if w=="u" else 10-abs(j); f_=fila(kk,lado)
        if kk==5: f_=[(a_+b_)/2 for a_,b_ in zip(fila(4,lado),fila(6,lado))]      # alineada con sus vecinas: los dos labios llegan con la misma inclinacion y la union no se ve
        out+=f_
    return out
def cierre(V):
    """los dos labios acaban en la misma seccion pequena en cuanto la boca se entreabre: desde ahi los extremos se mueven juntos y no puede haber rendija"""
    D=[Vector()]*len(V)
    for j,s in((0,-1),(10,1)):
        i=IL.get(("m3_5",s),IL.get(("m3_5",-s))); n_=Vector((.75,.66*s,0)).normalized(); hz=Vector((n_.y*-s,n_.x*s,0))
        for q,(h,v,f) in enumerate(SECS["l"]): D[j*10+q]=L0[i]+hz*(.002+h*.018)+n_*(v*.017-.004+f*.35)-V[j*10+q]
    return D
def haz_labio(nombre,w,m_):
    B=labio(w,LB0); V=[p for f in B for p,_ in f]; n=len(SEC); C=[]
    for j in range(10):
        for q in range(n): C.append((j*n+q,j*n+(q+1)%n,(j+1)*n+(q+1)%n,(j+1)*n+q))
    # sin tapas en los extremos: estan hundidas en la comisura y marcaban una costura entre los dos labios
    bm=bmesh.new(); vs=[bm.verts.new(p) for p in V]; [bm.faces.new([vs[i] for i in c]) for c in C]; bm.verts.index_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(m_); me.use_mirror_y=True
    for p in me.polygons: p.use_smooth=True
    old=bpy.data.objects.get(nombre)
    if old: d=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(d)
    o=bpy.data.objects.new(nombre,me); me.name=nombre; F.users_collection[0].objects.link(o); o.matrix_world=F.matrix_world.copy()
    s=o.modifiers.new(F.modifiers[0].name,"SUBSURF"); s.levels=s.render_levels=2
    o.shape_key_add(name="Basis",from_mix=False)
    for q in KF[1:]:
        D=[sum((DL[q.name][i]*x for i,x in W),Vector()) for f in B for _,W in f]
        if q.name=="b_sellada": continue                                  # solo para bocas sin labios
        if q.name in MANDOS:
            dif,cual=MANDOS[q.name]
            if w not in cual: continue
            e=.5; C2=labio(w,{k:v+e*dif.get(k,0) for k,v in LB0.items()}); D=[a+(b-c)/e for a,b,c in zip(D,(p for f in C2 for p,_ in f),V)]
        if q.name.startswith("abertura"):                                # el labio se estira: al abrir mucho adelgaza, como la carne de verdad
            l_=1 if q.name.endswith(".L") else -1; e=.5; C2=labio(w,{**LB0,"alto":LB0["alto"]-.08*e,"vuelo":LB0["vuelo"]-.12*e}); me_=lambda y:(lambda t:t*t*(3-2*t))(min(1,max(0,(y*l_+.07)/.14))); D=[a+(b-c)/e*me_(c.y) for a,b,c in zip(D,(p for f in C2 for p,_ in f),V)]
        if max(x.length for x in D)<5e-4: continue
        k=o.shape_key_add(name=q.name,from_mix=False)
        for i,x in enumerate(D): k.data[i].co=V[i]+x
        k.value=0
    KO={k.name:[a.co-b for a,b in zip(k.data,V)] for k in o.data.shape_keys.key_blocks[1:]}; TA,TF,TG=abierto(w),abierto(w,1),abierto(w,-1); cero=[Vector()]*len(V)
    CI=cierre(V); su_=[a+CI[i]+sum((KO.get(k,cero)[i]*x for k,x in {**REFA_,"l_comisura":COMA_}.items()),Vector()) for i,a in enumerate(V)]
    for nm,D in(("abierta_cierre",CI),("abierta",[a-b for a,b in zip(TA,su_)]),("abierta_fina",[(a-b)+c for a,b,c in zip(TF,TA,KO["r_labios_gruesos"])]),("abierta_gruesa",[(a-b)-c for a,b,c in zip(TG,TA,KO["r_labios_gruesos"])])):      # fina y gruesa: la correccion sigue el grosor de los labios del personaje, tambien en la comisura
        for l_,L in((1,"L"),(-1,"R")):
            k=o.shape_key_add(name=f"{nm}.{L}",from_mix=False); k.slider_min,k.slider_max=0,1.5
            for i,x in enumerate(D): t=min(1,max(0,(V[i].y*l_+.07)/.14)); k.data[i].co=V[i]+x*(t*t*(3-2*t))
            k.value=0
    acopla(F,o); return o
_ml=bpy.data.materials.get("base_lips") or bpy.data.materials.new("base_lips"); _ml.diffuse_color=(.50,.19,.16,1)
F.data.materials[2]=_ml                                                   # la tira del borde de la boca, del color del labio: en la comisura nunca asoma piel
LU,LD=haz_labio("base_lip-up","u",_ml),haz_labio("base_lip-low","l",_ml)
bpy.context.view_layer.update()
