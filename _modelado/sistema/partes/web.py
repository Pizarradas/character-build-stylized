# Exporta un personaje animado a GLB estandar + JSON para el visor three.js (carpeta cast).
# glTF no conoce reticulas, subdivision ni controladores: se mide la malla final en cada fotograma, se separa el movimiento rigido (nodos)
# y lo que queda se comprime en unos pocos morph targets (componentes principales de la posicion y la normal).
import struct
def _planos(n,c,solo=None):
    L=[]; O=bpy.data.objects
    if c.get("toma"):
        T=c["toma"]; i=T.get("inicio",101); L.append(dict(id="toma",nombre=T.get("nombre","Toma"),inicio=i,fin=i+T["fin"],compases=T.get("compases",[])))
    for k,T in c.get("tomas",{}).items(): i=T["inicio"]; L.append(dict(id=k,nombre=T["nombre"],inicio=i,fin=i+T["fin"],compases=T.get("compases",[]),**({"voz":f"voz/{k}{T['registro']}.wav"} if T.get("registro") is not None else {})))
    if c.get("gestos"):
        g=list(c["gestos"]); L.append(dict(id="gestos",nombre="Gestos sueltos",inicio=1,fin=14+20*len(g),compases=[dict(f=20*k,nombre=x.capitalize()) for k,x in enumerate(["reposo",*g])]))
    e=O[n+"_root"].get("estres")
    if e: e=json.loads(e); L.append(dict(id="estres",nombre="Prueba de estrés",inicio=e["inicio"],fin=e["fin"],compases=[dict(f=f,nombre=k) for k,f in e["compases"]]))
    if solo: L=[p for p in L if p["id"] in solo]
    if not L: L=[dict(id="pose",nombre="Pose",inicio=bpy.context.scene.frame_current,fin=bpy.context.scene.frame_current,compases=[])]
    def fc(i):
        ad=i.animation_data if i else None
        return [f for l in ad.action.layers for s in l.strips for b in s.channelbags for f in b.fcurves] if ad and ad.action else []
    cara=O[n+"_face"].data.shape_keys; nom=lambda f:f.data_path.split('"')[1].split(".")[0]
    P_={"cabeza":[f for f in fc(O.get(n+"_rig")) if '"head"' in f.data_path],"cuello":[f for f in fc(O.get(n+"_rig")) if '"neck"' in f.data_path],"torso":[f for f in fc(O.get(n+"_rig")) if '"torso"' in f.data_path],
        "cejas":fc(O[n+"_brow.L"].data.shape_keys),"parpados":[f for s in "LR" for f in fc(O[f"{n}_lid-up.{s}"])],"mirada":fc(O[n+"_gaze.L"]),"boca":[f for f in fc(cara) if nom(f) not in("ceja","ceno") and not nom(f).startswith("o_")]}
    for p in L:                                             # una clave cuenta solo si el valor cambia respecto a la anterior o la siguiente
        p["pistas"]={}
        for k,F in P_.items():
            S=set()
            for f in F:
                K=[(round(q.co.x),q.co.y) for q in f.keyframe_points]
                for j,(x,y) in enumerate(K):
                    if k=="mirada" and 0<j<len(K)-1 and K[j+1][0]-x==1 and x-K[j-1][0]==1: continue      # contacto: va clave a clave; se marcan solo el principio y el final
                    if p["inicio"]<=x<=p["fin"] and any(abs(y-K[m][1])>1e-4 for m in(j-1,j+1) if 0<=m<len(K)): S.add(x-p["inicio"])
            p["pistas"][k]=sorted(S)
    return L
