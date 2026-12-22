# Prueba de cejas: cuanto se dobla cada una en un tramo igual a su grosor (codo), cuanto queda tapada por la piel (hundida) y cuanto se despega (suelta)
TOPE_CEJ_=dict(codo=29.5,hundida=25,suelta=.4)
def _eje_ceja(o):
    K=o.data.shape_keys.key_blocks; g=lambda d:[d[0].co,d[0].handle_right,d[1].handle_left,d[1].co,d[1].handle_right,d[2].handle_left,d[2].co]; B=g(K[0].data); X=[b.copy() for b in B]
    for k in K[1:]:
        if abs(k.value)>1e-6: X=[x+(q-b)*k.value for x,q,b in zip(X,g(k.data),B)]
    return np.array([X[i]*(1-t)**3+X[i+1]*3*t*(1-t)**2+X[i+2]*3*t*t*(1-t)+X[i+3]*t**3 for i in(0,3) for t in(j/24 for j in range(24))]+[X[6]])
def _codo(S,w):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; u=np.linspace(0,L[-1],60); T=np.diff(np.stack([np.interp(u,L,S[:,j]) for j in range(3)],1),axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; h=min(len(T)-1,max(1,round(w/u[1])))
    return math.degrees(math.acos(max(-1,min(1,float((T[:-h]*T[h:]).sum(1).min())))))
def prueba_cejas_(n,PE,gesto):
    """-> {fallo: [casos, peor, pose, lado]}"""
    O=bpy.data.objects; R={}; M=26; D=Vector((-1,0,0))
    def malla(o,dg): e=o.evaluated_get(dg); m=e.to_mesh(); W=o.matrix_world; V=[W@v.co for v in m.vertices]; Q=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return V,BVHTree.FromPolygons(V,Q)
    for q,g in PE.items():
        gesto(n,g); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); k=O[n+"_root"].matrix_world.to_scale().x; cara=malla(O[n+"_face"],dg)[1]
        for L in "LR":
            o=O[f"{n}_brow.{L}"]; V,b=malla(o,dg); piel=(cara,malla(O[f"{n}_lid-up.{L}"],dg)[1]); X=max(v.x for v in V)+k; ys=[v.y for v in V]; zs=[v.z for v in V]; tot=tap=0; fl=0
            for i in range(M):
                for j in range(M):
                    p=Vector((X,min(ys)+(max(ys)-min(ys))*(i+.5)/M,min(zs)+(max(zs)-min(zs))*(j+.5)/M)); h=b.ray_cast(p,D)[3]
                    if h is None: continue
                    t=min((x for x in(a.ray_cast(p,D)[3] for a in piel) if x is not None),default=None); tot+=1
                    if t is not None: tap+=t<h; fl=max(fl,(t-h)/k)
            for f,z in(("codo",_codo(_eje_ceja(o),2*o.data.bevel_depth)),("hundida",100*tap/max(1,tot)),("suelta",fl)):
                if z>TOPE_CEJ_[f]: r=R.setdefault(f,[0,0]); r[0]+=1; R[f]=[r[0],*max([r[1:],[round(z,2),q,L]],key=lambda x:x[0])]
    return R
