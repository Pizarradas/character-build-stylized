# Prueba de los labios: mide la forma en muchas bocas (gestos, vocales, estres y combinaciones al azar), sin renderizar. No deja nada cambiado.
# prueba_labios_(n,poses) -> {medida:(peor valor, pose)}. Los limites estan en TOPE_LAB_; los llama P.labios
import numpy as np, random
TOPE_LAB_=dict(rendija=.006,cinta=.30,hundido=4)      # separacion en la comisura de un lado abierto; grosor minimo respecto al alto del labio; estaciones del labio tapadas por la piel
def bocas_al_azar_(k,semilla=7):
    r=random.Random(semilla); L={}
    for i in range(k):
        g=dict(mandibula=r.uniform(.3,1.2),boca_lados=r.choice((0,0,r.uniform(0,1))),comisura=r.uniform(-.7,1.15),labio_alza=r.choice((0,r.uniform(0,.7))),labio_baja=r.choice((0,r.uniform(0,.7))),labio_sup=r.choice((0,.3)),boca_estrecha=r.choice((0,0,0,r.uniform(0,1))),mejilla=r.uniform(0,1),boca_lado=r.choice((0,0,r.uniform(-1,1))))
        if i%4==0: g["comisura.L"]=r.uniform(-.5,1); g["labio_alza.R"]=r.uniform(0,.8)
        L[f"azar{i}"]=g
    return L
def prueba_labios_(n,poses,detalle=False):
    O=bpy.data.objects; F=O[n+"_face"]; S=F.data.shape_keys; K=S.key_blocks; ls=[O[f"{n}_lip-{q}"] for q in("up","low")]; vl=bpy.context.view_layer
    ad=S.animation_data; ac=ad.action if ad else None; sl=ad.action_slot if ac else None; mudo={d.data_path for d in ad.drivers} if ad else set(); antes={k.name:k.value for k in K}
    if ac: ad.action=None
    D=[]
    for o in ls:
        kb=o.data.shape_keys.key_blocks; b=np.empty(330,np.float32); kb[0].data.foreach_get("co",b); M=[]
        for k in kb[1:]: a=np.empty(330,np.float32); k.data.foreach_get("co",a); M.append(a-b)
        D.append((b,np.array(M),kb))
    toca={q for g in poses.values() for x in g for q in((x,) if x in K else (x+".L",x+".R"))}; R=[]
    hueco=lambda X:[float(np.linalg.norm(X[0][j,1]-X[1][j,1])) for j in(1,9)]; H0=None
    try:
        for nom,g in {'_cero':{},**poses}.items():
            for q in toca:
                if q in K and f'key_blocks["{q}"].value' not in mudo: K[q].value=0
            for x,v in g.items():
                for q in((x,) if x in K else(x+".L",x+".R") if x+".L" in K else ()):
                    if x+".L" in g and q!=x and q in g: continue
                    K[q].value=v
            vl.update(); X=[(b+np.array([k.value for k in kb][1:],np.float32)@M).reshape(11,10,3) for b,M,kb in D]; U,L=X
            if H0 is None: H0=hueco(X); continue
            HU=hueco(X); ap=float(np.linalg.norm(U[5,1]-L[5,1]))
            if ap<.03: continue
            rend=max([0]+[float(np.linalg.norm(U[j]-L[j],axis=1).max()) for j,h,h0 in zip((0,10),HU,H0) if h>h0+.012]); cin=9      # rendija: solo en el lado que se abre; cerrado manda la forma de reposo
            for Y in X:
                for j in range(1,10):
                    a,b=Y[j,1],Y[j,6]; e=b-a; h=np.linalg.norm(e); e/=h; q=Y[j,2:6]-a; gr=np.linalg.norm(q-np.outer(q@e,e),axis=1).max(); cin=min(cin,float(gr/h))
            e_=F.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e_.to_mesh(); T=BVHTree.FromPolygons([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.polygons]); e_.to_mesh_clear(); hu=0
            for Y in X:
                for j in range(1,10):
                    p=Vector(Y[j,3]); q,no,_,_=T.find_nearest(p); hu+=(p-q).dot(no)<-.012
            R.append((nom,dict(rendija=rend,cinta=cin if ap>.08 else 1,hundido=float(hu) if ap>.08 else 0),ap))       # casi cerrada manda la forma aprobada en reposo
    finally:
        for k,v in antes.items(): K[k].value=v
        if ac: ad.action=ac; ad.action_slot=sl
        vl.update()
    if detalle: return R
    r={}
    for m,t in TOPE_LAB_.items():
        if not R: break
        p=(min if m=="cinta" else max)(R,key=lambda x:x[1][m]); x=p[1][m]
        if (x<t if m=="cinta" else x>t): r[m]=(round(x,3),p[0],sum((y[1][m]<t if m=="cinta" else y[1][m]>t) for y in R))
    return r
