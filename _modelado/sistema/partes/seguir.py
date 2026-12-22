# Barba, bigote, arrugas siguen la cara; craneo con una jaula por personaje
from mathutils.interpolate import poly_3d_calc
def ev(F):
    bpy.context.view_layer.update(); e=F.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh()
    co=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",co); P=[list(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return co.reshape(-1,3),P
def conduce(kb,F,n):
    kb.slider_min,kb.slider_max=-2,2; d=kb.driver_add("value").driver; d.type="AVERAGE"; v=d.variables.new(); v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path=f'key_blocks["{n}"].value'
def seguir(n):
    F=bpy.data.objects[n+"_face"]; kb=F.data.shape_keys.key_blocks; piezas=[o for o in del_dueno(n) if pieza(o.name).startswith(("line-","moustache","beard")) or o.get("sigue_piel")]; mk=any(o.get("sigue_piel") for o in piezas); KS=[k for k in kb[1:] if mk or k.name!="o_ojo"]; val={k.name:k.value for k in KS}      # o_ojo lo lleva el tamano del ojo
    if not piezas: return 0
    act,P=ev(F)
    _c=globals().get("correctores"); _c and _c(F,False)                   # sueltos mientras se mide cada clave
    oj=[d for d in F.data.shape_keys.animation_data.drivers if "o_ojo" in d.data_path] if mk and F.data.shape_keys.animation_data else []
    for d in oj: d.mute=True
    for k in KS: k.value=val[k.name]
    for k in KS: k.value=0
    b0,_=ev(F); D={}
    for k in KS: k.value=1 if k.slider_max>=1 else k.slider_max or k.slider_min; D[k.name]=(ev(F)[0]-b0)/k.value; k.value=0
    for k in KS: k.value=val[k.name]
    T=BVHTree.FromPolygons([Vector(v) for v in act],P)
    def ata(p):
        q,_,i,_=T.find_nearest(p); vs=P[i]; w=poly_3d_calc([Vector(act[j]) for j in vs],q); return vs,w
    def mueve(a,nm): vs,w=a; d=sum((D[nm][j]*x for j,x in zip(vs,w)),np.zeros(3)); return Vector(d)
    # cada lado por separado
    for o in list(piezas):
        m=next((m for m in o.modifiers if m.type=="MIRROR"),None)
        if m and o.type=="CURVE":
            o.modifiers.remove(m)
            for q in o.data.splines[0].bezier_points: q.handle_left_type=q.handle_right_type="FREE"   # todos antes de reflejar: en AUTO se recalculan
            r=o.copy(); r.data=o.data.copy(); o.users_collection[0].objects.link(r); b=o.name
            for q in r.data.splines[0].bezier_points:
                for a in ("co","handle_left","handle_right"): v=getattr(q,a).copy(); v.y=-v.y; setattr(q,a,v)
            o.name=b+".L"; r.name=b+".R"; piezas.append(r)
    for o in piezas:
        if o.type=="MESH":                                       # barba: cada vertice sigue el punto de piel que tiene debajo
            A=[ata(v.co.copy()) for v in o.data.vertices]; at=o.data.attributes.get("disco")
            if at:                                               # pecas y lunares: cada disco viaja entero
                G={}; [G.setdefault(at.data[v.index].value,[]).append(v.co.copy()) for v in o.data.vertices]; G={k:ata(sum(x,Vector())/len(x)) for k,x in G.items()}; A=[G[at.data[v.index].value] for v in o.data.vertices]
            for v,x in zip(o.data.vertices,A): v.co-=sum((mueve(x,nm)*w for nm,w in val.items() if w),Vector())
            o.shape_key_add(name="Basis")
            for k in KS:
                d=[mueve(x,k.name) for x in A]
                if max(x.length for x in d)<.002: continue
                q=o.shape_key_add(name=k.name,from_mix=False)
                for j,x in enumerate(d): q.data[j].co=o.data.vertices[j].co+x
                conduce(q,F,k.name)
        else:
            bp=o.data.splines[0].bezier_points
            for q in bp: q.handle_left_type=q.handle_right_type="FREE"
            A=[[ata(getattr(q,a).copy()) for a in ("co","handle_left","handle_right")] for q in bp]
            for q,At in zip(bp,A):
                for a,x in zip(("co","handle_left","handle_right"),At): setattr(q,a,getattr(q,a)-sum((mueve(x,nm)*v for nm,v in val.items() if v),Vector()))
            o.shape_key_add(name="Basis")
            for k in KS:
                d=[[mueve(x,k.name) for x in At] for At in A]
                if max(x.length for y in d for x in y)<.002: continue
                s=o.shape_key_add(name=k.name,from_mix=False)
                for j,q in enumerate(bp):
                    for a,x in zip(("co","handle_left","handle_right"),d[j]): setattr(s.data[j],a,getattr(q,a)+x)
                conduce(s,F,k.name)
    for d in oj: d.mute=False
    _c and _c(F)
    return len(piezas)
