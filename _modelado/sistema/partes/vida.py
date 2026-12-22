# Vida: lo que un animador anade encima de las poses de una toma. Se calcula solo al poner la toma y se puede rehacer.
# 1 pausas vivas: respiracion y deriva minima (modificadores de curva, no tocan las claves)   2 `contacto`: los ojos se quedan en su objetivo aunque la cabeza se mueva
# 3 micromovimientos del ojo durante el contacto   4 el parpado sigue a la pupila   5 `tiembla`: temblor de cabeza y mandibula en la tension maxima
VIDA_=dict(respira=1.0,deriva=1.0,micro=1.0)            # campo `vida` de la toma (o de la ficha); 0 lo quita
def _curvas(i):
    ad=i.animation_data if i else None
    return {(f.data_path,f.array_index):f for l in ad.action.layers for s in l.strips for b in s.channelbags for f in b.fcurves} if ad and ad.action else {}
def _bloques(n):
    O=bpy.data.objects; L=[O[n+"_rig"],O[n+"_face"].data.shape_keys,O[n+"_eye.L"].data.shape_keys]
    for s in "LR": L+=[O.get(f"{n}_{q}.{s}") for q in("lid-up","lid-low","eye","gaze","glint")]+[O[f"{n}_brow.{s}"].data.shape_keys]
    return [x for x in L if x]
def limpia_tramo(n,a,b):
    """quita las claves y los modificadores de una toma anterior en ese tramo"""
    for i in _bloques(n):
        for f in _curvas(i).values():
            for m in [m for m in f.modifiers if m.use_restricted_range and a-8<=m.frame_start<=b]: f.modifiers.remove(m)
            K=[q for q in f.keyframe_points if a<=q.co.x<=b]
            if not K: continue
            X=[(q.co.x,q.co.y) for q in f.keyframe_points if not a<=q.co.x<=b]
            if not X: X=[(a,K[0].co.y)]
            for q in reversed(f.keyframe_points[:]):
                if a<=q.co.x<=b and len(f.keyframe_points)>1: f.keyframe_points.remove(q,fast=True)
            f.update()