def web(n,c,carpeta,solo=None,tol=8e-4,maxk=48):
    O=bpy.data.objects; sc=bpy.context.scene; f0=sc.frame_current; R=O[n+"_root"]; A=O[n+"_rig"]; PL=_planos(n,c,solo); fps=sc.render.fps/sc.render.fps_base
    FR=[(k,f) for k,p in enumerate(PL) for f in range(p["inicio"],p["fin"]+1)]; BN=("torso","head")
    OB=[o for o in del_dueno(n) if o.type in("MESH","CURVE") and not o.hide_get() and not o.hide_render]
    hueso=lambda o:("head" if o==O[n+"_neck"] or not o.parent else (o.parent_bone if o.parent_type=="BONE" else hueso(o.parent)) if o.parent!=R else "torso")
    HU={o:hueso(o) if o!=O[n+"_neck"] else "torso" for o in OB}; D={o:dict(p=[],n=[],m=[]) for o in OB}; BM={b:[] for b in BN}; nariz=[]; ni=None
    for k,f in FR:
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); RI=R.matrix_world.inverted(); Ae=A.evaluated_get(dg); B={b:RI@Ae.matrix_world@Ae.pose.bones[b].matrix for b in BN}
        for b in BN: BM[b].append(B[b])
        for o in OB:
            e=o.evaluated_get(dg); me=e.to_mesh(); N=len(me.vertices); p=np.empty(N*3,np.float32); q=np.empty(N*3,np.float32); me.vertices.foreach_get("co",p); me.vertex_normals.foreach_get("vector",q); d=D[o]; d["p"].append(p.reshape(-1,3)); d["n"].append(q.reshape(-1,3)); d["m"].append(B[HU[o]].inverted()@RI@e.matrix_world)
            if "t" not in d:
                me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t); s=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get("material_index",s); d["t"]=t.reshape(-1,3); d["s"]=s; d["attr"]={a.name:(lambda z:(a.data.foreach_get("value",z),z)[1])(np.empty(N,np.float32)) for a in me.attributes if a.domain=="POINT" and a.data_type=="FLOAT"}; d["mats"]=[x.material for x in e.material_slots]
            e.to_mesh_clear()
        F=D[O[n+"_nose"]]; M=np.array(R.matrix_world.inverted()@R.matrix_world@B[HU[O[n+"_nose"]]]@F["m"][-1]); w=F["p"][-1]@M[:3,:3].T+M[:3,3]
        if ni is None: ni=int(w[:,0].argmax())              # la punta de la nariz: el vertice mas adelantado
        nariz.append([round(float(w[ni][j]),4) for j in(1,2,0)])
    sc.frame_set(f0)
    for o in OB:                                            # segun el sentido de la curva, Blender da el bisel del reves: en el visor el mechon se haria sombra a si mismo
        if o.type!="CURVE" or not len(D[o]["t"]): continue
        q=D[o]["p"][0].astype(float)-D[o]["p"][0].mean(0); t=D[o]["t"]
        if np.einsum("ij,ij->",q[t[:,0]],np.cross(q[t[:,1]],q[t[:,2]]))<0: D[o]["t"]=t[:,::-1].copy(); D[o]["n"]=[-x for x in D[o]["n"]]
    buf=bytearray(); BV=[]; AC=[]; MS=[]; ND=[]; MT=[]; mid={}; CH=[[] for _ in PL]; SA=[[] for _ in PL]
    def acc(a,ct,tipo,minmax=False,norm=False,target=None,stride=None):
        while len(buf)%4: buf.append(0)
        o_=len(buf); buf.extend(a.tobytes()); v=dict(buffer=0,byteOffset=o_,byteLength=a.nbytes)
        if target: v["target"]=target
        if stride: v["byteStride"]=stride
        BV.append(v); x=dict(bufferView=len(BV)-1,componentType=ct,count=len(a),type=tipo)
        if norm: x["normalized"]=True
        if minmax: q=a[:,:3] if a.ndim>1 else a[:,None]; x["min"]=(q.min(0)/(32767 if norm else 1)).tolist() if not norm else q.min(0).tolist(); x["max"]=q.max(0).tolist()
        AC.append(x); return len(AC)-1
    i16=lambda a:np.concatenate([np.round(np.clip(a,-1,1)*32767).astype(np.int16),np.zeros((len(a),1),np.int16)],1)
    def material(m):
        if m is None: return None
        if m.name in mid: return mid[m.name]
        b=next((x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"),None); col=list(b.inputs["Base Color"].default_value)[:3]; mx=None
        if b.inputs["Base Color"].is_linked:
            x=b.inputs["Base Color"].links[0].from_node; at=next((z for z in m.node_tree.nodes if z.type=="ATTRIBUTE"),None); cs=[i for i in x.inputs if i.type=="RGBA"]
            if at and len(cs)>1: mx=(at.attribute_name,list(cs[0].default_value)[:3],list(cs[1].default_value)[:3]); col=[1,1,1]
        g=dict(name=pieza(m.name),pbrMetallicRoughness=dict(baseColorFactor=[*col,1],metallicFactor=b.inputs["Metallic"].default_value,roughnessFactor=b.inputs["Roughness"].default_value),doubleSided=True)
        es=b.inputs["Emission Strength"].default_value
        if es>0: g["emissiveFactor"]=[min(1,x*es) for x in list(b.inputs["Emission Color"].default_value)[:3]]
        MT.append(g); mid[m.name]=(len(MT)-1,mx); return mid[m.name]
    tiempos=[]; ini=[]
    for k,p in enumerate(PL): ini.append(sum(1 for q,_ in FR if q<k)); tiempos.append(acc((np.arange(p["fin"]-p["inicio"]+1)/fps).astype(np.float32),5126,"SCALAR",True))
    def canales(nd,ruta,V):
        for k,p in enumerate(PL):
            m=p["fin"]-p["inicio"]+1; a=V[ini[k]:ini[k]+m].astype(np.float32); SA[k].append(dict(input=tiempos[k],output=acc(a.reshape(-1) if ruta=="weights" else a,5126,{"rotation":"VEC4","weights":"SCALAR"}.get(ruta,"VEC3")),interpolation="LINEAR")); CH[k].append(dict(sampler=len(SA[k])-1,target=dict(node=nd,path=ruta)))
    def nodo(nombre,Ms,**k):
        T=[];Q=[];E_=[]
        for M in Ms:
            t,q,s=M.decompose()
            if Q and q.dot(Quaternion((Q[-1][3],*Q[-1][:3])))<0: q.negate()
            T.append(t[:]);Q.append((q.x,q.y,q.z,q.w));E_.append(s[:])
        T,Q,E_=map(np.array,(T,Q,E_)); ND.append(dict(name=nombre,translation=T[0].tolist(),rotation=Q[0].tolist(),scale=E_[0].tolist(),**k)); i=len(ND)-1
        for ruta,V in(("translation",T),("rotation",Q),("scale",E_)):
            if len(V)>1 and np.abs(V-V[0]).max()>1e-5: canales(i,ruta,V)
        return i
    raiz=dict(name=n,rotation=[-.5,-.5,-.5,.5],children=[]); ND.append(raiz); HN={b:nodo(b,BM[b],children=[]) for b in BN}; raiz["children"]=list(HN.values()); err={}; info={}
    for o in OB:
        d=D[o]; P_=np.stack(d["p"]); N_=np.stack(d["n"]); F_,V_=P_.shape[:2]; dp=P_-P_[0]; W=None; K=0
        if F_>1 and np.abs(dp).max()>1e-4:
            X=np.concatenate([dp.reshape(F_,-1),(N_-N_[0]).reshape(F_,-1)*.06],1).astype(np.float64); w_,U=np.linalg.eigh(gram_(X)); U=U[:,::-1]; K,Bk=comprime_(X,U,V_*3,tol,maxk)
            W=U[:,:K]; BP=Bk[:,:V_*3].reshape(K,-1,3); BNm=Bk[:,V_*3:].reshape(K,-1,3)/.06; s=np.maximum(np.abs(BP).max((1,2)),np.abs(BNm).max((1,2)))+1e-12; BP/=s[:,None,None]; BNm/=s[:,None,None]; W=W*s
            BP=np.round(BP*32767)/32767; rec=P_[0]+np.tensordot(W,BP,1)
        else: rec=np.broadcast_to(P_[0],P_.shape)
        ef=0                                                  # error real: malla del GLB contra la de Blender, en el espacio del personaje
        for j in range(F_):
            M=BM[HU[o]][j]@d["m"][j]; t,q,s_=d["m"][j].decompose(); t2,q2,s2=BM[HU[o]][j].decompose(); G=np.array(Matrix.LocRotScale(t2,q2,s2)@Matrix.LocRotScale(t,q,s_)); M=np.array(M)
            ef=max(ef,float(np.abs((rec[j]@G[:3,:3].T+G[:3,3])-(P_[j]@M[:3,:3].T+M[:3,3])).max()))
        err[pieza(o.name)]=round(ef,5); info[pieza(o.name)]=(V_,K)
        at=dict(POSITION=acc(P_[0].astype(np.float32),5126,"VEC3",True,target=34962),NORMAL=acc(N_[0].astype(np.float32),5126,"VEC3",target=34962)); tg=[dict(POSITION=acc(i16(BP[k]),5122,"VEC3",True,True,34962,8),NORMAL=acc(i16(BNm[k]),5122,"VEC3",False,True,34962,8)) for k in range(K)]; pr=[]
        for s in sorted(set(d["s"].tolist())):
            g=material(d["mats"][s] if s<len(d["mats"]) else None); a=dict(at); x=d["t"][d["s"]==s]
            if g and g[1]:
                z=np.clip(d["attr"].get(g[1][0],np.zeros(V_,np.float32)),0,1)[:,None]; a["COLOR_0"]=acc((np.array(g[1][1])*(1-z)+np.array(g[1][2])*z).astype(np.float32),5126,"VEC3",target=34962)
            q=dict(attributes=a,indices=acc(x.reshape(-1).astype(np.uint16 if V_<65535 else np.uint32),5123 if V_<65535 else 5125,"SCALAR",target=34963))
            if g: q["material"]=g[0]
            if tg: q["targets"]=tg
            pr.append(q)
        m=dict(name=pieza(o.name),primitives=pr)
        if K: m["weights"]=W[0].tolist()
        MS.append(m); i=nodo(pieza(o.name),d["m"],mesh=len(MS)-1); ND[HN[HU[o]]]["children"].append(i)
        if K: canales(i,"weights",W)
    g=dict(asset=dict(version="2.0",generator="personajes.py / web.py"),extensionsUsed=["KHR_mesh_quantization"],extensionsRequired=["KHR_mesh_quantization"],scene=0,scenes=[dict(nodes=[0])],nodes=ND,meshes=MS,materials=MT,accessors=AC,bufferViews=BV,buffers=[dict(byteLength=0)])
    an=[dict(name=p["id"],channels=CH[k],samplers=SA[k]) for k,p in enumerate(PL) if CH[k]]
    if an: g["animations"]=an
    while len(buf)%4: buf.append(0)
    g["buffers"][0]["byteLength"]=len(buf); js=json.dumps(g,separators=(",",":")).encode(); js+=b" "*(-len(js)%4); os.makedirs(carpeta,exist_ok=True)
    with open(os.path.join(carpeta,n+".glb"),"wb") as f: f.write(struct.pack("<4sII",b"glTF",2,28+len(js)+len(buf))+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+bytes(buf))
    for k,p in enumerate(PL): p["nariz"]=nariz[ini[k]:ini[k]+p["fin"]-p["inicio"]+1]
    with open(os.path.join(carpeta,n+".json"),"w",encoding="utf-8") as f: json.dump(dict(id=n,nombre=n.capitalize(),desc=c.get("desc",""),fps=fps,generado=time.strftime("%Y-%m-%d %H:%M:%S"),error_max=max(err.values()),planos=PL),f,ensure_ascii=False)
    fi=os.path.join(carpeta,"indice.json")                  # el orden es el de la portada y se puede editar a mano: aqui solo se anaden los nuevos
    try: ls=[x for x in json.load(open(fi,encoding="utf-8")) if os.path.exists(os.path.join(carpeta,x+".json"))]
    except (OSError,ValueError): ls=[]
    json.dump(ls+[n]*(n not in ls),open(fi,"w",encoding="utf-8"))
    return dict(mb=round((len(js)+len(buf))/1e6,2),error_max=max(err.values()),peores=sorted(err.items(),key=lambda x:-x[1])[:5],morphs={k:v for k,v in info.items() if v[1]},fotogramas=len(FR))
