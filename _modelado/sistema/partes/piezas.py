# Piezas opcionales que se activan desde la ficha: masas de pelo, ojos, orejas, rubor, marcas en la piel, anillos (ropa)
# ---- masa de pelo: secciones de 8 vertices + subdivision
def masa(s,nm,secc,sub=2):
    """secc: [(centro, eje ancho, eje grosor, medio ancho, medio grosor)]; jaula de quads."""
    bm=bmesh.new(); R=[]
    for c,u,v,a,b in secc:
        c,u,v=Vector(c),Vector(u).normalized(),Vector(v).normalized(); r=[]
        for k in range(8):
            t=math.radians(22.5+45*k); r.append(bm.verts.new(c+u*a*1.12*math.cos(t)+v*b*1.12*math.sin(t)))
        R.append(r)
    for A,B in zip(R,R[1:]):
        for k in range(8): bm.faces.new((A[k],A[(k+1)%8],B[(k+1)%8],B[k]))
    for r in (R[0],R[-1]):
        for k in range(3): bm.faces.new((r[k],r[k+1],r[6-k],r[7-k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(f"{s.p}-{nm}"); bm.to_mesh(me); bm.free(); me.materials.append(s.mat)
    o=bpy.data.objects.new(me.name,me); s.col.objects.link(o); o.parent=s.emp
    q=o.modifiers.new("Subdivision","SUBSURF"); q.levels=q.render_levels=sub; return o

def matp(nm,c,r=.5):
    m=bpy.data.materials.get(nm) or bpy.data.materials.new(nm); m.use_nodes=True; m.diffuse_color=(*c,1)
    for q in m.node_tree.nodes:
        if q.type=="BSDF_PRINCIPLED": q.inputs["Base Color"].default_value=(*c,1); q.inputs["Roughness"].default_value=r
    return m
def _pon(nm,d,CT,padre=None): o=bpy.data.objects.new(nm,d); CT.users_collection[0].objects.link(o); o.parent=padre or CT; return o
def _sub(o,n=2): q=o.modifiers.new("Subdivision","SUBSURF"); q.levels=q.render_levels=n; return o
def _orienta(bm,eje):
    """normales hacia fuera, segun la cara mas alejada en ese eje"""
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); f=max(bm.faces,key=lambda f:f.calc_center_median()[eje])
    if f.normal[eje]<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    for f in bm.faces: f.smooth=True
def curva(nm,P,R,gr,m,CT,padre=None,res=4):
    cu=bpy.data.curves.new(nm,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=gr; cu.bevel_resolution=res; cu.use_fill_caps=True; cu.materials.append(m)
    sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(P)-1); sp.use_smooth=True
    for b,p,r in zip(sp.bezier_points,P,R): b.co=p; b.radius=r; b.handle_left_type=b.handle_right_type="AUTO"
    return _pon(nm,cu,CT,padre)
def anillos(nm,AN,CT,m,eje=0,sub=2):
    """malla de quads a partir de anillos de puntos (todos con el mismo numero)"""
    bm=bmesh.new(); V=[[bm.verts.new(p) for p in r] for r in AN]; K=len(V[0])
    for A,B in zip(V,V[1:]):
        for k in range(K): bm.faces.new((A[k],A[(k+1)%K],B[(k+1)%K],B[k]))
    _orienta(bm,eje); me=bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); [me.materials.append(x) for x in (m if isinstance(m,(list,tuple)) else (m,))]
    return _sub(_pon(nm,me,CT),sub)
def ajustes(n,c,CT):
    """campos opcionales de la ficha: labios, nariz, rabillo, cuenca, iris_tam, raya, brillo, ceja_radios, parpado_inf, pestanas_ver, oreja"""
    O=bpy.data.objects; F=O[n+"_face"]; KB=F.data.shape_keys.key_blocks
    if c.get("labios") is False:                          # sin labios: los dientes solo se ven al abrir la boca
        for q in("up","low"): o=O[f"{n}_lip-{q}"]; o.hide_render=True; o.hide_set(True)
        F.data.materials[2]=F.data.materials[1]           # linea de un solo tono
        if "b_sellada" not in c.get("E",{}):              # cierra justo lo que esta abierta (una cara corta ya la aplasta)
            P=_reposo(F); B=[v.co for v in KB[0].data]; I={t[0]:int(i) for i,t in json.loads(F["etiquetas"]).items()}; a,b=I["m3_0"],I["m3_10"]; KB["b_sellada"].value=min(1,max(0,(P[a][2]-P[b][2])/(B[a].z-B[b].z)))
        d=KB["d_dentro"].driver_add("value").driver; d.type="SCRIPTED"; v=d.variables.new(); v.name="m"; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path='key_blocks["mandibula"].value'; d.expression="max(0,1-m*5)"
    for k,x in (c.get("cuenca") or {}).items():
        if k=="o_ojo": KB[k].driver_remove("value")
        KB[k].value=x
    if c.get("nariz"):                                    # mas pequena sin tocar la matriz: {escala, o [x,y,z]; pos: centro}; la cara esta cerrada debajo
        q=c["nariz"]; e=q["escala"]; e=Vector(e if isinstance(e,list) else (e,)*3); p=Vector(q.get("pos",(.60,0,-.50))); o=O[n+"_nose"]; o.scale=e; o.location=p-Vector([a*b for a,b in zip(e,p)])+Vector(q.get("mueve",(0,0,0)))
        me=F.data; cr=me.attributes.get("crease_edge")       # el asiento de la nariz grande queda a la vista: se suaviza
        TG={int(i) for i in json.loads(F["etiquetas"])}; AS=[x for x in me.edges if x.use_edge_sharp or (cr and cr.data[x.index].value>.5)]
        for x in AS:
            x.use_edge_sharp=False
            if cr: cr.data[x.index].value=0
    if c.get("iris_tam"):
        a0,a1=c["iris_tam"]
        for p in O[n+"_eye.L"].data.polygons: a=math.degrees(p.center.angle(Vector((1,0,0)))); p.material_index=2 if a<a0 else 1 if a<a1 else 0
        matp(n+"_white",(.93,.93,.92),.15); matp(n+"_dark",(.012,.010,.014),.1)
        for L in "LR": _sub(O[f"{n}_eye.{L}"])
    for L,s in (("L",1),("R",-1)):
        e=O[f"{n}_eye.{L}"]
        if c.get("raya"):                                 # [angulo de lagrimal a rabillo, grosor]
            lu=O[f"{n}_lid-up.{L}"]; P=[]; U=c["raya"][-1][0]
            for t,w in c["raya"]: a=math.radians(t*s); h=c.get("rabillo",1) if t==U else 0; r=.215*c.get("raya_radio",1.065)+.05*h; P.append((math.cos(a)*r,math.sin(a)*r,.006+.024*h))
            lr=curva(f"{n}_liner.{L}",P,[w for _,w in c["raya"]],.021,matp(n+"_liner",(.012,.012,.016),.4),CT,lu)
            d=lr.driver_add("rotation_euler",1).driver; d.type="SCRIPTED"; v=d.variables.new(); v.name="r"; v.type="SINGLE_PROP"; v.targets[0].id=lu; v.targets[0].data_path="rotation_euler[1]"; d.expression="max(0,-r-.84)"      # ojo muy abierto: la raya se queda en el borde visible
        if c.get("brillo"):
            B=c["brillo"]; d=Vector(B[:3]).normalized(); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=8,radius=B[3] if len(B)>3 else .036)
            me=bpy.data.meshes.new(n+"_glint"); bm.to_mesh(me); bm.free(); me.materials.append(matp(n+"_glint",(1,1,1),.2)); [setattr(p,"use_smooth",True) for p in me.polygons]
            if len(B)>4: q=next(q for q in me.materials[0].node_tree.nodes if q.type=="BSDF_PRINCIPLED"); q.inputs["Emission Color"].default_value=(1,1,1,1); q.inputs["Emission Strength"].default_value=B[4]
            o=_pon(f"{n}_glint.{L}",me,CT); o.location=e.location+d*.215*e.scale.x; o.rotation_euler=d.to_track_quat("Z","Y").to_euler(); o.scale=(1,1,.25)
        if c.get("ceja_radios"):
            br=O[f"{n}_brow.{L}"].data
            for bp in (br.splines[0].bezier_points,*[q.data for q in br.shape_keys.key_blocks]):
                for b,r in zip(bp,c["ceja_radios"]): b.radius=r
        if c.get("ceja_fuera"): O[f"{n}_brow.{L}"].location.x+=c["ceja_fuera"]
        if c.get("parpado_inf"): o=O[f"{n}_lid-low.{L}"]; o.scale=[x*c["parpado_inf"] for x in o.scale]      # escondido: la piel cine el ojo
        for k in("up","low"):
            d=O[f"{n}_lid-{k}.{L}"].data; bm=bmesh.new(); bm.from_mesh(d); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-4); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=1e-5); bm.to_mesh(d); bm.free()      # polos duplicados
            if c.get("pestanas_ver") is False: o=O[f"{n}_lash-{k}.{L}"]; o.hide_render=True; o.hide_set(True)
    if c.get("oreja"): oreja(n,c["oreja"],CT)
