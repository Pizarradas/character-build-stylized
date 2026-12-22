# Movimiento propio del pelo largo. Dos piezas ocultas que cuelgan de la cabeza: <n>_hair-sway (reticula que deforma todos los mechones a la vez)
# y <n>_hair-rig (cadenas de huesos: back, left, right). En reposo no cambia nada. El vuelo se calcula a partir de la animacion de la cabeza
# (muelles con retardo, peso y choque con el cuerpo) y queda guardado como claves en los huesos: se pueden retocar.
CAD_=("back","left","right")
VUELO_=dict(desde=None,fuerza=1.0,rigidez=1.0,amortigua=.24,cuelga=1.0,inercia=1.0,agarre=None,alisa=3,solo=None)        # campo `vuelo` de la ficha; fuerza 0 = pelo rigido
FREC_=((3.1,2.4,1.9),(3.5,2.7,2.1),(3.3,2.55,2.0)); CUEL_=(.28,.42,.50)  # por tramo, de la raiz a la punta: vueltas por segundo y cuanto manda el cuerpo sobre el tramo anterior
_s=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def _largo(n,solo=None):
    """mechones que bajan por debajo de la mandibula (el casco y el flequillo se quedan quietos)"""
    R=bpy.data.objects[n+"_root"]; A=bpy.data.objects[n+"_rig"]; D=(R.matrix_world@A.pose.bones["head"].matrix@A.data.bones["head"].matrix_local.inverted()).inverted(); dg=bpy.context.evaluated_depsgraph_get(); L={}
    for o in del_dueno(n):
        if not pieza(o.name).startswith(tuple(solo) if solo else "hair") or o.type not in("MESH","CURVE") or o.name.endswith(("-cap","-profile","-taper")) or o.hide_get(): continue
        m=o.modifiers.get("Vuelo"); v=m and m.show_viewport
        if m: m.show_viewport=False; dg.update()
        e=o.evaluated_get(dg); me=e.to_mesh(); q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",q); M=np.array(D@e.matrix_world); L[o]=q.reshape(-1,3)@M[:3,:3].T+M[:3,3]; e.to_mesh_clear()
        if m: m.show_viewport=v
    z=min((q[:,2].min() for q in L.values()),default=0); return {o:q for o,q in L.items() if solo or q[:,2].min()<-.45},float(z)
class _Pesos:
    """reparto de un punto entre la base quieta y los tramos de cada cadena"""
    def __init__(s,J,ancho,solo=None): s.J=J; s.a=ancho; s.solo=solo
    def __call__(s,p):
        z=[q[2] for q in s.J["back" if not s.solo else "left" if p[1]>0 else "right"]]; h=(z[0]-z[3])/3; t=(z[0]-p[2])/h; C=[_s(k-.5,k+.5,t) for k in range(3)]+[0]; l=1 if s.solo else _s(s.a*.30,s.a*.80,abs(p[1])); W={}
        if C[0]<1: W["base"]=1-C[0]
        for c,x in(("back",1-l),("left",l if p[1]>0 else 0),("right",l if p[1]<=0 else 0)):
            for k in range(3):
                w=(C[k]-C[k+1])*x
                if w>1e-4: W[f"{c}-{k+1}"]=w
        return W
