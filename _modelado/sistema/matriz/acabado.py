# head-base: cara cerrada con un asiento cuyo bucle (18 v) sigue el contorno de la nariz "nose". La nariz entra en el asiento
exec(codigo("partes/acople.py"))
me0=F.data; KB=[(k.name,k.slider_min,k.slider_max,[p.co.copy() for p in k.data]) for k in me0.shape_keys.key_blocks]; B0=KB[0][3]
PIEZA={i for i,(t,s) in ET.items() if t[0] in "0abgn"}
CAN=[(tuple(p.vertices),p.material_index) for p in me0.polygons]
fn=[(v_,m_) for v_,m_ in CAN if set(v_)&PIEZA]; fc=[(v_,m_) for v_,m_ in CAN if not set(v_)&PIEZA]
anillo=lambda t,s: IDX.get((t,s),IDX.get((t,-s)))
RING=[anillo(t,s) for s,L_ in ((1,NOM("c")[1:-1]),(-1,NOM("c")[1:-1][::-1])) for t in (["ct0"]+L_ if s>0 else ["cb0"]+L_)]
assert len(set(RING))==18 and set(RING)=={i for i,(t,s) in ET.items() if t[0]=="c"},RING
VIV={}                                                                    # mejilla libre: 4 anillos alrededor del asiento, sin ojos ni labios
for e in me0.edges:
    a,b=e.vertices
    if a in PIEZA or b in PIEZA: continue
    VIV.setdefault(a,[]).append(b); VIV.setdefault(b,[]).append(a)
_fr=set(RING); _v=set(RING)
for _ in range(4): _fr={j for i in _fr for j in VIV[i]}-_v; _v|=_fr
fijo=lambda i:(i in PT and PT[i][0] in("boca","fondo") and not(PT[i][0]=="boca" and PT[i][1]==1)) or math.hypot(abs(B0[i].y)-.31,B0[i].z+.185)<.235
LIB=[i for i in _v if i not in RING and not fijo(i)]
CN_={k.name for k in NZ.data.shape_keys.key_blocks[1:]} & {k[0] for k in KB if k[0].startswith(("n_","r_nariz"))}
for n,_,_,co in KB:                                                       # cada control de nariz mueve el bucle a su nuevo contorno; la mejilla acompana a medias
    if n not in CN_: continue
    P_=bucle(n); d_={q:Vector((sx(P_[i][0],P_[i][1])-sx(B_BASE[i][0],B_BASE[i][1]),float(P_[i][0]-B_BASE[i][0]),float(P_[i][1]-B_BASE[i][1]))) for i,q in enumerate(RING)}
    for q,d in d_.items(): co[q]=B0[q]+d
    D_={q:Vector() for q in LIB}; G=lambda j:d_.get(j) or D_.get(j) or Vector()
    for _ in range(120):
        for q in LIB: D_[q]=sum((G(j) for j in VIV[q]),Vector())/len(VIV[q])
    for q in LIB: co[q]=B0[q]+D_[q]
AR_={frozenset((RING[i],RING[(i+1)%18])) for i in range(18)}
CR0={frozenset(e.vertices):me0.attributes["crease_edge"].data[e.index].value for e in me0.edges}
def malla(nombre,ids,caras,extra,tags,claves):
    """ids: vertices que se conservan; extra: [(posiciones por clave)]; caras con indices viejos o ('x',j)"""
    ix={i:j for j,i in enumerate(ids)}; ix.update({("x",j):len(ids)+j for j in range(len(extra))})
    m=bpy.data.meshes.new(nombre); m.from_pydata([B0[i] for i in ids]+[e[0] for e in extra],[],[[ix[q] for q in v_] for v_,_ in caras]); m.use_mirror_y=True
    for p,(_,a) in zip(m.polygons,caras): p.material_index=a; p.use_smooth=True
    for a in me0.materials: m.materials.append(a)
    inv={j:i for i,j in ix.items()}; at=m.attributes.new("crease_edge","FLOAT","EDGE")
    for e in m.edges:
        q=frozenset(inv[x] for x in e.vertices); at.data[e.index].value=1 if q in AR_ else CR0.get(q,0)
    o=bpy.data.objects.new(nombre,m); COL.objects.link(o); o.matrix_world=H0.matrix_world.copy()
    s=o.modifiers.new(H0.modifiers[0].name,"SUBSURF"); s.levels=s.render_levels=2
    for c,(n,a,b,co) in enumerate(KB):
        if n not in claves: continue
        k=o.shape_key_add(name=n,from_mix=False)
        if c: k.slider_min,k.slider_max=a,b; k.value=0
        for i,j in ix.items(): k.data[j].co=extra[i[1]][c] if isinstance(i,tuple) else co[i]
    o["etiquetas"]=json.dumps({**{str(ix[i]):ET[i] for i in ids if i in ET},**{str(ix[i]):t for i,t in tags.items()}}); return o,m
