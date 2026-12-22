# Plantilla general: head-base = head-face con nariz y boca integradas en la malla. No modifica head-face.
from mathutils.bvhtree import BVHTree
import json
H0=bpy.data.objects["source_head-sockets"]; COL=casa("base"); dg=bpy.context.evaluated_depsgraph_get()
HD=BVHTree.FromObject(bpy.data.objects["source_head"],dg)
def sx(y,z):
    for k in (1,.98,.95,.9,.8):
        p=HD.ray_cast(Vector((4,abs(y)*k,z)),Vector((-1,0,0)))[0]
        if p: return p.x
    return 0
t=bpy.data.objects.new("_t",H0.data.copy()); bpy.context.scene.collection.objects.link(t); q=t.modifiers.new("s","SUBSURF"); q.levels=2; bpy.context.view_layer.update()
LISO=BVHTree.FromObject(t,bpy.context.evaluated_depsgraph_get()); d=t.data; bpy.data.objects.remove(t); bpy.data.meshes.remove(d)
bm=bmesh.new(); bm.from_mesh(H0.data); bm.verts.ensure_lookup_table()
ESP={v:min(bm.verts,key=lambda w:(w.co-Vector((v.co.x,-v.co.y,v.co.z))).length) for v in bm.verts}
v=lambda i:bm.verts[i]
I=dict(n34=34,n35=35,n36=36,n37=37,n38=38,n90=90,n91=91,n92=92,n93=93,n94=94,n95=95); P={k:v(i) for k,i in I.items()}
Q={k:ESP[x] for k,x in P.items()}                                         # lado derecho
# --- hueco: fuera la zona de nariz y la boca viejas
viejos=[v(i) for i in range(211,256) ]
puente=[f for f in bm.faces if {P["n92"],P["n34"]}<=set(f.verts) or {Q["n92"],Q["n34"]}<=set(f.verts)]
bmesh.ops.delete(bm,geom=puente,context="FACES_ONLY"); bmesh.ops.delete(bm,geom=viejos,context="VERTS")
for x in (P["n95"],): 
    if x.is_valid: bmesh.ops.delete(bm,geom=[x],context="VERTS")
for e in [e for e in bm.edges if e.is_wire]: bm.edges.remove(e)
# --- bucles nuevos alrededor de la cabeza
def franja(e):
    R=[e]
    for f in list(e.link_faces):
        a=e
        while True:
            i=list(f.edges).index(a); b=f.edges[(i+2)%4]
            if b in R: break
            R.append(b); g=[x for x in b.link_faces if x is not f]
            if not g: break
            f,a=g[0],b
    return R
def en_(c): return min(bm.verts,key=lambda w:(w.co-c).length)               # subdivide_edges invalida las referencias: se busca por posicion
def corta(a,b,n=1):
    """a, b: posiciones. Parte la franja de quads que cruza la arista a-b; devuelve las posiciones nuevas entre a y b"""
    va,vb=en_(a),en_(b); e=bm.edges.get((va,vb))
    if e:
        antes={tuple(w.co) for w in bm.verts}
        bmesh.ops.subdivide_edges(bm,edges=franja(e),cuts=n,use_grid_fill=False)
        for w in [w for w in bm.verts if tuple(w.co) not in antes]:
            s=abs(w.co.y)<1e-6; w.co=LISO.find_nearest(w.co)[0]
            if s: w.co.y=0
    elif not any(x.is_boundary for x in va.link_edges if (x.other_vert(va).co-a).normalized().dot((b-a).normalized())>.8):
        return [bm.verts.new(a.lerp(b,(k+1)/(n+1))).co.copy() for k in range(n)]        # entre los dos huecos no queda arista
    out=[]; act=en_(a); D=(b-a).normalized(); vis={act}
    while len(out)<n:
        c=[x.other_vert(act) for x in act.link_edges if x.is_boundary and x.other_vert(act) not in vis]
        act=max(c,key=lambda x:(x.co-a).normalized().dot(D)); vis.add(act); out.append(act.co.copy())
    return out