def oreja(n,E,CT):
    """oreja con relieve. E: ancho, alto, pos, giro, anillos [escala, hacia fuera, adelante], pendientes (opcional)"""
    old=bpy.data.objects[n+"_ears"]; od=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(od); bm=bmesh.new(); K=12; AN=[]
    for e,fuera,dx in E["anillos"]:
        r=[]
        for k in range(K): a=2*math.pi*k/K; x=math.cos(a)*E["ancho"]*(1+.18*math.sin(a)); z=math.sin(a)*E["alto"]; pn=E.get("punta",0)*max(0,math.sin(a+.25))**5; r.append(bm.verts.new(((x-.45*pn)*e+dx,fuera+.10*pn,(z+pn)*e-.03*(1-e))))
        AN.append(r)
    for A,B in zip(AN,AN[1:]):
        for k in range(K): bm.faces.new((A[k],A[(k+1)%K],B[(k+1)%K],B[k]))
    for k in range(5): r=AN[-1]; bm.faces.new((r[k],r[k+1],r[10-k],r[11-k]))
    _orienta(bm,1); me=bpy.data.meshes.new(n+"_ear"); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials[n+"_skin"])
    for L,s in (("L",1),("R",-1)):
        m2=me if s>0 else me.copy()
        if s<0: m2.transform(Matrix.Scale(-1,4,(0,1,0))); m2.flip_normals()
        o=_pon(f"{n}_ear.{L}",m2,CT); m2.name=o.name; x,y,z=E["pos"]; o.location=(x,y*s,z); rx,ry,rz=E["giro"]; o.rotation_euler=(math.radians(rx)*s,math.radians(ry),math.radians(rz)*s); _sub(o)
        if E.get("pendientes"):                           # [x, z] en la oreja
            bpy.context.view_layer.update(); T=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
            for i,(px,pz) in enumerate(E["pendientes"]):
                h=T.ray_cast(Vector((px,2*s,pz)),Vector((0,-s,0)))[0]
                if not h: continue
                bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=8,radius=.02); ms=bpy.data.meshes.new(f"{n}_ear-stud-{i+1:02d}.{L}"); bm.to_mesh(ms); bm.free(); ms.materials.append(matp(n+"_stud",(.02,.015,.02),.25)); [setattr(p,"use_smooth",True) for p in ms.polygons]
                q=_pon(ms.name,ms,CT,o); q.location=h
