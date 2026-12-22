# Dientes y lengua: piezas sueltas dentro de la boca, vinculadas a la cara (mismo nombre de clave). Arriba van con el craneo; abajo y la lengua, con la mandibula
KD=F.data.shape_keys.key_blocks; _ID={(t[0],t[1]):int(i) for i,t in json.loads(F["etiquetas"]).items()}; _Y=[0,.047,.093,.132,.158,.167]
def _md(n,c): m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
MDI=[_md("base_teeth",(.90,.87,.79)),_md("base_gum",(.52,.17,.17)),_md("base_tongue",(.62,.20,.20))]
def _dl(q,k,s): i=_ID.get((f"m5_{k}",s),_ID.get((f"m5_{k}",-s))); j=_ID.get((f"m6_{k}",s),_ID.get((f"m6_{k}",-s))); return ((q.data[i].co-KD[0].data[i].co)+(q.data[j].co-KD[0].data[j].co))/2
def _sigue(q,p,abajo):                                                    # lo que se mueve la boca a esa altura de |y|
    n=q.name; s=1 if p.y>=0 else -1; y=min(abs(p.y),.1669); i=next(i for i in range(5) if y<=_Y[i+1]); t=(y-_Y[i])/(_Y[i+1]-_Y[i]); z=lambda k:10-k if abajo else k
    L=1 if n.endswith(".L") else -1
    if n.startswith("mandibula"): return _dl(q,10,1) if abajo else Vector()          # rigido: los dientes no se doblan
    if n.startswith(("labio","l_","b_labio","b_linea","b_sellada","r_labios","o_","n_","r_nariz","c")) and not n.startswith("comisura"): return Vector()
    if n.startswith("abertura"): g=min(1,max(0,(p.y*L+.2)/.4)); g=g*g*(3-2*g); return Vector((0,p.y*(.04 if abajo else .20)*g*(p.y*L>0),(-.016 if abajo else .045)*g))      # la arcada se ensancha y acompana al labio: ni encia de mas ni huecos a los lados
    d=_dl(q,z(i),s).lerp(_dl(q,z(i+1),s),t); return d*(.25 if n.startswith("comisura") else (.55 if abajo else .12) if n=="boca_lado" else 1)
def _pieza(nombre,V,C,mats,mi,niv,claves):
    old=bpy.data.objects.get(nombre)
    if old: d=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(d)
    bm=bmesh.new(); vs=[bm.verts.new(p) for p in V]; fs=[bm.faces.new([vs[i] for i in c]) for c in C]
    for f,m in zip(fs,mi): f.material_index=m; f.smooth=True
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; me.use_mirror_y=True
    o=bpy.data.objects.new(nombre,me); F.users_collection[0].objects.link(o); o.matrix_world=F.matrix_world.copy()
    q=o.modifiers.new(F.modifiers[0].name,"SUBSURF"); q.levels=q.render_levels=niv; o.shape_key_add(name="Basis",from_mix=False)
    for n,D in claves(V):
        if max(x.length for x in D)<5e-4: continue
        k=o.shape_key_add(name=n,from_mix=False); k.value=0
        for i,x in enumerate(D): k.data[i].co=V[i]+x
    acopla(F,o); return o