B={}
PC={1:{k:x.co.copy() for k,x in P.items() if x.is_valid},-1:{k:x.co.copy() for k,x in Q.items() if x.is_valid}}
for s in (1,-1):
    X=PC[s]; Z=B[s]=dict(X)
    for k,a,b in (("A1","n34","n35"),("A2","n94","n91"),("A3","n93","n90"),("B1","n91","n37"),("B2","n90","n38"),("C","n37","n38"),("E","n35","n92")): Z[k],=corta(X[a],X[b])
    Z["D1"],Z["D2"]=corta(X["n92"],X["n91"],2)
B={s:{k:en_(c) for k,c in Z.items()} for s,Z in B.items()}
for Z in B.values(): assert len(set(Z.values()))==len(Z),"puntos repetidos"
assert all(len(f.verts)==4 for f in bm.faces),"no son quads"
exec(codigo("matriz/datos.py"))
exec(codigo("matriz/nariz_base.py"))
BS={w for Z in B.values() for w in Z.values()}
for w in bm.verts:                                                        # toda la jaula a la misma distancia de la piel: sin ondas
    if w in BS or min((w.co-Vector((.45,.345*q,-.18))).length for q in (1,-1))<.36: continue
    c0=abs(w.co.y)<1e-6; w.co=LISO.find_nearest(w.co)[0]
    if c0: w.co.y=0
TAG={}                                                                    # vertice -> (etiqueta, lado)
V={}
def pon_v(t,s,co):
    w=bm.verts.new((co[0],co[1]*s,co[2])); V[t,s]=w; TAG[w]=(t,s)
    if co[1]==0: V[t,-s]=w
    return w
def surf(y,z,o=0): return (sx(y,z)+o,y,z)
for s in (1,-1):
    for k,(y,z,o) in BORDE.items():
        if k in("n34","n94","n93") and s<0: continue
        B[s][k].co=Vector((sx(y,z)+o,y*s,z))
def V_(t,s): return V[t,s]
# --- nariz: anillos c (surco), b (aleta), g (lomo lateral); 6 filas por lado
nb={s:[B[s][k] for k in ("n34","A1","n35","E","n92","D1","D2","n91","A2","n94")] for s in (1,-1)}   # medio borde, de arriba a abajo
NOM=lambda c:[f"{c}t0",f"{c}ta"]+[f"{c}{i}" for i in range(6)]+[f"{c}ba",f"{c}b0"]
for c in "cbg":
    for s in (1,-1):
        for t,co in zip(NOM(c),NARIZ[c]):
            if (t,s) in V: continue
            pon_v(t,s,surf(co[1],co[2],co[0]) if c=="c" else co)
for s in (1,-1):
    for c in "0a":
        for i in range(1,5):
            if (f"{c}{i}",s) not in V: pon_v(f"{c}{i}",s,NARIZ[c][i-1])
for s in (1,-1): V["00",s],V["a0",s],V["05",s],V["a5",s]=V["gt0",s],V["gta",s],V["gb0",s],V["gba",s]
def cara(vs,s,mat=0):
    f=bm.faces.new(vs if s>0 else vs[::-1]); f.material_index=mat; return f
for s in (1,-1):
    ant=nb[s]
    for c in "cbg":
        act=[V[t,s] for t in NOM(c)]
        for k in range(9): cara([ant[k],act[k],act[k+1],ant[k+1]],s)
        ant=act
    for i in range(5):
        cara([V[f"0{i}",s],V[f"0{i+1}",s],V[f"a{i+1}",s],V[f"a{i}",s]],s)
        if i<4: cara([V[f"a{i}",s],V[f"a{i+1}",s],V[f"g{i+1}",s],V[f"g{i}",s]],s)
    e4=[V[t,s] for t in ("a4","a5","g5","g4")]; cen=sum((x.co for x in e4),Vector())/4; ant=e4
    for j,(k,dz) in enumerate(FOSA):
        act=[]
        for m,x in enumerate(e4): act.append(pon_v(f"n{j}{m}",s,[(cen+(x.co-cen)*k+Vector((-.02*j,0,dz)))[q]*(s if q==1 else 1) for q in range(3)]))
        for m in range(4): cara([ant[m],ant[(m+1)%4],act[(m+1)%4],act[m]],s,1 if j else 0)
        ant=act
    cara(ant,s,1)