def _mod(f,tipo,a,b,mezcla=6,**k):
    if not f: return
    m=f.modifiers.new(tipo)
    for p,v in k.items(): setattr(m,p,v)
    m.use_restricted_range=True; m.frame_start,m.frame_end=a,b; m.blend_in,m.blend_out=min(mezcla,(b-a)//3),min(mezcla,(b-a)//3)
def vida(n,c,T,i0):
    V={**VIDA_,**(c.get("vida") or {}),**(T.get("vida") or {})}; O=bpy.data.objects; A=O[n+"_rig"]; a,b=i0,i0+T["fin"]; FA=_curvas(A); r=math.radians
    hu=lambda k,p,i:FA.get((f'pose.bones["{k}"].{p}',i))
    # 1 pausas vivas
    s=V["respira"]; d=V["deriva"]
    if s:
        _mod(hu("torso","location",1),"FNGENERATOR",a,b,function_type="SIN",use_additive=True,amplitude=.011*s,phase_multiplier=2*math.pi/74,phase_offset=-a*2*math.pi/74)
        _mod(hu("torso","rotation_euler",0),"FNGENERATOR",a,b,function_type="SIN",use_additive=True,amplitude=-r(.55)*s,phase_multiplier=2*math.pi/74,phase_offset=-(a+5)*2*math.pi/74)
    if d:
        for j,(k,i,g,e) in enumerate((("head",0,2.6,38),("head",1,3.0,46),("head",2,2.2,42),("neck",0,.9,52),("neck",1,1.0,58))): _mod(hu(k,"rotation_euler",i),"NOISE",a,b,blend_type="ADD",strength=r(g)*d,scale=e,phase=a*.37+j*7.3,depth=0)
    # 5 temblor
    FK=_curvas(O[n+"_face"].data.shape_keys)
    for x in T.get("tiembla",[]):
        u,v,q=x[0]+i0,x[1]+i0,x[2] if len(x)>2 else 1
        for j,(i,g) in enumerate(((0,1.4),(2,1.8))): _mod(hu("head","rotation_euler",i),"NOISE",u,v,3,blend_type="ADD",strength=r(g)*q,scale=3.2,phase=j*5+1.7,depth=0)
        _mod(FK.get(('key_blocks["mandibula"].value',0)),"NOISE",u,v,3,blend_type="ADD",strength=.10*q,scale=4.1,phase=9.1,depth=0)
    # parpadeos: el ojo aguanta abierto hasta 3 fotogramas antes; sin esa clave el parpado caia poco a poco
    for q_ in("lid-up","lid-low"):
        for L in "LR":
            F=_curvas(O[f"{n}_{q_}.{L}"]); fu=_curvas(O[f"{n}_lid-up.{L}"]).get(("rotation_euler",1))
            if not fu or ("rotation_euler",1) not in F: continue
            K=sorted((q.co.x,q.co.y) for q in F["rotation_euler",1].keyframe_points if a<=q.co.x<=b); U=dict((round(q.co.x),q.co.y) for q in fu.keyframe_points)
            for (x0,y0),(x1,y1) in zip(K,K[1:]):
                if U.get(round(x1),-1)>r(6) and U.get(round(x0),1)<r(-6) and x1-x0>4:
                    for (p,i),f in F.items():
                        if p in("rotation_euler","scale"): v=[q.co.y for q in f.keyframe_points if abs(q.co.x-x0)<.5]; v and f.keyframe_points.insert(x1-3,v[0]); f.update()
    # 2-3 contacto: se despeja la orientacion de la cabeza y se gira el ojo lo contrario
    def gira(f):
        M=Matrix.Identity(3)
        for k in("torso","neck","head"):
            R=A.data.bones[k].matrix_local.to_3x3(); e=[(hu(k,"rotation_euler",i).evaluate(f) if hu(k,"rotation_euler",i) else 0) for i in range(3)]; M=M@R@Euler(e,"ZXY").to_matrix()@R.inverted()
        return M
    az=__import__("random").Random(a+len(n)); E=c.get("E",{}); hechos=0
    for x in T.get("contacto",[]):
        f0,f1=x[0]+i0,x[1]+i0; ty,tp=(x[2] if len(x)>2 else 0),(x[3] if len(x)>3 else 0); D=Euler((0,r(-tp),r(ty))).to_matrix()@Vector((1,0,0)); sig=f0+az.randint(9,16); m=(0,0); Y={}
        for f in range(f0,f1+1):
            if f>=sig: m=(az.choice((-1,1))*az.uniform(1.2,2.6)*V["micro"],az.uniform(-1.3,1.0)*V["micro"]) if m==(0,0) or az.random()<.6 else (0,0); sig=f+az.randint(8,22)
            q=gira(f).inverted()@D; y=math.degrees(math.atan2(q.y,q.x))+m[0]; p=math.degrees(math.asin(max(-1,min(1,q.z))))+m[1]; Y[f]=(24*math.tanh(y/24) if abs(y)>14 else y,max(-16,min(13,p)))
        for L,s_ in(("L",1),("R",-1)):
            g=O[f"{n}_gaze.{L}"]; ey=O[f"{n}_eye.{L}"]; F=_curvas(g)
            for i in range(3):
                f_=F[("location",i)]
                for q in reversed(f_.keyframe_points[:]):
                    if f0<=q.co.x<=f1: f_.keyframe_points.remove(q,fast=True)
            for f,(y,p) in Y.items():
                q=Euler((0,r(-p),r(y+2*s_))).to_matrix()@Vector((1,0,0)); l=ey.location+q*((2.0-ey.location.x)/q.x)-g.parent.location
                for i in range(3): k=F[("location",i)].keyframe_points.insert(f,l[i],options={"FAST"}); k.interpolation="LINEAR" if f<f1 else "BEZIER"
            # al soltar el objetivo, el golpe de vista arranca desde donde miraba: sin esto el ojo saltaba un fotograma a su reposo y volvia
            K=sorted({round(q.co.x) for q in F[("location",0)].keyframe_points if q.co.x>f1+.5})
            if len(K)>1 and K[0]-f1<=3 and K[1]-K[0]<=3 and not any(u[0]+i0<=K[0] for u in T["contacto"] if u[0]+i0>f1):
                q=gira(K[0]).inverted()@D; y=math.degrees(math.atan2(q.y,q.x)); y=24*math.tanh(y/24) if abs(y)>14 else y; p=max(-16,min(13,math.degrees(math.asin(max(-1,min(1,q.z)))))); q=Euler((0,r(-p),r(y+2*s_))).to_matrix()@Vector((1,0,0)); l=ey.location+q*((2.0-ey.location.x)/q.x)-g.parent.location
                for i in range(3):
                    for k in F[("location",i)].keyframe_points:
                        if round(k.co.x)==K[0]: k.co.y=l[i]
            for i in range(3): F[("location",i)].update()
            # 4 el parpado acompana a la pupila (solo si esta abierto)
            lf=_curvas(O[f"{n}_lid-up.{L}"]).get(("rotation_euler",1))
            if lf:
                for q in lf.keyframe_points:
                    f=round(q.co.x)
                    if f in Y and q.co.y<r(-8): dy=-r(.45*max(-14,min(8,Y[f][1]))); q.co.y+=dy; q.handle_left.y+=dy; q.handle_right.y+=dy
                lf.update()
        hechos+=1
    return hechos
