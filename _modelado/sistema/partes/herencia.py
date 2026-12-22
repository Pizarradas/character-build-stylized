# Lleva al personaje ya montado lo nuevo de la matriz, sin rehacerlo: claves que le falten y la posicion del cuello. Se puede repetir
CUELLO_=((-2.30,1),(-1.70,.78),(-1.10,.30),(-.50,0))                      # (altura, cuanto se va atras): la base queda atras y el craneo delante
def _cx(z,atras=1): return -.36-(.10+.19*atras)*float(np.interp(z,[a for a,_ in CUELLO_],[b for _,b in CUELLO_]))
def cuello_recto(me,atras=1):
    """inclina el cuello hacia delante segun sube. atras (ficha: cuello_atras): 1 de serie; 0 deja el cuerpo donde estaba, para melenas largas. Mide el eje que tenga, asi que repetirlo no acumula"""
    q=np.array([v.co[:] for v in me.vertices]); z=q[:,2]; Z=np.linspace(z.min(),z.max(),9); h=(Z[1]-Z[0])*.75
    c=[(lambda s:(s.min()+s.max())/2)(q[abs(z-a)<h][:,0]) for a in Z]; pf=np.polyfit(Z,c,3); pg=np.polyfit(Z,[_cx(a,atras) for a in Z],3); d=np.polyval(pg,z)-np.polyval(pf,z)
    if abs(d).max()<.02: return 0.0
    zc=Z[0]+.18; dx=float(np.polyval(pg,zc)-np.polyval(pf,zc))                # a la altura del cuello de la ropa
    if abs(dx)<.02: d=d-dx*np.clip((-1.2-z)/.6,0,1); dx=0.0               # la base se queda: la ropa no se mueve
    for v,x in zip(me.vertices,d): v.co.x+=float(x)
    return dx
def pesos_cuello(n):
    """reparto del cuello entre torso, cuello y cabeza (igual que esqueleto.py)"""
    K=bpy.data.objects[n+"_neck"]; g={k:K.vertex_groups.get(k) for k in("torso","neck","head")}
    if not all(g.values()): return
    s_=lambda a,b,z:(lambda t:t*t*(3-2*t))(min(1,max(0,(z-a)/(b-a)))); z0=min(v.co.z for v in K.data.vertices)
    for v in K.data.vertices:
        h=s_(-1.35,-.85,v.co.z); t=1-s_(z0+.32,z0+.90,v.co.z)
        for k,x in(("head",h),("torso",t*(1-h)),("neck",(1-t)*(1-h))): g[k].add([v.index],x,"REPLACE")
def cuello_en_sitio(n,atras=1):
    """el mismo cambio con el esqueleto y la ropa ya puestos"""
    O=bpy.data.objects; K=O[n+"_neck"]; A=O.get(n+"_rig"); dx=cuello_recto(K.data,atras); pesos_cuello(n)
    if not A: return dx
    if not dx and abs(A.data.bones["head"].head_local.x-float(np.mean([v.co.x for v in K.data.vertices if abs(v.co.z+.95)<.14])))<.02: return dx
    q=np.array([v.co[:] for v in K.data.vertices]); cx=lambda z:float((lambda s:(s.min()+s.max())/2)(q[abs(q[:,2]-z)<.14][:,0])); z0=float(q[:,2].min())
    X=dict(torso=cx(z0+.1),neck=cx(z0+.35),head=cx(-.95)); HJ=[o for o in del_dueno(n) if o.parent==A and o.parent_type=="BONE"]
    pie=lambda b:b.matrix_local@Matrix.Translation((0,b.length,0)); R={o:pie(A.data.bones[o.parent_bone])@o.matrix_parent_inverse for o in HJ}
    vl=bpy.context.view_layer; act=vl.objects.active; sel=[o for o in vl.objects if o.select_get()]; oc=A.hide_get()
    for o in sel: o.select_set(False)
    A.hide_set(False); vl.objects.active=A; bpy.ops.object.mode_set(mode="EDIT")
    for k,x in X.items(): e=A.data.edit_bones[k]; e.head.x=x; e.tail.x=x
    bpy.ops.object.mode_set(mode="OBJECT"); A.select_set(False); A.hide_set(oc)
    for o in sel: o.select_set(True)
    vl.objects.active=act
    for o in HJ: o.matrix_parent_inverse=pie(A.data.bones[o.parent_bone]).inverted()@Matrix.Translation((dx if o.parent_bone=="torso" else 0,0,0))@R[o]
    vl.update(); return dx