# --- boca: 20 vertices por anillo; medio anillo = 11 (0 arriba, 5 comisura, 10 abajo)
mb={s:[B[s][k] for k in ("n94","A2","n91","B1","n37","C","n38","B2","n90","A3","n93")] for s in (1,-1)}
ant=dict(mb)
for r in range(1,7):
    act={}
    for s in (1,-1):
        act[s]=[]
        for k in range(11):
            t=f"m{r}_{k}"
            if (t,s) not in V: y,z,o=BOCA[r][k]; pon_v(t,s,surf(y,z,o))
            act[s].append(V[t,s])
        for k in range(10): cara([ant[s][k],ant[s][k+1],act[s][k+1],act[s][k]],s,(0,0,0,0,2,1,1)[r])
    ant=act
for s in (1,-1):                                                          # fondo
    for k in range(5):
        if (f"mf_{k}",s) not in V: a_,b_=ant[s][k].co,ant[s][10-k].co; c_=(a_+b_)/2; pon_v(f"mf_{k}",s,(c_.x-.03,abs(c_.y)*.97 if k else 0,c_.z))
    for k in range(4):
        cara([ant[s][k],ant[s][k+1],V[f"mf_{k+1}",s],V[f"mf_{k}",s]],s,1); cara([V[f"mf_{k}",s],V[f"mf_{k+1}",s],ant[s][9-k],ant[s][10-k]],s,1)
    cara([ant[s][4],ant[s][5],ant[s][6],V["mf_4",s]],s,1)
for w in [w for w in bm.verts if not w.link_edges]: assert w not in TAG; bm.verts.remove(w)
# --- simetria exacta y salida
L=list(bm.verts); kd=KDTree(len(L)); [kd.insert(x.co,i) for i,x in enumerate(L)]; kd.balance(); done=set()
for i,x in enumerate(L):
    if i in done: continue
    j=kd.find(Vector((x.co.x,-x.co.y,x.co.z)))[1]; y=L[j]
    if i==j: x.co.y=0
    else: m=(x.co+Vector((y.co.x,-y.co.y,y.co.z)))/2; x.co=m; y.co=Vector((m.x,-m.y,m.z))
    done|={i,j}
bm.normal_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
ft=max(bm.faces,key=lambda f:f.calc_center_median().z)
if ft.normal.z<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
for f in bm.faces: f.smooth=True
bm.verts.index_update(); ET={w.index:t for w,t in TAG.items()}
pl=[(V[f"m4_{k}",s].index,V[f"m4_{k+1}",s].index) for s in (1,-1) for k in range(10)]
o=bpy.data.objects.get("base_face")
if o: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
me=bpy.data.meshes.new("base_face"); bm.to_mesh(me); bm.free(); me.use_mirror_y=True
DK=bpy.data.materials.get("base_nose-inside") or bpy.data.materials.new("base_nose-inside")
for m in (H0.data.materials[0],DK,H0.data.materials[0]): me.materials.append(m)
cr=me.attributes.new("crease_edge","FLOAT","EDGE"); pl={frozenset(x) for x in pl}
for e in me.edges:
    if frozenset(e.vertices) in pl: cr.data[e.index].value=1
F=bpy.data.objects.new("base_face",me); COL.objects.link(F); F.matrix_world=H0.matrix_world.copy(); F["etiquetas"]=json.dumps({str(i):t for i,t in ET.items()})
m=F.modifiers.new(H0.modifiers[0].name,"SUBSURF"); m.levels=m.render_levels=2
F.shape_key_add(name="Basis")
exec(codigo("matriz/claves.py"))
bpy.context.view_layer.update()
exec(codigo("matriz/acabado.py"))
