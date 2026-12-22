FR=BVHTree.FromObject(bpy.data.objects["source_head"],bpy.context.evaluated_depsgraph_get())
def sxn(y,z): return FR.ray_cast(Vector((4,abs(y),z)),Vector((-1,0,0)))[0].x
# columnas: 0 lomo, a canto del lomo/punta, g surco, b aleta, c borde metido en la cara
ZF=(-.07,-.21,-.36,-.49,-.585)
T0=dict(x=(.640,.755,.835,.915,.985),y=(0,)*5)
TA=dict(x=(.632,.742,.815,.890,.955),y=(.030,.038,.046,.060,.074))
TG=dict(x=(.615,.700,.740,.775,.800),y=(.055,.066,.078,.096,.112))
TB=dict(x=(.590,.635,.660,.695,.775),y=(.078,.094,.110,.138,.186))
YC=(.090,.112,.130,.155,.188)
BORDE={"0":(.945,0,-.638),"a":(.912,.064,-.643),"g":(.840,.112,-.655),"b":(.765,.176,-.672),"c":(.600,.178,-.680)}
BAJO={"m1":(.880,0,-.668),"mx":(.810,0,-.684),"m2":(.600,0,-.690)}
FOSA=[("n1",(.872,.036,-.668)),("ng",(.846,.082,-.668)),("n2",(.795,.128,-.680)),("n3",(.740,.118,-.688)),("n4",(.735,.054,-.690)),("n5",(.800,.034,-.684))]
def hacer_nariz():
    bm=bmesh.new(); V={}
    def v(t,s,p): V[t,s]=bm.verts.new((p[0],p[1]*s,p[2])); return V[t,s]
    for i,z in enumerate(ZF):
        v(f"0{i}",1,(T0["x"][i],0,z))
        for s in (1,-1):
            for k,D in (("a",TA),("g",TG),("b",TB)): v(f"{k}{i}",s,(D["x"][i],D["y"][i],z))
            v(f"c{i}",s,(sxn(YC[i],z)-.10,YC[i],z))
    for k,p in BORDE.items():
        for s in ((1,) if k=="0" else (1,-1)): v(k+"5",s,p)
    for k,p in BAJO.items(): v(k,1,p)
    cen=sum((Vector(p) for _,p in FOSA),Vector())/6
    for s in (1,-1):
        for k,p in FOSA:
            p=Vector(p); v(k,s,p); q=cen+(p-cen)*.80+Vector((0,0,.016)); v(k+"i",s,q); q=cen+(p-cen)*.66+Vector((-.01,0,.085)); v(k+"f",s,q)
    G=lambda t,s: V[t,1] if (t,s) not in V else V[t,s]
    osc=[]
    for s in (1,-1):
        F=[]
        for i in range(5):
            for k,l in zip("0agb","agbc"): F.append((f"{k}{i}",f"{l}{i}",f"{l}{i+1}",f"{k}{i+1}"))
        F+=[("05","a5","n1","m1"),("a5","g5","ng","n1"),("g5","b5","n2","ng"),("b5","c5","n3","n2"),("c5","m2","n4","n3"),("m2","mx","n5","n4"),("mx","m1","n1","n5")]
        N=[k for k,_ in FOSA]
        for a,b in (("",'i'),("i","f")):
            for j in range(6): F.append((N[j]+a,N[(j+1)%6]+a,N[(j+1)%6]+b,N[j]+b))
        F+=[("n1f","ngf","n2f","n5f"),("n5f","n2f","n3f","n4f")]
        for f in F:
            q=bm.faces.new([G(t,s) for t in (f if s>0 else f[::-1])])
            if sum(t.endswith("f") for t in f)>=2: q.material_index=1
    bm.verts.index_update(); tags={x.index:k for k,x in V.items()}
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    f=max(bm.faces,key=lambda f:f.calc_center_median().x)
    if f.normal.x<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    me=bpy.data.meshes.new("base_nose-tmp"); bm.to_mesh(me); bm.free(); me.use_mirror_y=True; return me,tags,cen