def hereda_boca(n):
    """labios, dientes y lengua nuevos de la matriz (aunque cambie su malla) y formas de la cara al dia. Conserva materiales, valores y las claves del menton"""
    O=bpy.data.objects; F=O[n+"_face"]; r=[]
    A,B=O["base_face"].data.shape_keys.key_blocks,F.data.shape_keys.key_blocks
    for k in A[1:]:
        if k.name in B:
            a=np.empty(len(k.data)*3,np.float32); b=a.copy(); k.data.foreach_get("co",a); B[k.name].data.foreach_get("co",b)
            if abs(a-b).max()>1e-5: B[k.name].data.foreach_set("co",a); r.append(k.name)
    for p in("lip-up","lip-low","teeth-up","teeth-low","tongue"):
        a,o=O["base_"+p],O.get(f"{n}_{p}")
        if not o: continue
        v=o.data; KV=v.shape_keys.key_blocks; X={k.name:[x.co-y.co for x,y in zip(k.data,KV[0].data)] for k in KV if k.name.startswith("m_")}; lim={k.name:(k.slider_min,k.slider_max) for k in KV}
        me=a.data.copy(); ms=list(v.materials); me.materials.clear(); [me.materials.append(m) for m in ms]
        for x,y in zip(me.polygons,a.data.polygons): x.material_index=y.material_index; x.use_smooth=True
        o.data=me; bpy.data.meshes.remove(v); me.name=f"{n}_{p}"; acopla(F,o); K=me.shape_keys.key_blocks
        for k,D in X.items():
            q=o.shape_key_add(name=k,from_mix=False); q.slider_min,q.slider_max=lim[k]; D=D if len(D)==len(q.data) else [D[0]]*len(q.data)      # dientes y lengua: el menton los mueve enteros
            for i,d in enumerate(D): q.data[i].co=K[0].data[i].co+d
            conduce(q,F,k)
    bpy.context.view_layer.update(); return r
def hereda_claves(n):
    """copia de la matriz las claves que falten en cara, nariz, labios, dientes y lengua; barba, bigote, arrugas y pecas las siguen"""
    O=bpy.data.objects; F=O[n+"_face"]; nuevas=[]
    def vincula(k): k.driver_remove("value"); d=k.driver_add("value").driver; d.type="AVERAGE"; v=d.variables.new(); v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path=f'key_blocks["{k.name}"].value'
    for p in("face","nose","lip-up","lip-low","teeth-up","teeth-low","tongue"):
        a,b=O["base_"+p],O.get(f"{n}_{p}")
        if not b: continue
        A,B=a.data.shape_keys.key_blocks,b.data.shape_keys.key_blocks
        for k in A[1:]:
            if k.name in B or k.name in("labio_alza.L","labio_alza.R","labio_baja.L","labio_baja.R"): continue
            q=b.shape_key_add(name=k.name,from_mix=False); q.value=0; q.slider_min,q.slider_max=k.slider_min,k.slider_max
            for i,x in enumerate(k.data): q.data[i].co=x.co
            if p=="face": nuevas.append(k.name)
            else: vincula(q)
    if not nuevas: return []
    KF=F.data.shape_keys.key_blocks; PZ=[o for o in del_dueno(n) if pieza(o.name).startswith(("line-","moustache","beard")) or o.get("sigue_piel")]
    if PZ:
        sk=F.data.shape_keys; dr=[d for d in (sk.animation_data.drivers if sk.animation_data else []) if not d.mute]; val={k.name:k.value for k in KF[1:]}; mo=[m for m in F.modifiers if m.type=="LATTICE" and m.show_viewport]
        ac=sk.animation_data.action if sk.animation_data else None; sl=sk.animation_data.action_slot if ac else None
        if ac: sk.animation_data.action=None
        for d in dr: d.mute=True
        for m in mo: m.show_viewport=False
        for k in KF[1:]: k.value=0
        b0,P_=ev(F); D={}
        for nm in nuevas: KF[nm].value=1; D[nm]=ev(F)[0]-b0; KF[nm].value=0
        T=BVHTree.FromPolygons([Vector(v) for v in b0],P_)
        def mueve(p,nm): q,_,i,_=T.find_nearest(p); vs=P_[i]; w=poly_3d_calc([Vector(b0[j]) for j in vs],q); return Vector(sum((D[nm][j]*x for j,x in zip(vs,w)),np.zeros(3)))
        for o in PZ:
            for nm in nuevas:
                if o.type=="MESH":
                    B=o.data.shape_keys.key_blocks[0].data; at=o.data.attributes.get("disco")
                    if at: G={}; [G.setdefault(at.data[i].value,[]).append(v.co.copy()) for i,v in enumerate(B)]; G={k:mueve(sum(x,Vector())/len(x),nm) for k,x in G.items()}; d=[G[at.data[i].value] for i in range(len(B))]
                    else: d=[mueve(v.co,nm) for v in B]
                    if max(x.length for x in d)<.002: continue
                    q=o.shape_key_add(name=nm,from_mix=False)
                    for i,x in enumerate(d): q.data[i].co=B[i].co+x
                else:
                    B=o.data.shape_keys.key_blocks[0].data; d=[[mueve(getattr(b,a),nm) for a in("co","handle_left","handle_right")] for b in B]
                    if max(x.length for y in d for x in y)<.002: continue
                    q=o.shape_key_add(name=nm,from_mix=False)
                    for b,e,y in zip(B,q.data,d):
                        for a,x in zip(("co","handle_left","handle_right"),y): setattr(e,a,getattr(b,a)+x)
                q.value=0; conduce(q,F,nm)
        for k in KF[1:]: k.value=val[k.name]
        for m in mo: m.show_viewport=True
        for d in dr: d.mute=False
        if ac: sk.animation_data.action=ac; sk.animation_data.action_slot=sl
    correctores(F); bpy.context.view_layer.update(); return nuevas
