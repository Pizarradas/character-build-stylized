# Correcciones que salen de la prueba de estres. Se aplican al personaje ya montado (no lo rehacen) y se pueden repetir sin acumularse
import re
from mathutils.interpolate import poly_3d_calc
def _pone(o,n,D,F):
    """suma D (por vertice) a la clave n; guarda lo anterior para poder repetir"""
    K=o.data.shape_keys.key_blocks; B=K[0].data; k=K.get(n)
    if not k: k=o.shape_key_add(name=n,from_mix=False); k.value=0; k.slider_min,k.slider_max=-2,2; d=k.driver_add("value").driver; d.type="AVERAGE"; v=d.variables.new(); v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path=f'key_blocks["{n}"].value'
    for i,x in enumerate(D): k.data[i].co=B[i].co+x
def encias(n):
    """al separar los labios con los dientes juntos, la encia y la raiz del diente acompanan al labio: ya no queda un hueco negro"""
    F=bpy.data.objects[n+"_face"]; r=0
    for q,c,s in(("teeth-up","labio_alza",1),("teeth-low","labio_baja",-1)):
        o=bpy.data.objects.get(f"{n}_{q}")
        if not o or len(o.data.vertices)%8: continue
        B=[v.co.copy() for v in o.data.shape_keys.key_blocks[0].data]; PE=(1,1,.28,.28,.1,0,0,.3)      # por fila: encia entera, raiz a medias, filo quieto
        for L,l in(("L",1),("R",-1)):
            D=[]
            for i,p in enumerate(B): y=p.y*l; w=math.exp(-((y-.10)/(.16 if y<.10 else .13))**2); D.append(Vector((((0 if s>0 else -.03)-.10*abs(p.y))*w*PE[i%8],0,(.125 if s>0 else -.080)*w*PE[i%8])))
            _pone(o,f"{c}.{L}",D,F); r+=1
    return r
def comisuras(n):
    """mando l_comisura: labio grueso en la esquina. Con la boca abierta lo sustituye la clave automatica `abierta`"""
    F=bpy.data.objects[n+"_face"]; r=0
    for q in("lip-up","lip-low"):
        o=bpy.data.objects.get(f"{n}_{q}"); k=o and o.data.shape_keys.key_blocks.get("l_comisura")
        if not k: continue
        k.driver_remove("value"); d=k.driver_add("value").driver; d.type="SCRIPTED"
        for a,c,D in(("c","l_comisura",F),("x","abierta_cierre.L",o),("y","abierta_cierre.R",o)): v=d.variables.new(); v.name=a; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=D.data.shape_keys; t.data_path=f'key_blocks["{c}"].value'
        d.expression="c*(1-max(x,y))"; r+=1                               # `abierta` ya engorda la esquina y cierra los dos labios en anillo; el mando solo cuenta con la boca casi cerrada
    return r
def _geo(o,tris=True):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); M=e.matrix_world; V=[M@v.co for v in m.vertices]; C=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return V,C
def _arbol(os):
    V=[];C=[]
    for o in os: v,c=_geo(o); k=len(V); V+=v; C+=[tuple(i+k for i in x) for x in c]
    return BVHTree.FromPolygons(V,C) if C else None