S_=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
CRANEO={ # desplazamiento en el espacio; la cara (ojos, nariz, boca) queda fuera
 "c_alto":lambda x,y,z:(-.06*S_(z,.4,1.2),0,.42*S_(z,.35,1.15)),
 "c_ancho":lambda x,y,z:(0,y*.20*S_(z,-1.0,.35)*S_(-x,-.28,.40),0),
 "c_redondo":lambda x,y,z:(0,-y*.21*S_(z,.08,1.0),S_(z,.25,1.0)*(.05-.21*min(1.15,abs(y)/.8)**2)),
 "c_frente":lambda x,y,z:(.22*S_(z,.42,.80)*S_(-z,-1.5,-.8)*S_(x,-.4,.5),0,0),
 "c_nuca":lambda x,y,z:(-.30*S_(-x,.3,1.2)*S_(z,-1.5,.1)*S_(-z,-1.5,-.5),0,0)}
def craneo(n,valores):
    CT=bpy.data.objects[n+"_root"]; col=CT.users_collection[0]
    la=bpy.data.lattices.new(n+"_cranium"); la.points_u,la.points_v,la.points_w=12,12,13
    for a in "uvw": setattr(la,f"interpolation_type_{a}","KEY_CATMULL_ROM")
    L=bpy.data.objects.new(la.name,la); col.objects.link(L); L.parent=CT; L.location=(-.25,0,.25); L.scale=(3.2/11,3.2/11,3.6/12)      # los puntos van de 1 en 1, no de -.5 a .5
    L.shape_key_add(name="Basis"); M=L.matrix_basis.copy(); M=Matrix.LocRotScale(L.location,None,L.scale); Mi=M.inverted()
    for k,f in CRANEO.items():
        q=L.shape_key_add(name=k,from_mix=False); q.slider_min,q.slider_max=-1,1.5
        for i,p in enumerate(la.points): w=M@p.co_deform; q.data[i].co=Mi@(w+Vector(f(*w)))
        q.value=valores.get(k,0)
    nn=0
    for o in del_dueno(n):
        if o.type not in("MESH","CURVE") or pieza(o.name).startswith(("eye","lid","lash","glasses")) or o.name.endswith(("-cap","-profile","-taper")): continue
        m=o.modifiers.new("Craneo","LATTICE"); m.object=L; nn+=1
        if pieza(o.name).startswith(("face","beard","nose","lip-up","lip-low","teeth","tongue")): o.modifiers.move(len(o.modifiers)-1,0)
    L.hide_render=True; L.hide_set(True); return nn

# ---- jaula de forma: ojos alargados y menton afilado. Se aplica despues de girar el ojo y mover la cara, asi que mirada, parpadeo y gestos siguen igual
def _wojo(y,z): return (1-S_(math.hypot((abs(y)-.31)/1.12,z+.185),.27,.50))*S_(abs(y),.02,.14)     # 0 en el centro: si no, cada ojo tira de la nariz hacia su lado
_wsien=lambda y:1-S_(abs(y),0.5,0.76)                                    # la sien no se aplasta: si no, sale un pliegue desde el rabillo
_lado=lambda y:1 if y>0 else -1
def _wnar(y,z): return (1-S_(abs(y),.20,.36))*S_(z,-.78,-.62)*(1-S_(z,-.12,.10))      # la nariz y la piel que la rodea
_wpun=lambda x,y:S_(x,.60,.78)                                           # solo lo que sobresale de la cara
_wpom=lambda y,z,a,b,r:math.exp(-((abs(y)-a)/.20)**2-((z-b)/r)**2)
_went=lambda z:S_(z,-.02,.16)*(1-S_(z,.22,.55))                           # la frente baja sobre el ojo
FORMA={ # desplazamiento (x, y, z) en el espacio de la cabeza
 "alargado":lambda x,y,z:(0,_lado(y)*(abs(y)-.31)*.16*_wojo(y,z),-(z+.185)*.36*_wojo(y,z)*_wsien(y)),
 "almendra":lambda x,y,z:(0,0,-(z+.185)*.55*min(1,((abs(y)-.31)/.27)**2)*_wsien(y)*_wojo(y,z)),
 "sesgo":lambda x,y,z:(0,0,.30*(min(abs(y),.60)-.31)*_wojo(y,z)),
 "nariz_fina":lambda x,y,z:(0,-y*.5*_wnar(y,z),0),
 "nariz_corta":lambda x,y,z:(-max(0,x-.72)*.5*_wnar(y,z),0,0),
 "cara_larga":lambda x,y,z:(0,0,-.30*S_(x,-.75,.15)*max(0,-z-.36)*S_(-z,.30,.62)),
 "pomulo":lambda x,y,z:(.05*_wpom(y,z,.50,-.42,.16)-.11*_wpom(y,z,.50,-.80,.22),_lado(y)*(.05*_wpom(y,z,.58,-.42,.16)-.10*_wpom(y,z,.56,-.82,.24)),0),
 "entrecejo":lambda x,y,z:(.03*_went(z)*S_(x,.1,.5),0,-.17*_went(z)*S_(x,.0,.4)),
 "mandibula_v":lambda x,y,z:(0,-y*.26*S_(-z,.55,1.25),0),
 "menton_punta":lambda x,y,z:(0,0,-.09*S_(-z,.95,1.3)*math.exp(-(y/.22)**2))}