def fila(t): return int(t[1]) if t[0] in "0agbc" and t[1:].isdigit() else 6       # 6 = parte de abajo
def claves(o,tags,cen):
    o.shape_key_add(name="Basis"); vs=o.data.vertices
    medio=lambda t:t[0] in "0a" and fila(t)<6
    W=lambda t,w:w[fila(t)]
    R={
     "r_nariz_ancha":lambda t,c:(0,c.y*.50*W(t,(0,.1,.3,.7,1,1,1)),0),
     "r_nariz_larga":lambda t,c:(.08*W(t,(0,0,.2,.6,1,1,.6))*(t[0]!="c" and t not in("m2",)),0,W(t,(0,0,-.02,-.05,-.08,-.09,-.09))),
     "r_nariz_corta":lambda t,c:(-.05*W(t,(0,0,.3,.7,1,1,.6))*(t[0]!="c" and t!="m2"),0,W(t,(-.10,-.06,.02,.07,.10,.11,.11))),
     "r_nariz_aguilena":lambda t,c:((W(t,(0,.06,.10,.05,0,-.01,0)) if t[0]=="0" else .75*W(t,(0,.06,.10,.05,0,-.01,0)) if t[0]=="a" else 0),0,(W(t,(0,0,0,-.01,-.05,-.06,0)) if medio(t) else -.035 if t=="m1" else 0)),
     "n_respingona":lambda t,c:((W(t,(0,-.01,-.045,-.035,.0,-.010,0)) if medio(t) else 0),0,(W(t,(0,0,0,.03,.055,.060,0)) if medio(t) else .042 if t[:2] in("m1","n1","ng") else .045 if t=="g5" else .025 if t[:2]=="mx" or t[:2]=="n5" else 0)),
     "n_punta_bola":lambda t,c:((.055*W(t,(0,0,0,-.2,1,.9,0)) if medio(t) else 0),(c.y*.62*W(t,(0,0,0,.2,1,1,0)) if t[0]=="a" else c.y*.26*W(t,(0,0,0,.1,1,1,0)) if t[0]=="g" else 0),-.028 if t in("05","a5","m1") else 0),
     "n_punta_fina":lambda t,c:((.03*W(t,(0,0,0,.4,1,.8,0)) if medio(t) else 0),(-c.y*.42*W(t,(0,0,.2,.7,1,1,0)) if t[0] in"ag" and fila(t)<6 else 0),0),
     "n_aletas":lambda t,c:((.03*W(t,(0,0,0,.3,1,.8,0)) if t[0]=="b" else -.03*W(t,(0,0,0,.4,1,.4,0)) if t[0]=="g" and fila(t)<6 else 0),(math.copysign(.045*W(t,(0,0,0,.35,1,1,0)),c.y) if t[0] in"bc" else math.copysign(.03,c.y) if t[:2] in("n2","n3") else 0),.02 if t=="b4" else 0),
     "n_fosas":lambda t,c:(((c.x-cen.x)*.35,math.copysign((abs(c.y)-cen.y)*.40,c.y),.012 if t[-1]=="i" else 0) if t[0]=="n" else (0,math.copysign(.015,c.y),.010) if t in("b5","b4") else (0,0,0)),
     "n_puente_alto":lambda t,c:((1 if t[0]=="0" else .9 if t[0]=="a" else .4 if t[0]=="g" else 0)*W(t,(.015,.07,.06,.025,0,0,0)),0,0),
     "n_puente_ancho":lambda t,c:(0,c.y*.55*W(t,(1,1,.9,.4,0,0,0)),0),
     "n_torcida":lambda t,c:(0,(W(t,(0,.02,.05,.03,.01,0,0)) if t[0]!="c" else 0),0)}
    for n,f in R.items():
        k=o.shape_key_add(name=n,from_mix=False); k.slider_min,k.slider_max=-1,(1 if n=="n_punta_fina" else 1.5)
        for i,(t,s) in tags.items():
            d=f(t,vs[i].co)
            if any(d): k.data[i].co=vs[i].co+Vector(d)
TIPOS=[("base",{}),("recta y alta",dict(n_puente_alto=1,r_nariz_larga=.5,n_punta_fina=.5)),("aguilena",dict(r_nariz_aguilena=1.1,r_nariz_larga=.3)),("respingona",dict(n_respingona=1.2,r_nariz_corta=.5,n_punta_fina=.2)),
 ("ancha",dict(r_nariz_ancha=.55,n_aletas=.9,n_puente_alto=-.4,n_punta_bola=.4,n_fosas=.4)),("de bola",dict(n_punta_bola=1.4,r_nariz_ancha=.25,n_puente_alto=-.3)),("chata",dict(r_nariz_corta=1,n_puente_alto=-.6,n_aletas=.4,n_punta_bola=.3)),("torcida",dict(n_torcida=1.1,n_puente_ancho=.2,r_nariz_aguilena=.3,n_aletas=.3))]