# --- asiento de la cara: rejilla de 5x4 quads, lisa y algo hundida
FI=[[anillo("c0",-1),anillo("cta",-1),anillo("ct0",1),anillo("cta",1),anillo("c0",1)]]
FI+=[[anillo(f"c{i}",-1)]+[("x",(i-1)*3+j) for j in range(3)]+[anillo(f"c{i}",1)] for i in range(1,5)]
FI+=[[anillo("c5",-1),anillo("cba",-1),anillo("cb0",1),anillo("cba",1),anillo("c5",1)]]
def rellena(val):                                                         # reparte lo del bucle hacia dentro (Laplace)
    G=[[val[q].copy() if not isinstance(q,tuple) else Vector() for q in f] for f in FI]
    for _ in range(400):
        for i in range(1,5):
            for j in range(1,4): G[i][j]=(G[i-1][j]+G[i+1][j]+G[i][j-1]+G[i][j+1])/4
    return [G[i][j] for i in range(1,5) for j in range(1,4)]
EX=[[] for _ in range(12)]
for c,(n,_,_,co) in enumerate(KB):
    if c==0:
        R_=rellena({q:B0[q] for q in RING}); hund=lambda i,j:(.020,.030,.020)[j]*(.6,1,1.8,2.2)[i]
        R_=[Vector((sx(p.y,p.z)-hund(q//3,q%3),0 if q%3==1 else p.y,p.z)) for q,p in enumerate(R_)]; [EX[q].append(p) for q,p in enumerate(R_)]
    else:
        for q,d in enumerate(rellena({q:co[q]-B0[q] for q in RING})): EX[q].append(EX[q][0]+d)
for q in range(0,12,3):                                                   # simetria exacta en reposo
    p=EX[q+2][0]; EX[q][0]=Vector((p.x,-p.y,p.z))
fa=[]
for i in range(5):
    for j in range(4):
        v_=(FI[i][j],FI[i+1][j],FI[i+1][j+1],FI[i][j+1]); P_=[EX[q[1]][0] if isinstance(q,tuple) else B0[q] for q in v_]
        fa.append((v_ if (P_[1]-P_[0]).cross(P_[2]-P_[0]).x>0 else v_[::-1],0))
TODO=[k[0] for k in KB]
Cabeza,_=malla("_head",[i for i in range(len(B0)) if i not in PIEZA],fc+fa,EX,{("x",q):("q%d"%q,0) for q in range(12)},TODO)
for e in Cabeza.data.edges: e.use_edge_sharp=False
_ixr={i:j for j,i in enumerate([i for i in range(len(B0)) if i not in PIEZA])}; _ar={frozenset(_ixr[q] for q in e) for e in AR_}
for e in Cabeza.data.edges: e.use_edge_sharp=frozenset(e.vertices) in _ar
# --- lo que mueve la cara (expresiones, rasgos) arrastra la nariz: se lee en el asiento
from mathutils.interpolate import poly_3d_calc
base=lambda q,c:EX[q[1]][c] if isinstance(q,tuple) else KB[c][3][q]
QS=[v_ for v_,_ in fa]; pl=lambda p:Vector((0,p.y,p.z)); BT=BVHTree.FromPolygons([pl(base(q,0)) for v_ in QS for q in v_],[tuple(range(4*i,4*i+4)) for i in range(len(QS))])
PES=[]
for p in VN:
    q,_,i,_=BT.find_nearest(pl(p)); PES.append((QS[i],poly_3d_calc([pl(base(x,0)) for x in QS[i]],q)))
for c,(n,lo,hi,_) in enumerate(KB):
    if c==0 or n in CN_: continue
    D=[sum(((base(q,c)-base(q,0))*w for q,w in zip(*pw)),Vector()) for pw in PES]
    if max(d.length for d in D)>1e-3: pon_clave(n,[p+d for p,d in zip(VN,D)],lo,hi)
    elif n in NZ.data.shape_keys.key_blocks: NZ.shape_key_remove(NZ.data.shape_keys.key_blocks[n])
for p in NZ.data.polygons: p.use_smooth=True
for viejo in ("base_face",):
    o=bpy.data.objects.get(viejo)
    if o: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
Cabeza.name=Cabeza.data.name="base_face"
for n,a,b in (("r_nariz_ancha",-.7,1.2),("r_nariz_corta",-.7,1.5),("n_puente_ancho",-.7,1)): k=Cabeza.data.shape_keys.key_blocks[n]; k.slider_min,k.slider_max=a,b      # limites probados
F,N=Cabeza,NZ; acopla(F,N); bpy.context.view_layer.update()
exec(codigo("matriz/labios.py"))
exec(codigo("matriz/cuencas.py"))
exec(codigo("matriz/dientes.py"))
for q_ in("base_lid-up.","base_lid-low."):                                          # vertices duplicados del corte de la esfera: levantaban un reborde
    for d_ in {bpy.data.objects[q_+L].data for L in "LR"}:
        bm=bmesh.new(); bm.from_mesh(d_); bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-4); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=1e-5); bm.to_mesh(d_); bm.free()
exec(codigo("partes/pestanas.py"))
_mp=bpy.data.materials.get("base_lash") or bpy.data.materials.new("base_lash"); _mp.diffuse_color=(.02,.014,.012,1); PEST=pestanas(F,F.users_collection[0],"base",_mp)
exec(codigo("partes/vinculos.py")); cejas(F,"base")
correctores(F)