def monta_vuelo(n,c):
    """crea (o rehace) la reticula y los huesos. Devuelve los mechones que se mueven"""
    O=bpy.data.objects; A=O[n+"_rig"]; R=O[n+"_root"]; V={**VUELO_,**(c.get("vuelo") or {})}; vl=bpy.context.view_layer; L,zf=_largo(n,V["solo"])
    if not L: return []
    for o in L:
        m=o.modifiers.get("Vuelo")
        if m: o.modifiers.remove(m)
    for k in("hair-sway","hair-rig"):
        o=O.get(f"{n}_{k}")
        if o: d=o.data; O.remove(o); (bpy.data.lattices if k=="hair-sway" else bpy.data.armatures).remove(d)
    T=np.concatenate(list(L.values())); z0=V["desde"] if V["desde"] is not None else (-.35 if zf<-2.2 else -.1 if zf<-1.4 else .1); Z=np.linspace(z0,zf,4); J={k:[] for k in CAD_}; W_=float(np.abs(T[T[:,2]<z0][:,1]).max()) if not V["solo"] else 1.0
    if V["solo"]:                                                        # piezas cortas (mono, coletas): cada lado cuelga de su propia raiz
        z0=float(T[:,2].max()); W_=1.0
        for k,g in(("left",1),("right",-1)):
            q=T[T[:,1]*g>0]; q=q if len(q) else T*[1,-1,1]; a_,b_=float(q[:,2].max()),float(q[:,2].min())
            for z in np.linspace(a_-.12*(a_-b_),b_,4): w_=q[abs(q[:,2]-z)<(a_-b_)*.2]; J[k].append(Vector((float(w_[:,0].mean()),float(w_[:,1].mean()),z)))
        for z in Z: J["back"].append(Vector((-1,0,z)))
    else:
        for i,z in enumerate(Z):
            q=T[abs(T[:,2]-z)<(z0-zf)*.10]; at=q[abs(q[:,1])<.45*W_]; x=float(at[:,0].mean()) if len(at)>5 else -1.0; la=q[abs(q[:,1])>.5*W_]; xl=float(la[:,0].mean()) if len(la)>5 else x; yl=float(abs(la[:,1]).mean()) if len(la)>5 else .8*W_
            J["back"].append(Vector((x,0,z))); J["left"].append(Vector((xl,yl,z))); J["right"].append(Vector((xl,-yl,z)))
    cuelga=lambda o:(setattr(o,"parent",A),setattr(o,"parent_type","BONE"),setattr(o,"parent_bone","head"),setattr(o,"matrix_parent_inverse",(A.data.bones["head"].matrix_local@Matrix.Translation((0,A.data.bones["head"].length,0))).inverted()))
    col=R.users_collection[0]; ar=bpy.data.armatures.new(n+"_hair-rig"); H=O.new(ar.name,ar); col.objects.link(H); cuelga(H); ar.display_type="STICK"; H.show_in_front=True; act=vl.objects.active; sel=[o for o in vl.objects if o.select_get()]
    for o in sel: o.select_set(False)
    vl.objects.active=H; bpy.ops.object.mode_set(mode="EDIT"); e=ar.edit_bones.new("base"); e.head=(-.4,0,z0+.3); e.tail=(-.4,0,z0+.6)
    for k,P_ in J.items():
        pa=None
        for i in range(3): e=ar.edit_bones.new(f"{k}-{i+1}"); e.head,e.tail=P_[i],P_[i+1]; e.align_roll((1,0,0)); e.parent=pa; e.use_connect=bool(pa); pa=e
    bpy.ops.object.mode_set(mode="OBJECT"); H.select_set(False)
    for o in sel: o.select_set(True)
    vl.objects.active=act
    for b in H.pose.bones: b.rotation_mode="QUATERNION"
    lo,hi=T.min(0)-.06,T.max(0)+.06; hi[2]=min(hi[2],z0+(z0-zf)*.30); N=(5,7,11); la=bpy.data.lattices.new(n+"_hair-sway"); la.points_u,la.points_v,la.points_w=N
    for a in "uvw": setattr(la,f"interpolation_type_{a}","KEY_BSPLINE")
    S=O.new(la.name,la); col.objects.link(S); cuelga(S); S.location=(lo+hi)/2; S.scale=[(hi[i]-lo[i])/(N[i]-1) for i in range(3)]; M=Matrix.LocRotScale(S.location,None,S.scale); w=_Pesos(J,W_,V["solo"]); G={b.name:S.vertex_groups.new(name=b.name) for b in ar.bones}
    for i,p in enumerate(la.points):
        for k,x in w(M@p.co).items(): G[k].add([i],x,"REPLACE")
    m=S.modifiers.new("Huesos","ARMATURE"); m.object=H
    for o in L: m=o.modifiers.new("Vuelo","LATTICE"); m.object=S; m.strength=1
    for o in(H,S): o.hide_render=True; o.hide_set(True)
    vl.update(); return sorted(o.name for o in L)
def _fk(n):
    """f -> {hueso: matriz de cambio respecto al reposo}, leida de las curvas (sin mover la escena)"""
    A=bpy.data.objects[n+"_rig"]; ad=A.animation_data; F={}
    if ad and ad.action:
        for l in ad.action.layers:
            for s in l.strips:
                for b in s.channelbags:
                    for f in b.fcurves: F[f.data_path,f.array_index]=f
    def val(pb,p,f): v=list(getattr(pb,p)); return [F[(f'pose.bones["{pb.name}"].{p}',i)].evaluate(f) if (f'pose.bones["{pb.name}"].{p}',i) in F else x for i,x in enumerate(v)]
    def en(f):
        P_=Matrix(); r={}
        for k in("torso","neck","head"):
            pb=A.pose.bones[k]; R=A.data.bones[k].matrix_local; B=Matrix.LocRotScale(Vector(val(pb,"location",f)),Euler(val(pb,"rotation_euler",f),pb.rotation_mode),Vector(val(pb,"scale",f))); P_=P_@R@B@R.inverted(); r[k]=P_
        return r
    return en