def arcada(nombre,arriba):
    B=[0,.054,.100,.139,.172,.201,.228] if arriba else [0,.036,.073,.110,.145,.174]; e=.007; st=[]
    for a,b in zip(B,B[1:]): st+=[(a,1),(a+e,0),(b-e,0)]
    st.append((B[-1],1)); st=[(-y,g) for y,g in st[:0:-1]]+st; s=-1 if arriba else 1; x0=.556 if arriba else .524
    def fila(alto=0):
        G=[]
        for y,g in st:
            x=x0-1.86*y*y; nx=Vector((1,3.72*y,0)).normalized(); gr=.030-.35*y*y
            if arriba: za,ze,zf=-.835,-.884,-.958+.55*y*y-.020*alto
            else: za,ze,zf=-.990,-.946,-.902-.30*y*y+.016*alto
            zf-=s*.007*g; ze+=-s*(-.006)*g if arriba else -.006*g       # surco entre dientes y papila de la encia
            P=lambda d,z:Vector((x,y,z))+nx*d
            G.append([P(-gr,za),P(.004,za),P(.005,ze-s*.010),P(0-.005*g,ze),P(.003-.006*g,(ze+zf)/2),P(-.001-.005*g,zf),P(-gr*.6,zf),P(-gr,(ze+zf)/2)])
        return G
    G=fila(); n=8; V=[p for f in G for p in f]; C=[];mi=[]
    for j in range(len(st)-1):
        for q in range(n): C.append((j*n+q,j*n+(q+1)%n,(j+1)*n+(q+1)%n,(j+1)*n+q)); mi.append(1 if q in(0,1,2) else 0)
    for j in (0,len(st)-1): C+=[(j*n,j*n+1,j*n+2,j*n+7),(j*n+2,j*n+3,j*n+4,j*n+7),(j*n+4,j*n+5,j*n+6,j*n+7)]; mi+=[1,0,0]
    def claves(V):
        for q in KD[1:]:
            if q.name=="d_alto": yield q.name,[b-a for a,b in zip(V,(p for f in fila(1) for p in f))]
            elif q.name=="d_dentro": yield q.name,[Vector((-.03,0,.068 if arriba else -.045)) for p in V]      # los esconde con la boca cerrada
            else: yield q.name,[_sigue(q,p,not arriba) for p in V]
    return _pieza(nombre,V,C,MDI[:2],mi,1,claves)
def lengua():
    """masa entera, de la garganta a los dientes de abajo: en reposo la tapa el fondo de la boca; al abrir se queda apoyada en el suelo"""
    # (x, medio ancho, alto por arriba, alto por abajo, z): de la raiz a la punta
    ES=[(.02,.045,.022,.07,-.900),(.09,.092,.066,.10,-.892),(.18,.130,.088,.12,-.887),(.28,.142,.080,.12,-.888),(.36,.128,.058,.10,-.893),(.42,.100,.036,.07,-.899),(.458,.062,.024,.04,-.905),(.474,.028,.012,.018,-.908)]; n=12; V=[];T=[]
    for x,w,a_,b_,zc in ES:
        for k in range(n):
            a=2*math.pi*(k+.5)/n; c,s=math.cos(a),math.sin(a); y=math.copysign(abs(c),c)*w; z=s*(a_ if s>0 else b_)
            if s>0: z-=.016*math.exp(-(y/(w*.30))**2)*(w/.15)*min(1,max(0,(x-.15)/.15))                # surco del centro
            V.append(Vector((x-.012*abs(c)**3*(x>.4),y,zc+z))); T.append((x-.02)/.454)
    m=len(ES); C=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(m-1) for k in range(n)]
    for j in(0,m-1):                                                      # tapas de quads: de lado a lado
        C+=[(j*n+(n-1-q),j*n+q,j*n+q+1,j*n+(n-2-q)) for q in range(n//2-1)]
    ss_=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
    def claves(V):
        for q in KD[1:]:
            L=1 if q.name.endswith(".L") else -1; me_=lambda p:ss_(-.12,.12,p.y*L)
            if q.name=="lengua_fuera": yield q.name,[Vector((.34*t**2.2,-p.y*.15*t,.055*ss_(.45,.8,t)-.065*ss_(.8,1,t))) for p,t in zip(V,T)]
            elif q.name=="lengua_arriba": yield q.name,[Vector((-.02*ss_(.5,1,t),-p.y*.10*ss_(.5,1,t),.11*ss_(.45,.95,t))) for p,t in zip(V,T)]
            elif q.name.startswith("mandibula"): s_=1 if q.name=="mandibula" else -.38; yield q.name,[Vector((-.03*t,0,-.24*(.50+.47*ss_(0,.95,t))))*s_ for t in T]      # gira con la mandibula desde la raiz
            elif q.name.startswith("abertura"): yield q.name,[Vector((0,p.y*.09*me_(p),-.040*t*me_(p))) for p,t in zip(V,T)]
            elif q.name=="d_dentro": yield q.name,[Vector((-.03,0,-.05)) for p in V]
            elif q.name.startswith("comisura"): continue
            elif q.name=="boca_lado": yield q.name,[_sigue(q,Vector((0,p.y*.8,0)),True)*t for p,t in zip(V,T)]
            else: yield q.name,[_sigue(q,Vector((0,p.y*.8,0)),True) for p in V]
    return _pieza("base_tongue",V,C,MDI[2:],[0]*len(C),2,claves)
BOCA=[arcada("base_teeth-up",True),arcada("base_teeth-low",False),lengua()]; bpy.context.view_layer.update()