def tope_cejas(n):
    """hasta donde pueden subir sin entrar en el pelo y juntarse sin chocar. Se guarda en cada ceja (ceja['tope']) y los gestos lo respetan"""
    O=bpy.data.objects; BR=[O.get(f"{n}_brow.{L}") for L in "LR"]
    if not all(BR): return None
    FK=O[n+"_face"].data.shape_keys.key_blocks; CF=[k for k in FK if k.name.split(".")[0] in("ceja","ceno")]; fi={k.name:k.value for k in CF}      # la frente arrastra la ceja
    vl=bpy.context.view_layer; KB=[b.data.shape_keys.key_blocks for b in BR]; ini=[{k.name:k.value for k in K} for K in KB]; lim=[{k.name:(k.slider_min,k.slider_max) for k in K} for K in KB]
    pelo=_arbol([o for o in del_dueno(n) if pieza(o.name).startswith("hair") and o.type in("MESH","CURVE") and not o.hide_get() and not o.name.endswith(("-cap","-profile","-taper"))])
    def pon(g,s):
        for K in KB:
            for k in("int","ext","arco","ceno"): K[k].slider_min,K[k].slider_max=-3,3; K[k].value=g.get(k,0)*s
        for k in CF: k.value=s*(g.get("ceno",0) if k.name.startswith("ceno") else .4*sum(g.get(q,0) for q in("int","ext","arco")))
        vl.update()
    choca=lambda:sum(len(_arbol([b]).overlap(pelo)) for b in BR) if pelo else 0
    def busca(g,mal):
        pon(g,1)
        if not mal(): return 1
        a,b=0,1
        for _ in range(6):
            m=(a+b)/2; pon(g,m); a,b=(a,m) if mal() else (m,b)
        return a
    SU=dict(int=1.9,ext=1.6,arco=1); CE=dict(int=-1.1,ext=.6,ceno=1.3)
    pon({},0); c0=choca(); su=busca(SU,lambda:choca()>c0+12) if c0<60 else 1; su=max(su,.35)      # flequillo que ya tapa la ceja en reposo: no se limita, pasa por debajo
    def juntas():
        a,b=(_geo(x)[0] for x in BR); return min(v.y for v in a)-max(v.y for v in b)<.012
    ce=busca(CE,juntas); tope=dict(int=1.9*su,ext=1.6*su,arco=su,ceno=1.3*ce) if su<1 else dict(int=3,ext=3,arco=3,ceno=1.3*ce)
    if ce==1: tope["ceno"]=3
    for b,K,i,l in zip(BR,KB,ini,lim):
        t={k:max(v,i.get(k,0)) for k,v in tope.items()}; b["tope"]=json.dumps(t)
        for k in("int","ext","arco","ceno"): K[k].slider_min,K[k].slider_max=l[k]; K[k].value=i[k]
        for k,v in t.items(): K[k].slider_min,K[k].slider_max=-3,min(3,v)
    for k in CF:
        k.value=fi[k.name]
    vl.update(); return dict(sube=round(su,2),ceno=round(ce,2),reposo=c0)
