from mathutils import Matrix
from mathutils.bvhtree import BVHTree
C=Vector((-.30,0,.05)); cabeza=bpy.data.objects["source_head"]
craneo=BVHTree.FromObject(cabeza,bpy.context.evaluated_depsgraph_get())
def dire(phi,e):
    a,e=math.radians(phi),math.radians(e); return Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))
def sup(d,l): return craneo.ray_cast(C+d*4,-d)[0]+d*l
class Peinado:
    def __init__(s,pref,nombre,color,perfil,taper,linea,cap=.10,y=2.6,curva=0):
        s.p=pref; s.linea=linea; s.capoff=cap
        s.col=s.ctl=COL_PELO
        m=s.mat=bpy.data.materials.get(pref) or bpy.data.materials.new(pref)
        m.diffuse_color=(*color,1); m.use_nodes=True
        for n in m.node_tree.nodes:
            if n.type=="BSDF_PRINCIPLED": n.inputs["Base Color"].default_value=(*color,1); n.inputs["Roughness"].default_value=.55
        s.emp=bpy.data.objects.new(pref+"-root",None); s.ctl.objects.link(s.emp); s.emp.empty_display_type="CIRCLE"; s.emp.empty_display_size=1.6
        W,G=perfil
        c=curva; q=c*.3                   # curva: los bordes se doblan hacia la cabeza
        s.perf=s._2d("profile",[((c,W),(G*.45+c*.9,W*.96),(-G*.45+c*.9,W*.92)),((-G,0),(-G+q*.0,W*.5),(-G+q*.0,-W*.5)),
            ((c,-W),(-G*.45+c*.9,-W*.92),(G*.45+c*.9,-W*.96)),((G,0),(G,-W*.5),(G,W*.5))],True,(0,y,0))
        s.tap=s._2d("taper",taper,False,(0,y,.8))
        s.casquete()
    def _2d(s,n,pts,cic,loc):
        cu=bpy.data.curves.new(f"{s.p}-{n}","CURVE"); cu.dimensions="2D"; cu.fill_mode="NONE"; cu.resolution_u=6
        sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1); sp.use_cyclic_u=cic
        for b,(p,l,r) in zip(sp.bezier_points,pts):
            b.handle_left_type=b.handle_right_type="FREE"; b.co=(*p,0); b.handle_left=(*l,0); b.handle_right=(*r,0)
        o=bpy.data.objects.new(cu.name,cu); o.location=loc; o.hide_render=True; s.ctl.objects.link(o); return o
    def m(s,n,r,f,libres,radios,lift=.08,hund=-.17,esp=False,emer=0):
        """r: raiz (azimut, elevacion). f: hasta donde abraza la cabeza, o None. libres: [(fuera, arriba)] en mundo desde f."""
        er=dire(*r); fin=f or r; ef=dire(*fin); arco=er.angle(ef) if f else 0
        a=math.radians(fin[0]); H=Vector((math.cos(a),math.sin(a),0)); Z=Vector((0,0,1))
        tg=(ef-er*er.dot(ef)).normalized() if f else dire(r[0],r[1]+90)
        k=max(1,round(math.degrees(arco)/42)) if f else 0
        l0,l1=lift if isinstance(lift,tuple) else (lift,lift); lift=l1
        an=[arco*i/k for i in range(1,k+1)]
        if emer: e0=math.radians(emer); an=[e0]+[e0+(arco-e0)*i/k for i in range(1,k+1)]   # sale de la piel enseguida
        pts=[sup(er,hund)]+[sup(er*math.cos(x)+tg*math.sin(x),l0+(l1-l0)*i/max(1,len(an)-1)) for i,x in enumerate(an)]
        pts+=[(pts[-1] if f else sup(er,0))*0+(sup(ef,lift if f else 0))+H*x+Z*z for x,z in libres]
        w=er.cross(tg).normalized()
        M=Matrix((tg,w.cross(tg),w)).transposed().to_4x4(); M.translation=pts[0]; inv=M.inverted()
        cu=bpy.data.curves.new(f"{s.p}-{n}","CURVE"); cu.dimensions="3D"; cu.resolution_u=10; cu.twist_mode="MINIMUM"
        cu.bevel_mode="OBJECT"; cu.bevel_object=s.perf; cu.taper_object=s.tap; cu.taper_radius_mode="MULTIPLY"; cu.use_fill_caps=True
        sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1); sp.use_smooth=True
        if not isinstance(radios,(list,tuple)): radios=[radios]*len(pts)
        if len(radios)!=len(pts):        # reparte los radios a lo largo del mechon
            R,K=radios,len(pts)-1; radios=[]
            for i in range(K+1):
                x=i*(len(R)-1)/K; a0=min(int(x),len(R)-2); radios.append(R[a0]+(R[a0+1]-R[a0])*(x-a0))
        for b,p,q in zip(sp.bezier_points,pts,radios):
            b.co=inv@p; b.radius=q; b.handle_left_type=b.handle_right_type="AUTO"
        cu.materials.append(s.mat)
        o=bpy.data.objects.new(cu.name,cu); s.col.objects.link(o); o.parent=s.emp; o.matrix_basis=M
        if esp:
            q=o.modifiers.new("Espejo","MIRROR"); q.use_axis=(False,True,False); q.mirror_object=s.emp; q.use_mirror_merge=False
        return o
    def _l(s,phi):
        p=abs((phi+180)%360-180)
        for (a,x),(b,y) in zip(s.linea,s.linea[1:]):
            if a<=p<=b: f=(p-a)/(b-a); f=f*f*(3-2*f); return x+(y-x)*f
    def casquete(s):
        bm=bmesh.new(); N=6; g={}
        for i in range(N+1):
            for j in range(N+1):
                x,y=2*i/N-1,2*j/N-1; m=max(abs(x),abs(y)); r=math.hypot(x,y) or 1
                g[i,j]=bm.verts.new(sup(dire(math.degrees(math.atan2(y,x)),90-32*m),.05))
        for i in range(N):
            for j in range(N): bm.faces.new((g[i,j],g[i+1,j],g[i+1,j+1],g[i,j+1]))
        an=[(i,0) for i in range(N)]+[(N,j) for j in range(N)]+[(i,N) for i in range(N,0,-1)]+[(0,j) for j in range(N,0,-1)]
        ant=[g[k] for k in an]; az=[math.degrees(math.atan2(2*j/N-1,2*i/N-1)) for i,j in an]
        for q in range(1,5):
            act=[bm.verts.new(sup(dire(a,58+(s._l(a)-58)*q/4),.05)) for a in az]
            for k in range(len(act)):
                l=(k+1)%len(act); bm.faces.new((ant[k],act[k],act[l],ant[l]))
            ant=act
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if sum(f.normal.dot(f.calc_center_median()-C) for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
        for f in bm.faces: f.smooth=True
        me=bpy.data.meshes.new(s.p+"-cap"); bm.to_mesh(me); bm.free(); me.materials.append(s.mat)
        o=bpy.data.objects.new(me.name,me); s.col.objects.link(o); o.parent=s.emp
        q=o.modifiers.new("Ajuste a la cabeza","SHRINKWRAP"); q.target=cabeza; q.wrap_mode="OUTSIDE_SURFACE"; q.offset=s.capoff
        q=o.modifiers.new("Grosor","SOLIDIFY"); q.thickness=.09; q.offset=-1
        q=o.modifiers.new("Subdivision","SUBSURF"); q.levels=q.render_levels=2