def rubor(n,c,CT):
    """mancha de color en mejillas, nariz y orejas: atributo 'rubor' mezclado en la piel. c['rubor']: color, centro, radio, fuerza"""
    R=c["rubor"]; O=bpy.data.objects; F,N=O[n+"_face"],O[n+"_nose"]; TG={int(a):b[0] for a,b in json.loads(N["etiquetas"]).items()}; (cy,cz),(ry,rz)=R.get("centro",(.46,-.56)),R.get("radio",(.22,.20)); fu=R.get("fuerza",.75); nf=R.get("nariz",1)
    for o in [o for o in (F,N,O.get(n+"_ear.L"),O.get(n+"_ear.R"),O.get(n+"_ears"),O[n+"_neck"]) if o]:
        at=o.data.attributes.new("rubor","FLOAT","POINT")
        for v in o.data.vertices:
            w=0
            if o is N and TG.get(v.index," ")[0][:1] in "0agbnm": u=min(1,max(0,(-.28-v.co.z)/.22)); w=(.10+.40*u*u*(3-2*u))*nf
            elif o in (F,N): w=fu*math.exp(-((abs(v.co.y)-cy)/ry)**2-((v.co.z-cz)/rz)**2) if v.co.x>0 else 0
            elif pieza(o.name).startswith("ear"): w=.35*R.get("orejas",1)
            if o is F and R.get("ojos") and v.co.x>0: w=max(w,R["ojos"]*math.exp(-((abs(v.co.y)-.31)/.27)**2-((v.co.z+.17)/.20)**2))      # sombra alrededor de los ojos
            at.data[v.index].value=w
    nt=bpy.data.materials[n+"_skin"].node_tree; bs=next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED")
    for x in list(nt.nodes):
        if x.type in("ATTRIBUTE","MIX"): nt.nodes.remove(x)
    a=nt.nodes.new("ShaderNodeAttribute"); a.attribute_name="rubor"; m=nt.nodes.new("ShaderNodeMix"); m.data_type="RGBA"; A_=[x for x in m.inputs if x.type=="RGBA"]; A_[0].default_value=(*srgb(*c["piel"]),1); A_[1].default_value=(*srgb(*R["color"]),1)
    nt.links.new(a.outputs["Fac"],m.inputs[0]); nt.links.new([x for x in m.outputs if x.type=="RGBA"][0],bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value=.55
def marcas(n,c,CT):
    """lunares y trazos pegados a la piel en reposo. c['marcas']: [{nombre, puntos:[[y,z]..], grosor, color}]; un punto = lunar; pecas:[[y,z,radio]..] = muchas en una pieza. Siguen los gestos (seguir.py)"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];C=[]
    for q in("_face","_nose"):
        e=bpy.data.objects[n+q].evaluated_get(dg); m=e.to_mesh(); M=e.matrix_basis; k=len(V); V+=[M@v.co for v in m.vertices]; C+=[[k+j for j in p.vertices] for p in m.polygons]; e.to_mesh_clear()
    T=BVHTree.FromPolygons(V,C)
    for q in c["marcas"]:
        mt=matp(f"{n}_{q.get('material','mark')}",srgb(*q["color"]),.6); P=[]
        for y,z,*_ in q.get("pecas") or q["puntos"]: h=T.ray_cast(Vector((4,y,z)),Vector((-1,0,0))); P.append((h[0],h[1]))
        if len(P)==1 or q.get("pecas"):                   # discos en el espacio del personaje, para que sigan la piel
            bm=bmesh.new(); rs=[x[2] for x in q["pecas"]] if q.get("pecas") else [q["grosor"]]; ly=bm.verts.layers.int.new("disco")
            for nd,((h,nn),r_) in enumerate(zip(P,rs)): vd=bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=6,radius=r_,matrix=Matrix.LocRotScale(h,nn.to_track_quat("Z","Y"),Vector((1,1,q.get("relieve",.3)))))["verts"]; [x.__setitem__(ly,nd) for x in vd]
            me=bpy.data.meshes.new(f"{n}_{q['nombre']}"); bm.to_mesh(me); bm.free(); me.materials.append(mt); [setattr(p,"use_smooth",True) for p in me.polygons]
            o=_pon(me.name,me,CT)
        else: o=curva(f"{n}_{q['nombre']}",[p for p,_ in P],q.get("radios") or [.5]+[1]*(len(P)-2)+[.5],q["grosor"],mt,CT)
        o["sigue_piel"]=1

def camiseta(n,c,CT):
    """camiseta ancha con mangas y brazos cortados. c['camiseta']: color, alto (sube el cuerpo), manga.L, manga.R, panel, bloque (colores RGB; todo opcional menos color)"""
    R=c["camiseta"]; K=24; M=lambda k,q:matp(f"{n}_{k}",srgb(*q),.8); T0=M("shirt",R["color"]); P1=M("shirt-panel",R.get("panel",R["color"])); P2=M("shirt-block",R.get("bloque",R["color"])); SK=bpy.data.materials[n+"_skin"]
    nk=bpy.data.objects[n+"_neck"].data; q=np.array([v.co[:] for v in nk.vertices]); z0=float(q[:,2].min())+R.get("alto",0); cx=float(q[abs(q[:,2]-z0-.15)<.12][:,0].mean()) if (abs(q[:,2]-z0-.15)<.12).any() else float(q[q[:,2]<q[:,2].min()+.1][:,0].mean())
    an=lambda z,x,rx,ry,e=2.3,inc=0:[(cx+x+rx*math.copysign(abs(math.cos(a))**(2/e),math.cos(a)),ry*math.copysign(abs(math.sin(a))**(2/e),math.sin(a)),z-inc*math.cos(a)) for a in [2*math.pi*k/K for k in range(K)]]
    A=[an(z0+.16,.0,.27,.30,2,.05),an(z0+.21,.0,.30,.33,2,.05),an(z0+.16,.0,.34,.38,2,.05),an(z0+.06,-.02,.36,.50,2.1,.04),an(z0-.10,-.03,.40,.66,2.3,.02),an(z0-.34,-.02,.45,.72,2.4),an(z0-.72,.0,.48,.71,2.4),an(z0-1.1,.0,.50,.74,2.4),an(z0-1.5,.0,.52,.78,2.4),an(z0-1.86,.0,.53,.80,2.4),an(z0-1.90,.0,.50,.77,2.4),an(z0-1.80,.0,.47,.73,2.4)]
    o=anillos(n+"_shirt",A,CT,(T0,P1,P2))
    for p in o.data.polygons:                                            # zonas por fila y columna de la malla: cortes limpios
        f,k=p.index//K,p.index%K
        if f>=3 and 17<=k<=21: p.material_index=1
        if f==6 and (k>=22 or k<=1): p.material_index=2
    for L,s in(("L",1),("R",-1)):
        S0=Vector((cx-.02,.50*s,z0-.12)); D=Vector((.10,.52*s,-1)).normalized(); u=Vector((1,0,0)); u=(u-D*u.dot(D)).normalized(); v=D.cross(u)
        tubo=lambda nm,T,m:anillos(f"{n}_{nm}.{L}",[[S0+D*t+u*math.cos(a)*r1+v*math.sin(a)*r2 for a in [2*math.pi*k/12 for k in range(12)]] for t,r1,r2 in T],CT,m)
        tubo("sleeve",[(-.10,.24,.16),(.05,.33,.26),(.35,.37,.31),(.75,.41,.35),(1.02,.43,.37),(1.06,.42,.36),(1.0,.39,.33),(.8,.37,.31)],M("sleeve."+L if R.get("manga."+L) else "shirt",R.get("manga."+L,R["color"])))
        tubo("arm",[(.45,.17,.16),(.8,.175,.165),(1.2,.165,.155),(1.62,.15,.14),(1.66,.10,.09),(1.661,.01,.01)],SK)

def ceja_ajustada(n,c,CT):
    """asienta la ceja sobre la piel real del personaje (cara + parpado) en reposo y le da puntas redondeadas.
    c['ceja_forma']: perfil [[0..1 de dentro a fuera, grosor], ...]. Mueve igual todas las claves: los gestos no cambian"""
    O=bpy.data.objects; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];C=[]; inv=CT.matrix_world.inverted()
    for q in("face","lid-up.L","lid-up.R"):
        e=O[f"{n}_{q}"].evaluated_get(dg); m=e.to_mesh(); M=inv@e.matrix_world; k=len(V); V+=[M@v.co for v in m.vertices]; C+=[[k+j for j in p.vertices] for p in m.polygons]; e.to_mesh_clear()
    T=BVHTree.FromPolygons(V,C)
    def piel(y,z): h=T.ray_cast(Vector((4,y,z)),Vector((-1,0,0)))[0]; return h.x if h else None
    F=c["ceja_forma"]; cu=bpy.data.curves.new(n+"_brow-taper","CURVE"); cu.dimensions="2D"; cu.resolution_u=16; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(F)-1)
    for b,(x,y) in zip(sp.bezier_points,F): b.co=(x,y,0); b.handle_left_type=b.handle_right_type="AUTO"
    b=sp.bezier_points[0]; b.handle_left_type=b.handle_right_type="FREE"; b.handle_left=b.co; b.handle_right=(b.co.x,b.co.y+(F[1][1]-b.co.y)*.6,0)      # punta interior redonda
    tp=_pon(cu.name,cu,CT); tp.hide_render=True; tp.hide_set(True)
    BZ=lambda t:((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3)
    for L in "LR":
        o=O[f"{n}_brow.{L}"]; kb=o.data.shape_keys.key_blocks; bp=o.data.splines[0].bezier_points
        g=lambda d:[d[0].co,d[0].handle_right,d[1].handle_left,d[1].co,d[1].handle_right,d[2].handle_left,d[2].co]
        B=[v.copy() for v in g(kb[0].data)]; P=[v.copy() for v in B]
        for k in kb[1:]:
            if k.value: P=[p+(q-b)*k.value for p,q,b in zip(P,g(k.data),B)]
        if c.get("ceja_recta"):                                           # [alto por dentro, alto por fuera]: recta en reposo; los gestos se suman igual
            za,zb=c["ceja_recta"]; y0,y1=P[0].y,P[6].y; dz=[za+(zb-za)*(q.y-y0)/(y1-y0)-q.z for q in P]
            for k in kb:
                for v,z in zip(g(k.data),dz): v.z+=z
                k.data[0].handle_left.z+=dz[0]; k.data[2].handle_right.z+=dz[6]
            for q,z in zip(P,dz): q.z+=z
        r=o.data.bevel_depth*max(F,key=lambda f:f[1])[1]; A=[];Y=[]
        for i in(0,3):
            for j in range(13):
                w=BZ(j/12); s=sum((P[i+q]*w[q] for q in range(4)),Vector()); X=[x for x in(piel(s.y,s.z+dz) for dz in(-r,-r/2,0,r/2,r)) if x is not None]
                if X: f=[0]*7; [f.__setitem__(i+q,w[q]) for q in range(4)]; A.append(f); Y.append(max(X)+r*.30-s.x)
        A,Y=np.array(A),np.array(Y); ha,hb=(P[3]-P[2]).length,(P[4]-P[3]).length; liso=[0,0,-hb/(ha+hb),1,-ha/(ha+hb),0,0]; qx=-sum(l*p.x for l,p in zip(liso,P))      # sin quiebro en el punto central
        px=np.array([p.x for p in P]); D2=np.zeros((5,7)); [D2.__setitem__((i,slice(i,i+3)),(1,-2,1)) for i in range(5)]      # arco suave: sin ondas aunque la piel haga bulto
        d=np.linalg.lstsq(np.vstack([A,3*D2,[8*l for l in liso]]),np.concatenate([Y,-3*D2@px,[8*qx]]),rcond=None)[0]; d+=max(0,float((Y-A@d).max())-r*.15)      # nunca por debajo de la piel
        for k in kb:
            for v,x in zip(g(k.data),d): v.x+=float(x)
            k.data[0].handle_left.x+=float(d[0]); k.data[2].handle_right.x+=float(d[6])
            for q in k.data: q.radius=1
        for q in bp: q.radius=1
        for a,b in zip(bp,kb[0].data): a.co=b.co; a.handle_left=b.handle_left; a.handle_right=b.handle_right
        o.location.x=0; o.data.taper_object=tp; o.data.taper_radius_mode="MULTIPLY"; o.data.resolution_u=24; o.data.use_fill_caps=True
        if c.get("ceja_plana"):                                           # cuña de canto vivo en vez de rollo; ceja_plana = grosor respecto al alto
            q=O.get(n+"_brow-profile")
            if not q:
                w=o.data.bevel_depth; h=w*c["ceja_plana"]; e=min(w,h)*.35; pf=bpy.data.curves.new(n+"_brow-profile","CURVE"); pf.dimensions="2D"; sp=pf.splines.new("POLY"); Z=[(h,w-e),(h-e,w),(e-h,w),(-h,w-e),(-h,e-w),(e-h,-w),(h-e,-w),(h,e-w)]; sp.points.add(7); sp.use_cyclic_u=True
                for a,b in zip(sp.points,Z): a.co=(*b,0,1)
                q=_pon(pf.name,pf,CT); q.hide_render=True; q.hide_set(True)
            o.data.twist_mode="Z_UP"; o.data.bevel_mode="OBJECT"; o.data.bevel_object=q

def _reposo(F):
    """posicion de cada vertice de la malla base con los valores actuales de las claves"""
    bpy.context.view_layer.update(); K=F.data.shape_keys.key_blocks; P=np.array([v.co for v in K[0].data]); B=P.copy()
    for k in K[1:]:
        if k.value: P+=(np.array([v.co for v in k.data])-B)*k.value
    return P
def _conduce(kb,F,n):
    d=kb.driver_add("value").driver; d.type="AVERAGE"; v=d.variables.new(); v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path=f'key_blocks["{n}"].value'
def menton(n,c,CT):
    """barbilla por claves de la cara (viajan con la piel: al abrir la boca no empujan el labio). c['menton']: m_redondo, m_boca, m_liso; dientes, lengua y labios las siguen"""
    sv=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); F=bpy.data.objects[n+"_face"]
    G=lambda x,y:math.exp(-(y/.40)**2)*sv(x,-.05,.45)
    FN={"m_redondo":lambda x,y,z:(.20*G(x,y)*sv(-z,.82,.98)*(1-sv(-z,1.22,1.45)),y*.30*math.exp(-(y/.50)**2)*sv(x,-.25,.30)*sv(-z,.84,1.02)*(1-sv(-z,1.22,1.45)),-.02*G(x,y)*sv(-z,.90,1.08)*(1-sv(-z,1.30,1.5))),
        "m_boca":lambda x,y,z:(-.10*G(x,y)*math.exp(-((z+.78)/.11)**2),0,0),
        "m_liso":lambda x,y,z:(-.010*math.exp(-(y/.04)**2-((z+.72)/.13)**4) if x>.3 else 0,0,0)}
    for q in("face","lip-up","lip-low","teeth-up","teeth-low","tongue"):
        o=bpy.data.objects[f"{n}_{q}"]; P=_reposo(o); B=o.data.shape_keys.key_blocks[0].data
        for k,f in FN.items():
            kb=o.shape_key_add(name=k,from_mix=False); kb.slider_min,kb.slider_max=-.5,1.5
            for i,w in enumerate(P): kb.data[i].co=B[i].co+Vector(f(w[0],w[1],w[2]) if q[:2] in("fa","li") else f(max(w[0],.62),0,-.78))
            kb.value=c["menton"].get(k,0)
            if q!="face": _conduce(kb,F,k)

# ---- traje: americana abierta, camisa desabrochada y pecho. Todo sale de la misma superficie de torso, cada capa un poco mas fuera
TORSO_F=[(.16,0,.27,.31,2),(.04,-.02,.34,.47,2),(-.07,-.03,.39,.70,2.1),(-.20,-.03,.43,.90,2.3),(-.44,-.02,.47,.97,2.5),(-.80,0,.50,.95,2.4),(-1.20,0,.51,.90,2.4),(-1.60,0,.50,.87,2.4),(-2.0,0,.51,.89,2.4)]      # alto, adelante, medio fondo, medio ancho, forma
def traje(n,c,CT):
    """c['traje']: chaqueta, camisa, solapa, panuelo, boton (colores RGB), alto (sube el cuerpo), escote (0..1)"""
    R=c["traje"]; M=lambda k,q,r=.8:matp(f"{n}_{k}",srgb(*q),r); SK=bpy.data.materials[n+"_skin"]; JA=M("jacket",R["chaqueta"],R.get("brillo_tela",.8)); SO=M("jacket-lapel",R.get("solapa",R["chaqueta"]),.6); CA=M("shirt",R.get("camisa") or R["camiseta"]); BO=M("button",R.get("boton",(200,200,205)),.35)
    q=np.array([v.co[:] for v in bpy.data.objects[n+"_neck"].data.vertices]); z0=float(q[:,2].min())+R.get("alto",0); cx=float(q[abs(q[:,2]-z0-.15)<.12][:,0].mean()); W=len(TORSO_F)-1
    def fila(t):
        t=min(max(t,0),W-1e-6); i=int(t); f=t-i; G=[TORSO_F[min(max(i+k,0),W)] for k in(-1,0,1,2)]; return [.5*(2*b+(c_-a)*f+(2*a-5*b+4*c_-d)*f*f+(3*b-a-3*c_+d)*f**3) for a,b,c_,d in zip(*G)]
    def pt(a,t,o=0):                                                      # a: 0 delante, pi detras
        z,x,rx,ry,e=fila(t); ca,sa=math.cos(a),math.sin(a); sube=o*max(0,1-t/3); return Vector((cx+x+(rx+o)*math.copysign(abs(ca)**(2/e),ca),(ry+o*.7)*math.copysign(abs(sa)**(2/e),sa),z0+z+sube))
    def an(y,t): _,_,_,ry,e=fila(t); y=max(-.98,min(.98,y/ry)); return math.copysign(math.asin(abs(y)**(e/2)),y)      # angulo que deja el borde a esa distancia del centro
    ip=lambda T,t:next((y0+(y1-y0)*(lambda k:k*k*(3-2*k))((t-a)/(b-a)) for (a,y0),(b,y1) in zip(T,T[1:]) if a<=t<=b),T[-1][1] if t>T[0][0] else T[0][1])
    def malla(nm,V,m,gr=0,sub=2,mod=None):
        bm=bmesh.new(); Q=[[bm.verts.new(p) for p in r] for r in V]
        for A,B in zip(Q,Q[1:]):
            for k in range(len(A)-1): bm.faces.new((A[k],A[k+1],B[k+1],B[k]))
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); f=max(bm.faces,key=lambda f:f.calc_center_median().x)
        if f.normal.x<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
        for f in bm.faces: f.smooth=True
        me=bpy.data.meshes.new(f"{n}_{nm}"); bm.to_mesh(me); bm.free(); me.materials.append(m); o=_pon(me.name,me,CT)
        if gr: q=o.modifiers.new("Grosor","SOLIDIFY"); q.thickness=gr; q.offset=1
        return _sub(o,sub)
    def prenda(nm,borde,T,o,m,gr,cols=22):
        """vuelta entera desde el borde izquierdo de la abertura, por la espalda, hasta el derecho"""
        V=[]
        for t in T: a=an(ip(borde,t),t); b=2*math.pi-a; V.append([pt(a+(b-a)*k/cols,t,o) for k in range(cols+1)])
        return malla(nm,V,m,gr)
    esc=R.get("escote",1); T9=[0,.5,1,1.5,2,2.6,3.2,4,5,6,7,8]
    malla("chest",[[pt(2*math.pi*k/20,t,-.035) for k in range(21)] for t in(0,.5,1,1.6,2.3,3,4,5,6)],SK)
    def mangas():
        for L,s in(("L",1),("R",-1)):
            S0=Vector((cx-.03,.80*s,z0-.34)); D=Vector((.06,.20*s,-1)).normalized(); u=Vector((1,0,0)); u=(u-D*u.dot(D)).normalized(); v=D.cross(u)
            anillos(f"{n}_sleeve.{L}",[[S0+D*t+u*math.cos(k*math.pi/6)*r1+v*math.sin(k*math.pi/6)*r2 for k in range(12)] for t,r1,r2 in [(-.24,.10,.08),(-.20,.24,.18),(-.06,.34,.26),(.2,.37,.29),(.7,.34,.27),(1.2,.31,.25),(1.62,.30,.24),(1.64,.27,.21),(1.5,.26,.20)]],CT,JA)
    if R.get("tipo")=="abierta":                                          # el pecho sube pegado al cuello y se abre en curva: sin escalon
        def ani(h,ex):                                                    # anillo del cuello a esa altura, ex hacia fuera
            w=q[abs(q[:,2]-(z0+h))<.16]; w=w if len(w) else q[q[:,2]<q[:,2].min()+.2]; x0,x1,y=w[:,0].min(),w[:,0].max(),abs(w[:,1]).max(); return lambda a:Vector(((x0+x1)/2+((x1-x0)/2+ex)*math.cos(a),(y+ex)*math.sin(a),z0+h))
        pe=bpy.data.objects[n+"_chest"]; me=pe.data; bpy.data.objects.remove(pe); bpy.data.meshes.remove(me); A_=[ani(.34,-.13),ani(.25,-.045),ani(.13,.055),ani(.01,.15)]; W_=[2*math.pi*k/20 for k in range(21)]
        malla("chest",[[f(a) for a in W_] for f in A_]+[[ani(-.10,.25)(a).lerp(pt(a,2.4,-.035),.5) for a in W_]]+[[pt(a,t,-.035) for a in W_] for t in(3.2,4,5,6)],SK)
    if R.get("tipo")=="abierta":                                          # chaqueta abierta de punto, cuello corto y pespunte; debajo, camiseta de escote amplio
        B=R.get("baja",4.4); malla("shirt",[[pt(2*math.pi*k/24,t+(B+(8-B)*(t-.8)/7.2-t)*max(0,math.cos(2*math.pi*k/24))**1.2,.02) for k in range(25)] for t in(.8,1.2,1.7,2.2,2.8,3.4,4.2,5,6,7,8)],CA,.02)
        VJ=[(0,.40),(1,.47),(2,.44),(3,.37),(4.5,.27),(6,.22),(8,.24)]; prenda("jacket",VJ,T9,.085,JA,.05)
        S_=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
        def ba(x):                                                        # x: 0 nuca, 1 bajo; banda doblada que recorre el borde entero
            t=.1+7.8*max(0,x-.3)/.7; a=an(ip(VJ,t),t) if x>=.3 else math.pi+(an(ip(VJ,.1),.1)-math.pi)*S_(x,0,.3)**.9; p=pt(a,t,.10); f=pt(a,t,.2)-pt(a,t,0); f.z=0; f.normalize(); l=pt(a+.05,t,.10)-p; l.normalize(); u=1-S_(x,.28,.42); k=l*(1-u)+(f*.75+Vector((0,0,-.65)))*u; al=Vector((0,0,.13*u))
            return [p-k*.01,p+al*.8+f*.03,p+al+f*.06+k*.05,p+al*.4+f*.07+k*.17,p+f*.045+k*.22]
        xs=[0,.08,.16,.23,.3,.36,.43,.52,.62,.74,.87,1]; malla("jacket-collar",[[Vector((p.x,-p.y,p.z)) for p in ba(x)] for x in xs[:0:-1]]+[ba(x) for x in xs],SO,.035)
        HI=M("jacket-stitch",R.get("pespunte",(10,10,12)),.5)
        for L,s in(("L",1),("R",-1)):
            cu=bpy.data.curves.new(f"{n}_jacket-stitch.{L}","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.017; cu.bevel_resolution=2; cu.use_fill_caps=True; cu.materials.append(HI)
            for i in range(30):
                q=ba(.04+.92*i/29); a_,b_=q[3],q[4]; m=(a_+b_)/2; w=(b_-a_); fu=Vector((m.x-cx,m.y,0)).normalized()*.035; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(2)
                for h,e in zip(sp.bezier_points,(a_-w*.7+fu*.55,m+fu*.95,b_+w*1.5+fu*.25)): h.co=(e.x,e.y*s,e.z); h.handle_left_type=h.handle_right_type="AUTO"
            _pon(cu.name,cu,CT)
        mangas(); return
    if R.get("tipo")=="sudadera":                                         # camiseta de cuello redondo y sudadera abierta con capucha caida
        vuelta_=lambda nm,ts,o,m,gr:malla(nm,[[pt(2*math.pi*k/24,t+(1.15*max(0,math.cos(2*math.pi*k/24))**1.5 if t<3 else 0)*(1-t/3),o) for k in range(25)] for t in ts],m,gr)
        vuelta_("shirt",[.55,.9,1.3,1.8,2.4,3.2,4,5,6,7,8],.02,CA,.02); vuelta_("shirt-rib",[.50,.62,.78],.045,M("shirt-rib",[x*.8 for x in R["camiseta"]]),.018)
        VJ=[(0,.36),(1,.36),(2,.31),(3,.25),(5,.21),(8,.25)]; prenda("jacket",VJ,T9,.085,JA,.04)
        def cap(x):                                                       # x: 0 nuca, 1 punta delante
            t=.25+2.1*max(0,x-.5)/.5; a=math.pi+(an(ip(VJ,t),t)-math.pi)*min(1,x/.62) if x<.62 else an(ip(VJ,t),t); p=pt(a,t,.10); f=pt(a,min(t,1),.2)-pt(a,min(t,1),0); f.z=0; f.normalize(); g=1-.62*S_(x,.25,1)
            return [p+Vector((0,0,-.02)),p+Vector((0,0,.15*g))+f*.02,p+Vector((0,0,.22*g))+f*.11*g,p+Vector((0,0,.13*g))+f*.27*g,p+Vector((0,0,-.10*g))+f*.35*g,p+Vector((0,0,-.36*g))+f*.30*g,p+Vector((0,0,-.46*g))+f*.10*g]
        S_=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); xs=[0,.12,.25,.38,.5,.62,.74,.86,1]
        malla("jacket-hood",[[Vector((p.x,-p.y,p.z)) for p in cap(x)] for x in xs[:0:-1]]+[cap(x) for x in xs],SO,.04)
        ZI=M("jacket-zip",R.get("cremallera",(150,150,158)),.35); ts=[2.1,2.6,3.2,4,5,6,7,7.95]
        for L,s in(("L",1),("R",-1)):
            malla("jacket-zip."+L,[[(lambda p:Vector((p.x,p.y*s,p.z)))(pt(an(ip(VJ,t)+d,t),t,.135)) for d in(-.012,.012,.036)] for t in ts],ZI,.012)
            Q=[cap(.97)[2]+Vector((.03,.02,0))]+[pt(an(ip(VJ,t)+.075+.02*w,t),t,.165) for t,w in((2.9,0),(3.4,1),(3.9,.3),(4.25+.25*(s>0),0))]
            curva(f"{n}_jacket-cord.{L}",[Vector((p.x,p.y*s,p.z)) for p in Q],[1]*5,.017,M("jacket-cord",R.get("cordon",(214,210,206)),.6),CT); e=Q[-1]; e2=e+Vector((.0,.004,-.09)); curva(f"{n}_jacket-cord-tip.{L}",[Vector((p.x,p.y*s,p.z)) for p in(e,e2)],[1,1],.026,ZI,CT)
        mangas(); return
    VC=[(0,.20),(1,.20),(2,.165),(3,.13),(3+1.6*esc,.0),(8,-.0)]; prenda("shirt",VC,T9,.02,CA,.02)
    VJ=[(0,.40),(1,.40),(2,.40),(3,.39),(4,.34),(5,.22),(5.9,.02),(7,.05),(8,.20)]; prenda("jacket",VJ,T9,.085,JA,.035)
    def tira(nm,F_,ss,m,gr,esp=True):
        o=malla(nm,[F_(x) for x in ss],m,gr,2)
        for x in(("L",1),("R",-1)) if esp else ():
            w=o if x[1]==1 else o.copy()
            if x[1]==-1:
                w.data=o.data.copy(); CT.users_collection[0].objects.link(w)
                for v in w.data.vertices: v.co.y*=-1
                w.data.flip_normals()
            w.name=w.data.name=f"{n}_{nm}.{x[0]}"
        return o
    def vuelta(nm,F_,ss,m,gr): malla(nm,[[Vector((p.x,-p.y,p.z)) for p in F_(x)] for x in ss[:0:-1]]+[F_(x) for x in ss],m,gr,2)      # de punta a punta por la nuca
    # cuello de la camisa: pie que sube, doblez y hoja que cae hasta la punta
    def cuello(x):                                                        # x: 0 nuca, 1 delante, 1.35 punta
        t=.15+1.35*max(0,x-.55)**1.2+.0; a=math.pi+(an(ip(VC,t)-.012,t)-math.pi)*min(1,x); p=pt(a,t,.03); f=pt(a,t,.10)-pt(a,t,0); f.z=0; f.normalize(); alto=.17*(1-.55*max(0,x-.5)); pico=max(0,(x-.55)/.45)**1.5
        c1=p+Vector((0,0,alto))+f*.035; c2=c1+f*.045+Vector((0,0,-.02)); ba=.19+.30*pico; cae=Vector((f.x*.12+.05*pico,f.y*.20+.10*pico,-1)).normalized(); return [p,p+Vector((0,0,alto*.6))+f*.015,c1,c2,c2+cae*ba*.5+f*.045,c2+cae*ba+f*.065]
    vuelta("shirt-collar",cuello,[0,.12,.25,.4,.55,.7,.82,.92,1],CA,.018)
    # cuello y solapas de la americana
    def sola(T_,w,o,xt=None):
        def F_(x):
            t=ip(T_,x) if isinstance(T_,list) else T_(x); y=ip(VJ,t); b=ip(w,x); tt=t+(xt(x) if xt else 0); return [pt(an(y-.012,t),t,o*.6),pt(an(y+b*.12,t),t+(tt-t)*.2,o+.03),pt(an(y+b*.55,t),t+(tt-t)*.6,o+.02),pt(an(y+b,t),tt,o)]
        return F_
    tira("jacket-lapel",sola([(0,2.05),(1,5.85)],[(0,.36),(.12,.37),(.5,.27),(1,.02)],.135,lambda x:-.55*max(0,1-x/.35)),[0,.06,.15,.3,.45,.6,.75,.9,1],SO,.03)
    def cj(x):
        if x<=.6: a=math.pi+(an(.42,.35)-math.pi)*x/.6; t=.25+.1*x; l=.15
        else: t=.31+(x-.6)/.4*1.55; a=an(.41,t); l=.15+.10*(x-.6)/.4
        p=pt(a,t,.10); f=pt(a,t,.2)-pt(a,t,0); f.z=0; f.normalize(); c1=p+Vector((0,0,.10*(1-x)+.03))+f*.02
        if x>.6: d=pt(an(.41+l,t),t-.12*(x-.6)/.4,.135)-c1
        else: d=(f*.62+Vector((0,0,-.95))).normalized()*l*(2.1-1.0*max(0,x)/.6)
        return [p,c1,c1+d*.5+Vector((0,0,.012)),c1+d]
    vuelta("jacket-collar",cj,[0,.12,.25,.4,.52,.62,.72,.82,.92,1],SO,.03)
    mangas()
    for i,t in enumerate((4.95,5.6)):
        me=bpy.data.meshes.new(f"{n}_shirt-button-{i+1:02d}"); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=8,radius=.032,matrix=Matrix.Translation(pt(0,t,.05))@Matrix.Diagonal((.35,1,1,1))); bm.to_mesh(me); bm.free(); me.materials.append(BO); [setattr(f,"use_smooth",True) for f in me.polygons]; _pon(me.name,me,CT)
    if R.get("panuelo"):
        PA=M("jacket-square",R["panuelo"],.7)
        malla("jacket-square",[[pt(an(y0+(y1-y0)*k/4,4.25),t,.125) for k in range(5)] for t,y0,y1 in((4.5,.47,.70),(4.2,.47,.71),(3.95,.52,.73),(3.72,.64,.72))],PA,.03)