def _cuerpo(n):
    """la ropa, en reposo, para que el pelo no la atraviese"""
    A=bpy.data.objects[n+"_rig"]; R=bpy.data.objects[n+"_root"]; D=(R.matrix_world@A.pose.bones["torso"].matrix@A.data.bones["torso"].matrix_local.inverted()).inverted(); dg=bpy.context.evaluated_depsgraph_get(); V=[];C=[]
    for o in del_dueno(n):
        if pieza(o.name).split(".")[0].split("-")[0] in("shirt","sleeve","arm","sweater","jacket","chest") and o.type=="MESH": e=o.evaluated_get(dg); me=e.to_mesh(); k=len(V); M=D@e.matrix_world; V+=[M@v.co for v in me.vertices]; C+=[[i+k for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V,C) if C else None
def vuela(n,c,rangos):
    """calcula el vuelo en cada tramo [(inicio, fin)] y lo guarda en los huesos del pelo"""
    O=bpy.data.objects; H=O[n+"_hair-rig"]; S=O[n+"_hair-sway"]; V={**VUELO_,**(c.get("vuelo") or {})}; fps=bpy.context.scene.render.fps; en=_fk(n); B=H.data.bones; J={k:[B[f"{k}-1"].head_local.copy()]+[B[f"{k}-{i}"].tail_local.copy() for i in(1,2,3)] for k in CAD_}
    L,_=_largo(n,V["solo"]); T=np.concatenate(list(L.values())); w=_Pesos(J,1.0 if V["solo"] else float(np.abs(T[T[:,2]<J["back"][0].z][:,1]).max()),V["solo"]); cu=_cuerpo(n); MU={}; zf=J["back"][3].z; ag=V["agarre"] if V["agarre"] is not None else _s(1.5,2.5,-zf)      # agarre: el pelo que llega a la espalda se queda con ella al girar la cabeza; el corto gira entero
    def cae(h,t):
        d=t.inverted()@h; g=Quaternion((d.w,0,0,d.z)); g=g.normalized() if g.magnitude>1e-6 else Quaternion(); return t@Quaternion().slerp(g if g.w>=0 else -g,1-ag)
    def hondo(q):
        l,nn,_,d=cu.find_nearest(q,.75)
        if l is None: return 9.0,None
        s=(q-l).dot(nn); return (math.copysign(d,s),nn)      # distancia a la ropa: negativa, dentro
    if cu:                                                                # puntos del pelo que vigilan el choque, con la holgura que ya tenian en reposo
        rng=np.random.default_rng(1); 
        for p in T[rng.permutation(len(T))]:
            if p[2]>J["back"][1].z+.3: continue
            W=w(p); b=max(W,key=W.get); Lb=MU.setdefault(b,[])
            if b!="base" and len(Lb)<60: p=Vector(p.tolist()); Lb.append((p,W,min(.05,hondo(p)[0])))
            if len(MU)>=6 and all(len(x)>=60 for k,x in MU.items() if k!="base"): break
    K={b.name:[] for b in B if b.name!="base"}; FR=[]; sub=4; dt=1/fps/sub; rv=lambda q:(lambda a,x:a*x)(*(lambda t:(t[0],t[1]))(q.to_axis_angle())); giro=lambda v:Quaternion(v,v.length) if v.length>1e-9 else Quaternion()
    for a,z in rangos:
        M0=en(a); Q={};Om={}; h0=M0["head"].to_quaternion(); t0=cae(h0,M0["torso"].to_quaternion())
        for ci,k in enumerate(CAD_):
            q=h0
            for i in range(3): q=q.slerp(t0,CUEL_[i]*V["cuelga"]); Q[k,i]=q.copy(); Om[k,i]=Vector()
        ant=M0; raiz={k:[M0["head"]@J[k][0]]*3 for k in CAD_}
        GU=[]
        for f in range(a,z+1):
            M1=en(f)
            for s in range(1,sub+1):
                u=s/sub; h=ant["head"].to_quaternion().slerp(M1["head"].to_quaternion(),u); t=cae(h,ant["torso"].to_quaternion().slerp(M1["torso"].to_quaternion(),u))
                for ci,k in enumerate(CAD_):
                    p=(ant["head"]@J[k][0]).lerp(M1["head"]@J[k][0],u); X=raiz[k]; X=[X[1],X[2],p]; raiz[k]=X; ac=(X[2]-2*X[1]+X[0])/dt**2; ac=ac*min(1,60/(ac.length+1e-9)); pa=h
                    for i in range(3):
                        q=Q[k,i]; o=Om[k,i]; ob=pa.slerp(t,CUEL_[i]*V["cuelga"]); wn=2*math.pi*FREC_[ci][i]*V["rigidez"]; d=ob@q.inverted()
                        if d.w<0: d.negate()
                        l=q@(J[k][i+1]-J[k][i]); tau=rv(d)*wn**2-o*2*V["amortigua"]*wn+(l.cross(-ac)/max(.05,l.length_squared))*.80*V["inercia"]*(i+1)/3
                        o=o+tau*dt; o=o*min(1,14/(o.length+1e-9)); q=giro(o*dt)@q; q.normalize(); Q[k,i]=q; Om[k,i]=o; pa=q
            if cu:
                Ti=M1["torso"].inverted(); Tr=M1["torso"].to_quaternion()
                for _ in range(3):
                    JW={}
                    for k in CAD_:
                        p=M1["head"]@J[k][0]
                        for i in range(3): JW[k,i]=p; p=p+Q[k,i]@(J[k][i+1]-J[k][i])
                    hubo=False
                    for b,Lb in MU.items():
                        if b=="base": continue
                        k,i=b.split("-"); i=int(i)-1; peor=(0.004,None,None)
                        for p,W,ho in Lb:
                            y=Vector()
                            for g,x in W.items():
                                if g=="base": y+=(M1["head"]@p)*x
                                else: kk,ii=g.split("-"); ii=int(ii)-1; y+=(JW[kk,ii]+Q[kk,ii]@(p-J[kk][ii]))*x
                            s_,nn=hondo(Ti@y); v=ho-s_
                            if v>peor[0] and v<.7: peor=(v,y,Tr@nn)
                        if peor[1] is None: continue
                        hubo=True
                        for ii,fa in((i,.6),(i-1,.4)):
                            if ii<0: continue
                            r=peor[1]-JW[k,ii]; dq=r.cross(peor[2]*peor[0]*fa)/max(.15,r.length_squared)
                            if dq.length>.35: dq*=.35/dq.length
                            Q[k,ii]=(giro(dq)@Q[k,ii]).normalized(); ax=dq.normalized() if dq.length>1e-6 else Vector(); vo=Om[k,ii].dot(ax)
                            if vo<0: Om[k,ii]=Om[k,ii]-ax*vo*.8
                    if not hubo: break
            GU.append((f,M1["head"].to_quaternion().inverted(),dict(Q))); ant=M1
        if cu:                                                            # el roce con la ropa da tirones de un fotograma: se alisan en el espacio del mundo, donde el pelo ya va con retardo
            for _ in range(V["alisa"]):
                X=[g[2] for g in GU]; N=len(X); m4=lambda q,p:p if q.dot(p)>=0 else -p
                GU=[(f,hi,{j:((X[max(0,i-1)][j]*1+m4(X[max(0,i-1)][j],q[j])*2+m4(X[max(0,i-1)][j],X[min(N-1,i+1)][j]))).normalized() for j in q}) for i,(f,hi,q) in enumerate(GU)]
        for f,hi,Q in GU:
            FR.append(f)
            for k in CAD_:
                pa=Quaternion()
                for i in range(3):
                    D=hi@Q[k,i]; D=Quaternion().slerp(D,V["fuerza"]) if V["fuerza"]<1 else D; R=B[f"{k}-{i+1}"].matrix_local.to_quaternion(); q=R.inverted()@pa.inverted()@D@R; L_=K[f"{k}-{i+1}"]
                    if L_ and L_[-1].dot(q)<0: q.negate()
                    L_.append(q); pa=D
    if H.animation_data and H.animation_data.action: ac=H.animation_data.action; H.animation_data_clear(); ac.users==0 and bpy.data.actions.remove(ac)
    for b in H.pose.bones: b.rotation_quaternion=(1,0,0,0)
    if not FR: return 0
    for b in K: H.pose.bones[b].keyframe_insert("rotation_quaternion",frame=FR[0],group=b)
    FC={(f.data_path,f.array_index):f for l in H.animation_data.action.layers for s in l.strips for b in s.channelbags for f in b.fcurves}
    for b,L_ in K.items():
        for i in range(4):
            f=FC[f'pose.bones["{b}"].rotation_quaternion',i]; f.keyframe_points.add(len(FR)-1); co=np.empty(len(FR)*2,np.float32); co[::2]=FR; co[1::2]=[q[i] for q in L_]; f.keyframe_points.foreach_set("co",co); f.keyframe_points.foreach_set("interpolation",np.ones(len(FR),np.int32)); f.update()
    H.animation_data.action.name=n+"_hair-rig"; bpy.context.view_layer.update(); return len(FR)