def bigote(n):
    """el bigote se aparta hacia delante cuando el labio sale a buscarlo"""
    O=bpy.data.objects; BG=[o for o in del_dueno(n) if pieza(o.name).startswith("moustache") and o.type=="CURVE"]; F=O[n+"_face"]; UP=O.get(n+"_lip-up")
    if not BG or not UP: return 0
    K=F.data.shape_keys.key_blocks; vl=bpy.context.view_layer; ini={k.name:k.value for k in K[1:]}; r=0
    def hueco():
        T=_arbol([F,UP]); R=[]
        for o in BG:
            M=o.matrix_world; q0=o.data.shape_keys.key_blocks; n_=len(o.data.splines[0].bezier_points); W=[]
            for i in range(n_):
                for a in("co","handle_left","handle_right"):
                    p=getattr(q0[0].data[i],a).copy(); [p.__iadd__((getattr(k.data[i],a)-getattr(q0[0].data[i],a))*k.value) for k in q0[1:] if k.value]; p=M@p; rr=o.data.bevel_depth*q0[0].data[i].radius
                    X=[h.x for dz in(-rr,0,rr) for h in [T.ray_cast(Vector((4,p.y,p.z+dz)),Vector((-1,0,0)))[0]] if h]; W.append(max(X)-p.x if X else 0)
            R.append(W)
        return R
    for c in("labio_alza.L","labio_alza.R","mandibula","boca_estrecha"):
        for o in BG:                                                     # parte de la clave sin correccion, para poder repetir
            k=o.data.shape_keys.key_blocks.get(c); v=o.get("push_"+c)
            if k and v:
                for i,d in enumerate(k.data): d.co.x-=v[3*i]; d.handle_left.x-=v[3*i+1]; d.handle_right.x-=v[3*i+2]
    vl.update(); b0=hueco()
    for c in("labio_alza.L","labio_alza.R","mandibula","boca_estrecha"):
        K[c].value=ini[c]+1; vl.update(); b1=hueco(); K[c].value=ini[c]; vl.update()
        for o,x,y in zip(BG,b0,b1):
            k=o.data.shape_keys.key_blocks.get(c)
            if not k: continue
            v=[min(.12,max(0,b-max(a,0))) for a,b in zip(x,y)]; m=[sum(v[3*i:3*i+3])/3 for i in range(len(v)//3)]; v=[.5*m[i//3]+.5*v[i] if False else max(v[i],m[i//3]) for i in range(len(v))]
            for i,d in enumerate(k.data): d.co.x+=v[3*i]; d.handle_left.x+=v[3*i+1]; d.handle_right.x+=v[3*i+2]
            o["push_"+c]=v; r+=1
    vl.update(); return r
def gafas(n):
    r=0
    for o in del_dueno(n):
        if pieza(o.name).startswith("glasses"):
            for m in o.modifiers:
                if m.type=="MIRROR" and m.mirror_object and m.mirror_object.name==n+"_root" and o.location.length<1e-5: m.mirror_object=None; r+=1      # refleja sobre su propio eje, que gira con la cabeza; la raiz no gira
                if m.type=="MIRROR" and m.use_mirror_merge: m.use_mirror_merge=False; r+=1      # soldaba vertices vecinos segun el giro
    return r
def parpados_finos(n):
    """el parpado pierde grosor hacia las sienes y hacia atras: al cerrar el ojo ya no asoma su borde por encima de la piel"""
    r=0; c_=ficha_(n); E_=c_.get("E",{})                           # la ficha manda: los gestos cambian el tamano del parpado despues
    for k in("up","low"):
        for L in "LR":
            o=bpy.data.objects.get(f"{n}_lid-{k}.{L}"); m=o and next((m for m in o.modifiers if m.type=="SOLIDIFY"),None)
            if not m: continue
            g=o.vertex_groups.get("grosor") or o.vertex_groups.new(name="grosor")
            for v in o.data.vertices:
                a=math.degrees(v.co.angle(Vector((1,0,0)))); t=min(1,max(0,(a-PARP_[0])/(PARP_[1]-PARP_[0]))); g.add([v.index],1-t*t*(3-2*t),"REPLACE")
            m.vertex_group="grosor"; j=bpy.data.objects[f"{n}_eye.{L}"]
            q_=E_.get("parpado",1) if k=="up" else c_.get("parpado_inf") or 1; q_=min(o.scale.x/j.scale.x,q_ or 1); ro=max(v.co.length for v in o.data.vertices); re=max(v.co.length for v in j.data.vertices); falta=(re*1.015/q_-ro)/m.thickness; m.thickness_vertex_group=min(1,max(.08,falta)); r+=1      # un parpado encogido (parpado, parpado_inf) queda dentro del ojo: el grosor tiene que taparlo hasta el rabillo
    return r
PARP_=(50,82)
def cuello_ropa(n):
    """el cuello dobla por encima de la ropa, y la ropa le deja sitio: al inclinarse ya no la atraviesa"""
    O=bpy.data.objects; K=O.get(n+"_neck"); T=O.get(n+"_shirt") or O.get(n+"_sweater")
    if not K or not T or not K.vertex_groups.get("torso"): return None
    q=np.array([(K.matrix_basis@v.co)[:] for v in K.data.vertices]); w=np.array([(T.matrix_basis@v.co)[:] for v in T.data.vertices]); zb=float(w[:,2].max()); r={}
    anc=lambda z:(lambda s:((s[:,0].min()+s[:,0].max())/2,(s[:,0].max()-s[:,0].min())/2,(s[:,1].max()-s[:,1].min())/2))(q[np.argsort(abs(q[:,2]-z))[:24]])
    an=w[w[:,2]>zb-.10]; cx,rx,ry=anc(zb-.05); ox=float(an[:,0].min()+an[:,0].max())/2; H=lambda c:float(np.hypot((an[:,0]-c)/rx,an[:,1]/ry).min())
    OB_=1.18; h0=H(cx); r["holgura"]=round(h0,2)
    if h0<OB_-.01 and T.name.endswith("_shirt") and not O.get(n+"_jacket"):                          # centra el borde de la prenda en el cuello y abre lo justo; mas abajo se funde con su forma
        I=T.matrix_basis.inverted(); dx=cx-ox; e=max(1,OB_/max(H(ox),.5))
        for v,p in zip(T.data.vertices,w):
            t=min(1,max(0,(p[2]-(zb-.40))/.30)); t=t*t*(3-2*t); f=1+(e-1)*t
            if t>0: v.co=I@Vector((ox+(p[0]-ox)*f+dx*t,p[1]*f,p[2]))
        T.data.update(); r["abre"]=[round(e,2),round(dx,3)]
    s_=lambda a,b,z:(lambda t:t*t*(3-2*t))(min(1,max(0,(z-a)/(b-a)))); g=K.vertex_groups; a=min(zb-.12,-1.5)
    for i,p in enumerate(q):
        h=s_(-1.35,-.85,p[2]); t=1-s_(a,a+.5,p[2])
        for k,x in(("head",h),("torso",t*(1-h)),("neck",(1-t)*(1-h))): g[k].add([i],x,"REPLACE")
    return r
def boca_honda(n,atras=.20):
    """los dientes encogidos quedan mas adentro: el fondo de la boca se retira y se ensancha (clave fija `boca_honda` de la cara) para que no los tape"""
    F=bpy.data.objects[n+"_face"]; me=F.data; K=me.shape_keys.key_blocks; pi={v for p in me.polygons if p.material_index==0 for v in p.vertices}; bo=[p for p in me.polygons if p.material_index]
    q=K.get("boca_honda") or F.shape_key_add(name="boca_honda",from_mix=False); q.value=1; B=K[0].data; an={v:0 for p in bo for v in p.vertices if v in pi}; fr=set(an); d=0
    while fr:                                                              # anillos desde el borde de los labios hacia dentro
        d+=1; fr={v for p in bo if any(x in fr for x in p.vertices) for v in p.vertices}-set(an); an.update({v:d for v in fr})
    m=max(an.values()); zc=sum(B[v].co.z for v in an)/len(an)
    for v,a in an.items():
        w=a/m; c=B[v].co; q.data[v].co=c+Vector((-atras*w*w,c.y*.45*min(1,2*w),(c.z-zc)*.9*min(1,2*w)))
    return m
RETRANCA_=-.03      # cuanto se hunden los dientes de una boca diminuta; negativo, hacia el labio (en 3/4 se veia media boca vacia). Mas de -.03: la encia atraviesa la barbilla
def boca_chica(n):
    """boca diminuta (boca_estrecha alta): los dientes y la lengua se encogen con ella para no salirse por los labios"""
    c=ficha_(n); e=c.get("E",{}).get("boca_estrecha",0)
    if e<.5: return None
    boca_honda(n)
    for q in("teeth-up","teeth-low","tongue"):
        o=bpy.data.objects.get(f"{n}_{q}")
        if not o: continue
        B=o.data.shape_keys.key_blocks[0].data if o.data.shape_keys else o.data.vertices; x=max(v.co.x for v in B); k=1-.42*min(1,e); y=1-(1-k)*{"teeth-up":1,"teeth-low":.45,"tongue":.3}[q]; o.scale=(k,y,1); o.location=(x*(1-k)-RETRANCA_,0,-.07*min(1,e) if q=="tongue" else 0)      # la lengua, por debajo de la linea de la boca: en reposo no se ve
    return k
def labio_perfil(n):
    """de perfil el labio de arriba salia en cuna: canto mas redondo y menos vuelo, salvo que la ficha diga otra cosa"""
    K=bpy.data.objects[n+"_face"].data.shape_keys.key_blocks; E=ficha_(n).get("E",{}); r={}
    if not bpy.data.objects.get(n+"_lip-up") or not ficha_(n): return None
    for k,x in(("l_arista",-1.2),("l_volumen",-.5)):
        if k in K and k not in E: K[k].value=x; r[k]=x
    return r
def parpado_liso(n):
    """malla del parpado al doble de fina y sobre la esfera exacta: con la de serie el borde contra la piel salia ondulado hacia la sien"""
    r=0
    for me in {bpy.data.objects[f"{n}_lid-{k}.{L}"].data for k in("up","low") for L in "LR"}:
        if len(me.vertices)>600: continue
        R=max(v.co.length for v in me.vertices); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True)
        for v in bm.verts:
            if v.co.length>R*.5: v.co=v.co.normalized()*R
        for f in bm.faces: f.smooth=True
        bm.to_mesh(me); bm.free(); me.update(); r+=1
    return r
SESGO_=(-2,2.5,0,-3.5,-3.5); FINO_=.1                                       # grados que la pestana queda por encima (+) o por debajo (-) del borde de la piel, del lagrimal a la sien; cuanto adelgaza
def pestana_abierta(n):
    """ojo muy abierto: el parpado se mete bajo la piel y la pestana se queda en el borde, con la curva real de la cuenca de este personaje.
    La pestana gira hacia atras lo que el parpado sigue de largo (giro exacto, no una clave en linea recta: se separaba del ojo) y la clave `abre` la acomoda al borde. Sin pestana (p_alto -1) no se sujeta: se esconde con el parpado"""
    O=bpy.data.objects; F=O[n+"_face"]; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=F.evaluated_get(dg); m=e.to_mesh(); W=F.matrix_world; bv=BVHTree.FromPolygons([W@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); r={}
    for c in("up","low"):
        for L,s in(("L",1),("R",-1)):
            o=O.get(f"{n}_lash-{c}.{L}"); sk=o and o.data.shape_keys
            if not sk or "abre" not in sk.key_blocks: continue
            lid=o.parent; eye=O[f"{n}_eye.{L}"]; sg=1 if c=="up" else -1; K=sk.key_blocks; k=K["abre"]; h="p_alto_sup" if c=="up" else "p_alto_inf"
            for q in("rotation_euler","scale"): o.driver_remove(q)
            k.driver_remove("value"); k.value=0
            for d in sk.animation_data.drivers:
                if d.data_path=='key_blocks["alto"].value':
                    d.driver.expression="h"
                    for v in [v for v in d.driver.variables if v.name!="h"]: d.driver.variables.remove(v)
            o.rotation_mode="ZYX"; o.rotation_euler=(0,0,0); o.scale=(1,1,1); bpy.context.view_layer.update()
            M=lid.matrix_world.copy(); C=M.translation; E=M.to_3x3().normalized()@Euler((lid.rotation_euler.x,lid.rotation_euler.y,0)).to_matrix().inverted(); esc=M.to_scale().x
            def borde(f):                                          # elevacion a la que la piel tapa el ojo, en grados
                a=math.radians(f)
                for g in range(8,86):
                    b=math.radians(g)
                    d=(E@Vector((math.cos(a)*math.cos(b),math.sin(a)*s,sg*math.cos(a)*math.sin(b)))).normalized()
                    if bv.ray_cast(C+d*.225*esc,d,.35*esc)[0] is not None: return g      # desde la superficie del ojo: el fondo de la cuenca pasa por su centro
                return 85
            FF=[x/2 for x in range(-140,161,5)]; B_=[borde(f) for f in FF]; c0=FF.index(5)      # fuera de la abertura no hay borde que medir: sigue la caida del ultimo bueno
            for q in(range(c0,len(B_)),range(c0,-1,-1)):
                a_=None
                for i in q:
                    if a_ is not None and (B_[i]<=20 or B_[i]>=85 or abs(B_[i]-a_)>12): B_[i]=a_-1
                    a_=B_[i]
            for _ in range(2): B_=[(B_[max(0,i-1)]+2*B_[i]+B_[min(len(B_)-1,i+1)])/4 for i in range(len(B_))]
            lim=math.radians(sorted(b for f,b in zip(FF,B_) if -35<=f<=45)[16])-.02; P0=K[0].data; fino=-min(FINO_,max(0,.9+K["alto"].value)) if c=="up" else 0; ac=[(q,q.value) for q in K[1:] if q!=k and abs(q.value)>1e-6]
            V_=[]; T_=[]; A_=[]
            for i,x in enumerate(P0):
                v=x.co.copy()
                for q,w in ac: v+=(q.data[i].co-x.co)*w
                V_.append(v); v=v+(K["alto"].data[i].co-x.co)*fino                  # abierta del todo, la de arriba adelgaza: si no, se veria su cara de abajo como una banda negra
                f=math.degrees(math.atan2(v.y*s,max(1e-4,v.x))); d=math.radians(float(np.interp(f,FF,B_))+float(np.interp(f,(-60,-38,-15,10,45),SESGO_)))-lim; d=max(-.30,min(.30,d)); A_.append(f); T_.append(Matrix.Rotation(-sg*d,3,"Y")@v)
            E1=E@Matrix.Rotation(-sg*lim,3,"Y"); al=[]                    # hacia la sien la piel sobresale: la pestana se apoya encima en vez de hundirse
            for m_ in range(15):
                z=0
                for i in range(10*m_+5,10*m_+9):
                    d=(E1@T_[i]).normalized(); h_=bv.ray_cast(C+d*.225*esc,d,.35*esc)
                    if h_[0] is not None: z=max(z,.225+h_[3]/esc+.004-T_[i].length)
                al.append(min(.07,z)*min(1,max(0,(m_-1)/6)))
            al=[max(al[max(0,i-1):i+2]) for i in range(15)]; al=[(al[max(0,i-1)]+2*al[i]+al[min(14,i+1)])/4 for i in range(15)]; fa=[sum(A_[10*m_+1:10*m_+9])/8 for m_ in range(15)]
            for i,x in enumerate(P0):
                if i<150: z=0 if i%10 in(0,9) else al[i//10]
                else: z=float(np.interp(A_[i],fa,al))
                k.data[i].co=x.co+(T_[i]+T_[i].normalized()*z-V_[i])
            def pon(d,ex):
                D=d.driver; D.type="SCRIPTED"
                while D.variables: D.variables.remove(D.variables[0])
                for nm,i_,ty,pa in(("r",lid,"OBJECT","rotation_euler[1]"),("x",lid,"OBJECT","rotation_euler[0]"),("h",F.data.shape_keys,"KEY",f'key_blocks["{h}"].value'),("e",eye,"OBJECT","scale[0]"),("p",lid,"OBJECT","scale[0]")):
                    if re.search(rf"\b{nm}\b",ex): v=D.variables.new(); v.name=nm; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type=ty; t.id=i_; t.data_path=pa
                D.expression=ex
            a="-r" if c=="up" else "r"; w=f"(h>-.97)*smoothstep({lim-.12:.4f},{lim:.4f},{a})"
            k.driver_remove("value"); k.slider_min,k.slider_max=0,1; pon(k.driver_add("value"),w)
            pon(o.driver_add("rotation_euler",0),f"-x*{w}"); pon(o.driver_add("rotation_euler",1),f"{sg}*(h>-.97)*max(0,{a}-{lim:.4f})")
            q=lid.scale.x/eye.scale.x
            for j_ in range(3): pon(o.driver_add("scale",j_),f"1+{w}*(e*{q:.5f}/p-1)")
            r[f"{c}.{L}"]=round(math.degrees(lim),1)
    return r
def cejas_suaves(n):
    """cada gesto dobla la ceja en arco (parabola por sus tres puntos) y no en codo: los tiradores que venian de fabrica dejaban rectos los extremos y todo el doblez caia en el punto central.
    El reposo no cambia: lo que se mueve un tirador en la pose neutra se descuenta de todas las claves. Se puede repetir"""
    r={}
    for L in "LR":
        o=bpy.data.objects.get(f"{n}_brow.{L}"); sk=o and o.data.shape_keys
        if not sk: continue
        K=sk.key_blocks; B=K[0].data
        if len(B)!=3: continue
        P=[b.co.copy() for b in B]; h1,h2=(P[1]-P[0]).length,(P[2]-P[1]).length; BH=[(b.handle_left.copy(),b.handle_right.copy()) for b in B]; Q=[[Vector(),Vector()] for _ in B]; m_=0
        for k in K[1:]:
            d=[q.co-p for q,p in zip(k.data,P)]; s1,s2=(d[1]-d[0])/h1,(d[2]-d[1])/h2; t1=(s1*h2+s2*h1)/(h1+h2); t0,t2=s1*2-t1,s2*2-t1
            H=[(d[0]-t0*h1/3,d[0]+t0*h1/3),(d[1]-t1*h1/3,d[1]+t1*h2/3),(d[2]-t2*h2/3,d[2]+t2*h2/3)]
            for i,q in enumerate(k.data):
                for j,(a,c) in enumerate(zip((q.handle_left,q.handle_right),H[i])): x=BH[i][j]+c-a; Q[i][j]+=x*k.value; m_=max(m_,x.length)
                q.handle_left=BH[i][0]+H[i][0]; q.handle_right=BH[i][1]+H[i][1]
        for k in K:
            for i,q in enumerate(k.data): q.handle_left=q.handle_left-Q[i][0]; q.handle_right=q.handle_right-Q[i][1]
        for p_,q in zip(o.data.splines[0].bezier_points,B): p_.handle_left=q.handle_left; p_.handle_right=q.handle_right
        r[L]=round(m_,3)
    bpy.context.view_layer.update(); return r
def cejas_pegadas(n):
    """al subir, la ceja sigue la curva de la frente en vez de separarse: clave automatica `asienta`, medida sobre la piel de cada personaje"""
    O=bpy.data.objects; F=O[n+"_face"]; FK=F.data.shape_keys.key_blocks; vl=bpy.context.view_layer; r={}; G=dict(int=1.6,ext=1.1,arco=.7)
    CF=[k for k in FK if k.name.split(".")[0] in("ceja","ceno")]; fi={k:k.value for k in CF}
    for L in "LR":
        o=O.get(f"{n}_brow.{L}"); sk=o and o.data.shape_keys
        if not sk: continue
        K=sk.key_blocks; k=K.get("asienta")
        if k: k.driver_remove("value"); o.shape_key_remove(k)
        ini={q:q.value for q in K if q.name in("int","ext","arco","ceno")}; lim={q:(q.slider_min,q.slider_max) for q in ini}; fr={}; B=K[0].data
        for q in ini: q.slider_min,q.slider_max=-3,3
        def mide(s):
            for q in ini: q.value=G.get(q.name,0)*s
            for c in CF: c.value=s*(0 if c.name.startswith("ceno") else .4*sum(G.values()))
            vl.update(); T=_arbol([F]); M=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world; R=M.to_3x3(); u=M.to_scale().x; S=[]
            act=[q for q in K if q!=K[0]]
            for i,b in enumerate(B):
                c=b.co.copy()
                for q in act: c+=(q.data[i].co-b.co)*q.value
                w=M@c; a,nn,_,d=T.find_nearest(w); S.append(((w-a).dot(nn)/u,(R.inverted()@nn).normalized()))
            return S
        a,b=mide(0),mide(1); k=o.shape_key_add(name="asienta",from_mix=False); k.slider_min,k.slider_max=0,3; X=[]
        for i,x in enumerate(B):
            e=max(0,b[i][0]-a[i][0]); d=-b[i][1]*e; X.append(round(e,3)); y=k.data[i]; y.co=x.co+d; y.handle_left=x.handle_left+d; y.handle_right=x.handle_right+d
        for q,v in ini.items(): q.value=v; q.slider_min,q.slider_max=lim[q]
        for c,v in fi.items(): c.value=v
        d=k.driver_add("value").driver; d.type="SCRIPTED"
        for a_,c in(("i","int"),("e","ext"),("a","arco")): v=d.variables.new(); v.name=a_; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=sk; t.data_path=f'key_blocks["{c}"].value'
        d.expression="max(0,(i+e+a)/3.4)**1.5"; r[L]=X
    vl.update(); return r
def ojeras(n,hol=0,rr=.86):
    """piel lisa del parpado de abajo a la mejilla (clave `o_suave` de la cara): sin el caballete que hacia de bolsa y echaba anos. Ficha `ojeras`: 0 lisa, 1 como la matriz; de serie 1 solo si la ficha pide bolsas (o_bolsa>0)"""
    c=ficha_(n); O=bpy.data.objects; F=O[n+"_face"]; K=F.data.shape_keys.key_blocks; k=K.get("o_suave")
    if n=="base" or c.get("poses"): c=dict(ojeras=1)                     # la matriz y el banco de poses llevan solo la esquina: las bolsas siguen siendo un rasgo
    oj=c.get("ojeras",1 if c.get("E",{}).get("o_bolsa",0)>0 else 0)
    SG=[o for o in del_dueno(n) if (pieza(o.name).startswith(("line-","moustache","beard")) or o.get("sigue_piel")) and o.data.shape_keys]
    for o in [F,*SG]:
        q=o.data.shape_keys.key_blocks.get("o_suave")
        if q: q.driver_remove("value"); o.shape_key_remove(q)
    ca=c.get("canto",1)                                                   # esquina de fuera sin el cordon redondo de la cuenca; independiente de las bolsas
    if oj>=1 and not ca: return None
    K=F.data.shape_keys.key_blocks; B=[q.co.copy() for q in K[0].data]; G=[2*b-q.co for b,q in zip(B,K["o_relleno"].data)]; V=[b.copy() for b in B]; val={q.name:q.value for q in K[1:] if q.name.startswith(("o_","r_")) and abs(q.value)>1e-5}
    for m,x in val.items():
        for i,p in enumerate(K[m].data): V[i]+=(p.co-B[i])*x
    O0=Vector((.265,.31,-.185)); AD={}; ET={int(i):t[0] for i,t in json.loads(O["base_face"]["etiquetas"]).items()}
    for e in F.data.edges: a,b=e.vertices; AD.setdefault(a,set()).add(b); AD.setdefault(b,set()).add(a)
    A=[{i for i,v in enumerate(G) if v.y>0 and v.x>0 and math.hypot(v.y-O0.y,v.z-O0.z)<.07}]; vis=set(A[0])          # anillos alrededor del ojo, como en matriz/cuencas.py
    for _ in range(5): x={j for i in A[-1] for j in AD[i]}-vis; vis|=x; A.append(x)
    ang=lambda i:math.degrees(math.atan2(G[i].z-O0.z,G[i].y-O0.y))%360; s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
    fu=lambda i:(lambda a:s_(-35,-8,a)*(1-s_(42,78,a)))((ang(i)+180)%360-180)      # esquina de fuera: sin el cordon redondo de la cuenca
    peso=lambda i:max((1-oj)*s_(172,205,ang(i))*(1-s_(325,352,ang(i))),ca*fu(i))
    lib=sorted(i for r in(3,4,5) for i in A[r] if i not in ET and G[i].y>.06 and peso(i)>0); C=O[n+"_eye.L"].location; R=.254*max(O[n+"_lid-low.L"].scale.x,O[n+"_lid-up.L"].scale.x if ca else 0); Q={}
    for i in A[2]: d=V[i]-C; l=d.length; Q[i]=C+d*(1+(max(rr,(R+.012)/l)-1)*peso(i)) if l>R+.012 else V[i]
    ban=sorted({k_ for i in lib for j in AD[i] for k_ in AD[j]|{j}}|set(lib)); pos={i:m for m,i in enumerate(ban)}; fil=sorted({j for i in lib for j in AD[i]}|set(lib)); fil=[i for i in fil if AD[i]<=set(ban)]; L=np.zeros((len(fil),len(ban)))
    for m,i in enumerate(fil):
        L[m,pos[i]]=-1
        for j in AD[i]: L[m,pos[j]]=1/len(AD[i])
    cl=[pos[i] for i in lib]; cf=[m for m in range(len(ban)) if m not in set(cl)]; X=np.array([Q.get(i,V[i]) for i in ban]); S=np.linalg.lstsq(L[:,cl],-L[:,cf]@X[cf],rcond=None)[0]
    for i,x in zip(lib,S):
        p=V[i].lerp(Vector(x),peso(i)); d=p-C; m=R+.018+hol
        if i in A[3] and d.length<m: p=C+d*(m/d.length)                    # la piel pasa por encima del parpado
        Q[i]=p
    k=F.shape_key_add(name="o_suave",from_mix=False); k.slider_min,k.slider_max=0,1.5; DE=[Vector() for _ in B]
    for i,p in Q.items(): d=p-V[i]; j=min(range(len(B)),key=lambda j:(G[j]-Vector((G[i].x,-G[i].y,G[i].z))).length); DE[i]=d; DE[j]=Vector((d.x,-d.y,d.z))
    for i,d in enumerate(DE): k.data[i].co=B[i]+d
    k.value=1; PO=[tuple(p.vertices) for p in F.data.polygons]; T=BVHTree.FromPolygons(V,PO)
    def de(p):
        q,_,f,_=T.find_nearest(p); vs=PO[f]; w=poly_3d_calc([V[j] for j in vs],q); return sum((DE[j]*x for j,x in zip(vs,w)),Vector())
    for o in SG:                                                          # lunares, pecas y arrugas acompanan a la piel
        KO=o.data.shape_keys.key_blocks; cu=o.type=="CURVE"; H=("co","handle_left","handle_right") if cu else ("co",); P_=[[getattr(x,a)+sum(((getattr(KO[m].data[i],a)-getattr(x,a))*v for m,v in val.items() if m in KO),Vector()) for a in H] for i,x in enumerate(KO[0].data)]; at=None if cu else o.data.attributes.get("disco")
        if at:
            g={}; [g.setdefault(at.data[i].value,[]).append(p[0]) for i,p in enumerate(P_)]; g={a:de(sum(x,Vector())/len(x)) for a,x in g.items()}; D=[[g[at.data[i].value]] for i in range(len(P_))]
        else: D=[[de(x) for x in p] for p in P_]
        if max(x.length for p in D for x in p)<.002: continue
        q=o.shape_key_add(name="o_suave",from_mix=False)
        for i,p in enumerate(D):
            for a,x in zip(H,p): setattr(q.data[i],a,getattr(KO[0].data[i],a)+x)
        q.slider_min,q.slider_max=-2,2; d=q.driver_add("value").driver; d.type="AVERAGE"; v=d.variables.new(); v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path='key_blocks["o_suave"].value'
    bpy.context.view_layer.update(); return round(max(d.length for d in DE),3)
def boca_mate():
    """interior de la boca mate: pulido, reflejaba manchas grises a los lados"""
    for m in bpy.data.materials:
        if m.name.endswith("_mouth"): m.roughness=.95; m.specular_intensity=.05
        if m.name.endswith("_mouth") and m.node_tree:
            b=next((x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"),None)
            if b: b.inputs["Roughness"].default_value=.95; b.inputs["Specular IOR Level"].default_value=.1
    return True
def limites(n): return dict(ojeras=ojeras(n),encias=encias(n),comisuras=comisuras(n),cejas=tope_cejas(n),bigote=bigote(n),gafas=gafas(n),liso=parpado_liso(n),parpados=parpados_finos(n),cuello=cuello_ropa(n),boca=boca_chica(n),labio=labio_perfil(n),pestana=pestana_abierta(n),pegadas=cejas_pegadas(n),suaves=cejas_suaves(n),mate=boca_mate())