FORMA_NARIZ={ # jaula aparte, solo para la pieza de la nariz: no arrastra la boca
 "nariz_larga":lambda x,y,z:(0,0,-.17*_wpun(x,y)*S_(-z,.15,.62)),
 "nariz_flecha":lambda x,y,z:(0,y*.45*_wpun(x,y)*S_(-z,.46,.58)*(1-S_(-z,.74,.86)),(-.10*math.exp(-(y/.055)**2)+.045*math.exp(-((abs(y)-.15)/.06)**2))*_wpun(x,y)*S_(-z,.46,.60))}
def forma(n,V):
    """c['forma']: alargado, almendra, sesgo, nariz_fina, nariz_corta, nariz_larga, nariz_flecha, cara_larga, pomulo, entrecejo, mandibula_v, menton_punta (0..1) y pupila (1 = redonda, .6 = ovalada en vertical)"""
    CT=bpy.data.objects[n+"_root"]
    def jaula(nm,F_,NN,lo,es):
        la=bpy.data.lattices.new(f"{n}_{nm}"); la.points_u,la.points_v,la.points_w=NN
        for a in "uvw": setattr(la,f"interpolation_type_{a}","KEY_CATMULL_ROM")
        L=bpy.data.objects.new(la.name,la); CT.users_collection[0].objects.link(L); L.parent=CT; L.location=lo; L.scale=es
        L.shape_key_add(name="Basis"); M=Matrix.LocRotScale(L.location,None,L.scale); Mi=M.inverted()
        for k,f in F_.items():
            q=L.shape_key_add(name=k,from_mix=False); q.slider_min,q.slider_max=-.5,1.5
            for i,p in enumerate(la.points): w=M@p.co_deform; q.data[i].co=Mi@(w+Vector(f(*w)))
            q.value=V.get(k,0)
        L.hide_render=True; L.hide_set(True); return L
    L=jaula("shape",FORMA,(14,23,23),(.2,0,-.55),(.2,.1,.1))
    if any(V.get(k) for k in FORMA_NARIZ): m=bpy.data.objects[n+"_nose"].modifiers.new("Forma nariz","LATTICE"); m.object=jaula("shape-nose",FORMA_NARIZ,(9,19,21),(.8,0,-.45),(.1,.05,.05)); o=bpy.data.objects[n+"_nose"]; o.modifiers.move(len(o.modifiers)-1,0)
    nn=0
    for o in del_dueno(n):
        if o.type not in("MESH","CURVE") or not (pieza(o.name).startswith(("face","nose","lip-","teeth","tongue","eye","lid","lash","liner","glint","line-","beard","moustache")) or o.get("sigue_piel")): continue
        m=o.modifiers.new("Forma","LATTICE"); m.object=L; o.modifiers.move(len(o.modifiers)-1,0); nn+=1
    for l in "LR":                                                        # el brillo tampoco se aplasta
        g=bpy.data.objects.get(f"{n}_glint.{l}")
        if g: g.scale.y/=1-.36*V.get("alargado",0)
    k=1/(1-.36*V.get("alargado",0)); pu=V.get("pupila",1); hechas=set()      # el iris se estira antes en vertical para que salga redondo
    for l in "LR":
        d=bpy.data.objects[f"{n}_eye.{l}"].data
        if d in hechas: continue
        hechas.add(d); pup={i for p in d.polygons if p.material_index==2 for i in p.vertices}
        for v in d.vertices:
            r=v.co.length; a=math.degrees(v.co.angle(Vector((1,0,0))))
            if v.co.x<=0 or a<.01: continue
            f=1-S_(a,38,80); z=math.asin(max(-1,min(1,v.co.z/r)))*(1+(k-1)*f); y=math.atan2(v.co.y,v.co.x)*(1+(.16*V.get("alargado",0)*-.8)*f)*(pu if v.index in pup else 1); z=max(-1.5,min(1.5,z)); v.co=Vector((math.cos(z)*math.cos(y),math.cos(z)*math.sin(y),math.sin(z)))*r
    return nn
