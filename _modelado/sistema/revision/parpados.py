# Prueba de parpados y pestanas: lanza rayos sobre cada ojo desde varios angulos y mira en que orden aparecen ojo, parpado, pestana y piel
TOPE_PAR_=dict(blanco=30,rendija=6)                                      # rayos de 41x41 por vista; por debajo no se aprecia
def ojos_al_azar_(n):
    r=random.Random(7); P={}
    for i in range(n): u=r.uniform(-14,70); P[f"azar{i}"]=dict(up=u,low=r.uniform(-70,min(-4,u-6)),roll=r.uniform(-14,14),mejilla=r.uniform(0,1))
    return P
def prueba_parpados_(n,PE,gesto):
    """-> {fallo: [casos, peor, pose, lado, vista]}. blanco: ojo a la vista por fuera de la pestana o del parpado; rendija: ojo cerrado que deja ver blanco"""
    O=bpy.data.objects; R={}; M=41; VI=((0,0),(40,0),(-25,0),(20,-30),(20,30))
    def malla(o,dg):
        e=o.evaluated_get(dg); m=e.to_mesh(); W=o.matrix_world; V=[W@v.co for v in m.vertices]; Q=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return BVHTree.FromPolygons(V,Q) if Q else None
    def apunta(f,z,*d):
        if z>TOPE_PAR_[f if f=="rendija" else "blanco"]: r=R.setdefault(f,[0,0]); r[0]+=1; R[f]=[r[0],*max([r[1:],[z,*d]],key=lambda x:x[0])]
    for q,g in PE.items():
        gesto(n,g); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); k=O[n+"_root"].matrix_world.to_scale().x; W=O[n+"_face"].matrix_world.to_3x3().normalized(); piel=malla(O[n+"_face"],dg)
        for L,s in(("L",1),("R",-1)):
            C=O[f"{n}_eye.{L}"].matrix_world.translation; B=[("piel",piel)]
            for t,x in(("ojo","eye"),("U","lid-up"),("D","lid-low"),("u","lash-up"),("d","lash-low")):
                o=O[f"{n}_{x}.{L}"]
                if not o.hide_render and (b:=malla(o,dg)): B.append((t,b))
            cerr=g.get("up",99)<=-12 and g.get("low",-99)>=-14
            for az,el in VI:
                a,e=math.radians(az*s),math.radians(el); d=-(W@Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))); X=d.cross(W@Vector((0,0,1))).normalized(); Y=X.cross(d); bl=ta=oj=0
                for i in range(M):
                    c=[]
                    for j in range(M):
                        o_=C-d*2*k+X*((i-M//2)/(M//2)*.33*k)+Y*((j-M//2)/(M//2)*.33*k); m=(9e9,"")
                        for t,b in B:
                            h=b.ray_cast(o_,d)
                            if h[0] is not None and h[3]<m[0]: m=(h[3],t)
                        c.append(m[1])
                    E=[j for j in range(M) if c[j]=="ojo"]; oj+=len(E); I={t:[j for j in range(M) if c[j]==t] for t in "UDud"}
                    if I["d"]: bl+=sum(j<min(I["d"]) for j in E)
                    if I["u"]: bl+=sum(j>max(I["u"]) for j in E)
                    if I["D"]: ta+=sum(j<max(I["D"]) for j in E)
                    if I["U"]: ta+=sum(j>min(I["U"]) for j in E)
                apunta("pestana",bl,q,L,(az,el)); apunta("parpado",ta,q,L,(az,el))
                if cerr: apunta("rendija",oj,q,L,(az,el))
    return R
