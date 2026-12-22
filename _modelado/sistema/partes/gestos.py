# Expresiones de un personaje ya construido. Un gesto = {control: valor}; lo que no nombra se queda como en la ficha (E)
DEF_=dict(up=32,low=-36,roll=0,yaw=0,pitch=0,ojo=1,int=0,ext=0,arco=0,ceno=0,iris=0,parpado=1)
def _mezcla(E,G,fuerza):
    """ficha + gesto. Un control sin lado en el gesto manda sobre los dos lados de la ficha"""
    V=dict(E)
    for k in G:
        if "." not in k: [V.pop(k+s,None) for s in(".L",".R")]
    for k,x in G.items(): b=E.get(k,E.get(k.split(".")[0],DEF_.get(k.split(".")[0],0))); V[k]=b+(x-b)*fuerza
    return V
def _iris(n):
    """clave 'iris' del ojo: 1 = mitad de tamano (susto), -1 = mas grande"""
    me=bpy.data.objects[n+"_eye.L"].data
    if me.shape_keys and "iris" in me.shape_keys.key_blocks: return me.shape_keys.key_blocks["iris"]
    o=bpy.data.objects[n+"_eye.L"]
    if not me.shape_keys: o.shape_key_add(name="Basis",from_mix=False)
    k=o.shape_key_add(name="iris",from_mix=False); k.slider_min,k.slider_max=-1,1.2
    lim=max([math.degrees(p.center.angle(Vector((1,0,0)))) for p in me.polygons if p.material_index in(1,2)]+[20])
    for v,q in zip(me.vertices,k.data):
        a=math.degrees(v.co.angle(Vector((1,0,0)))); T=110
        if a<.01 or a>T: continue
        b=a*.55 if a<=lim else lim*.55+(a-lim)*(T-lim*.55)/(T-lim); x=Vector((0,v.co.y,v.co.z)).normalized(); r=v.co.length; q.co=Vector((math.cos(math.radians(b))*r,0,0))+x*math.sin(math.radians(b))*r
    return k
def aplica(n,c,G,fuerza=1.0,f=None,toca=None,des=None):
    """f: fotograma donde guardarlo. toca: controles que deben guardarse aunque este gesto no los nombre. des: {grupo: fotogramas de desfase, o None para no guardarlo}"""
    O=bpy.data.objects; V=_mezcla(c.get("E",{}),G,fuerza); r=math.radians; sk=O[n+"_face"].data.shape_keys; KB=sk.key_blocks
    cond={d.data_path for d in sk.animation_data.drivers} if sk.animation_data else set(); toca=set(toca if toca is not None else G)|set(G); bases={k.split(".")[0] for k in toca}
    des=des or {}
    def clave(o,p,gr):
        if f is not None and des.get(gr,0) is not None: o.keyframe_insert(p,frame=f+des.get(gr,0))
    ir=_iris(n) if "iris" in bases else None
    if ir: ir.value=V.get("iris",0); clave(ir,"value","ojos")
    for L,s in(("L",1),("R",-1)):
        g=lambda k:V.get(k+"."+L,V.get(k,DEF_.get(k,0)))
        eye,up,low=(O[f"{n}_{q}.{L}"] for q in("eye","lid-up","lid-low"))
        yz=up.rotation_euler.z; up.rotation_euler=(-r(g("roll"))*s,r(-g("up")),yz); ci=min(1,max(0,(12-g("up"))/20)); ci=ci*ci*(3-2*ci); ri=V.get("roll_inf."+L,V.get("roll_inf",0)); low.rotation_euler=(r(ri*(1-ci)-g("roll")*ci)*s,r(-g("low")),low.rotation_euler.z)
        e=g("ojo"); eye.scale=(e,)*3; up.scale=(e*g("parpado"),)*3; low.scale=(e*(c.get("parpado_inf") or 1),)*3
        for o in(up,low): clave(o,"rotation_euler","parpados"); clave(o,"scale","parpados")
        clave(eye,"scale","ojos")
        a=O[f"{n}_gaze.{L}"]; d=Euler((0,r(-g("pitch")),r(g("yaw")+2*s))).to_matrix()@Vector((1,0,0)); a.location=eye.location+d*((2.0-eye.location.x)/d.x)-a.parent.location; clave(a,"location","mirada")
        b=O.get(f"{n}_glint.{L}")
        if b: b.location=eye.location+Vector(c["brillo"][:3]).normalized()*.215*e; clave(b,"location","ojos")
        bk=O[f"{n}_brow.{L}"].data.shape_keys.key_blocks
        tp=json.loads(O[f"{n}_brow.{L}"].get("tope") or "{}")                # limites.py: no entran en el pelo ni chocan
        for k,t in tp.items(): V[f"{k}.{L}"]=min(g(k),t)
        for k in("int","ext","arco","ceno"): bk[k].slider_min,bk[k].slider_max=-3,3; bk[k].value=g(k); clave(bk[k],"value","cejas."+L if "cejas."+L in des else "cejas")
        if "ceja" not in V and f"ceja.{L}" not in V: V[f"ceja.{L}"]=(g("int")+g("ext")+g("arco"))*.4
    for k in KB[1:]:
        b=k.name.split(".")[0]
        if f'key_blocks["{k.name}"].value' in cond or not(b in bases or b in("ceja","ceno")): continue
        k.value=V.get(k.name,V.get(b,0)); clave(k,"value",("cejas."+k.name[-1] if "cejas."+k.name[-1] in des else "cejas") if b in("ceja","ceno") else "ojos" if b.startswith("o_") else "boca")
    bpy.context.view_layer.update()
def en_tiempo(n,c):
    """reposo en 1 y un gesto cada 20 fotogramas, sostenido 13: entre medias se mezclan solos"""
    G=c["gestos"]; toca={k for g in G.values() for k in g}
    for i,g in enumerate([{},*G.values()]):
        for f in(1+20*i,14+20*i): aplica(n,c,g,1.0,f,toca)
