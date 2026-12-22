# Esqueleto minimo: <n>_rig con tres huesos verticales (torso > cuello > cabeza). En reposo no cambia nada.
# Ejes de cada hueso: X = asentir (+ abajo), Y = girar (+ hacia su izquierda), Z = ladear (+ hacia su hombro derecho)
TORSO_=("shirt","sleeve","arm","sweater","jacket","chest")                  # lo que se queda con el cuerpo; el cuello se reparte; el resto va con la cabeza
def _anillo():
    o=bpy.data.objects.get("setup_wgt-ring")
    if o: return o
    me=bpy.data.meshes.new("setup_wgt-ring"); N=32; me.from_pydata([(math.cos(2*math.pi*i/N),0,math.sin(2*math.pi*i/N)) for i in range(N)],[(i,(i+1)%N) for i in range(N)],[])
    o=bpy.data.objects.new(me.name,me); casa("setup").objects.link(o); o.hide_render=True; o.hide_set(True); return o
def esqueleto(n):
    O=bpy.data.objects; R=O[n+"_root"]; K=O[n+"_neck"]
    if n+"_rig" in O: raise RuntimeError(n+" ya tiene esqueleto")
    q=np.array([(K.matrix_basis@v.co)[:] for v in K.data.vertices]); cx=lambda z:float((lambda s:(s.min()+s.max())/2)(q[abs(q[:,2]-z)<.14][:,0])); z0=float(q[:,2].min())
    ar=bpy.data.armatures.new(n+"_rig"); A=O.new(n+"_rig",ar); R.users_collection[0].objects.link(A); A.parent=R; A.show_in_front=True; ar.display_type="STICK"
    vl=bpy.context.view_layer; act=vl.objects.active; sel=[o for o in vl.objects if o.select_get()]
    for o in sel: o.select_set(False)
    vl.objects.active=A; bpy.ops.object.mode_set(mode="EDIT"); P_=None
    for nm,x,a,b in(("torso",cx(z0+.1),z0-.9,z0),("neck",cx(z0+.35),z0+.25,z0+.95),("head",cx(-.95),-.95,1.0)):
        e=ar.edit_bones.new(nm); e.head=(x,0,a); e.tail=(x,0,b); e.align_roll((1,0,0)); e.parent=P_; P_=e
    bpy.ops.object.mode_set(mode="OBJECT"); A.select_set(False)
    for o in sel: o.select_set(True)
    vl.objects.active=act
    w=_anillo()
    for nm,s,t in(("torso",1.0,.9),("neck",.5,.2),("head",1.15,1.95)):
        b=A.pose.bones[nm]; b.rotation_mode="ZXY"; b.custom_shape=w; b.use_custom_shape_bone_size=False; b.custom_shape_scale_xyz=(s,)*3; b.custom_shape_translation=(0,t,0); b.color.palette={"torso":"THEME04","neck":"THEME09","head":"THEME01"}[nm]
    for o in del_dueno(n):
        if o.parent!=R or o in(A,K): continue
        b=ar.bones["torso" if pieza(o.name).split(".")[0].split("-")[0] in TORSO_ else "head"]; I=o.matrix_parent_inverse.copy()
        o.parent=A; o.parent_type="BONE"; o.parent_bone=b.name; o.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()@I
    s_=lambda a,b,z:(lambda t:t*t*(3-2*t))(min(1,max(0,(z-a)/(b-a))))
    g={k:K.vertex_groups.new(name=k) for k in("torso","neck","head")}
    for i,p in enumerate(q):
        h=s_(-1.35,-.85,p[2]); t=1-s_(z0+.32,z0+.90,p[2])                        # dobla por encima del cuello de la ropa
        for k,x in(("head",h),("torso",t*(1-h)),("neck",(1-t)*(1-h))):
            if x>0: g[k].add([i],x,"REPLACE")
    m=K.modifiers.new("Esqueleto","ARMATURE"); m.object=A; K.modifiers.move(len(K.modifiers)-1,0)      # antes que el craneo: el cuello llega a el ya girado
    vl.update(); return A
def postura(n,f=None,retraso=None,estira=None,sube=None,**h):
    """cabeza / cuello / torso = [giro, cabeceo, ladeo] en grados. estira: 1.05 alarga la cabeza y conserva su volumen"""
    A=bpy.data.objects[n+"_rig"]; D=retraso or {}
    for k,nm in(("cabeza","head"),("cuello","neck"),("torso","torso")):
        b=A.pose.bones[nm]
        if h.get(k) is not None:
            gi,ca,la=(math.radians(x) for x in h[k]); b.rotation_euler=(ca,gi,la)
            if f is not None: b.keyframe_insert("rotation_euler",frame=f+D.get(k,0),group=nm)
    if estira is not None:
        b=A.pose.bones["head"]; s=estira; b.scale=(s**-.5,s,s**-.5)
        if f is not None: b.keyframe_insert("scale",frame=f,group="head")
    if sube is not None:
        b=A.pose.bones["torso"]; b.location=(0,sube,0)
        if f is not None: b.keyframe_insert("location",frame=f+D.get("torso",0),group="torso")
