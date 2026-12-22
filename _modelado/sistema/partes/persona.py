# Una persona: cara + rasgos + arrugas + barba + gafas + pelo, segun su ficha
def srgb(*c): return tuple((x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
BASE=dict(globals())
for r_ in ("partes/acople.py","partes/vinculos.py","partes/seguir.py","partes/poses.py","partes/piezas.py","partes/herencia.py"): exec(codigo(r_))

# ---------- peinados (reutilizan el sistema de mechones)
PUNTA=[((0,.80),(-.1,.75),(.12,.90)),((.38,1),(.24,1),(.62,1)),((1,.03),(.86,.55),(1.1,-.1))]
ROMO=[((0,.80),(-.1,.75),(.12,.90)),((.45,1),(.28,1),(.7,1)),((1,.50),(.95,.84),(1.1,.2))]
BOLA=[((0,.75),(-.1,.6),(.15,.95)),((.5,1.05),(.3,1.08),(.75,1.0)),((1,.015),(1.0,.62),(1.0,0))]
TUBO=[((0,1),(-.1,1),(.2,1)),((.5,1),(.3,1),(.8,1)),((1,.45),(.98,.95),(1.05,0))]
L0=[(0,42),(45,42),(68,32),(90,17),(112,5),(140,-32),(180,-40)]
def p_tupe(P,k=1,e=22,g=.16,atras=.40):
    s=P("tupe",(.40,g),PUNTA,[(0,e+20),(45,e+20),(68,32),(90,17),(112,5),(140,-32),(180,-40)],curva=-.06)
    q=lambda a:[(.12,.34*k*a),(.02,.78*k*a),(-atras,.98*k*a)]
    s.m("quiff-01",(5,e),None,q(1.08),[1,1.2,1.15,1]); s.m("quiff-02",(33,e-1),None,q(1),[1,1.1,1,1]); s.m("quiff-03",(-30,e-1),None,q(.92),[1,1.1,1,1])
    s.m("temple",(55,e-2),None,q(.80),[.95,1.1,1,1],esp=True)
    s.m("top-01",(0,60),(180,60),[(.16,.02)],[1,1.35,1.3,1],lift=.15)
    s.m("side-01",(64,26),(148,30),[(.14,.03)],[.95,1.1,1.05,1],lift=.12,esp=True); s.m("side-02",(70,13),(146,2),[(.14,-.03)],[.8,.9,.85,1],lift=.09,esp=True,hund=-.12)
    s.m("back-01",(180,52),(180,-20),[(.08,-.26)],[1,1.2,1.1,1],lift=.12,hund=-.02); s.m("back-02",(140,34),(138,-16),[(.08,-.24)],[1,1.05,1],lift=.09,hund=-.02,esp=True); return s
def p_afro(P,r=.36):
    s=P("afro",(.27,.27),BOLA,[(0,36),(45,34),(68,26),(90,14),(112,2),(140,-28),(180,-34)]); R=random.Random(4); n=0
    filas=[(74,(0,90,180),1.15),(48,(0,38,76,112,146,180),1.1),(31,(0,30,58),.95),(24,(84,112,146,180),1.05),(16,(74,),.8),(2,(116,146,180),1.0),(-20,(138,180),.9)]
    for e,fs,q in filas:
        for f in fs:
            n+=1; l=r*q*(1+R.uniform(-.08,.08)); a=math.radians(e); x,z=math.cos(a)*l,math.sin(a)*l
            s.m(f"curl-{n:02d}",(f,e),None,[(x*.55,z*.55),(x,z)],q*(1+R.uniform(-.06,.06)),hund=-.05,esp=0<f<180)
    return s
def p_locs(P):
    s=P("locs",(.095,.095),TUBO,[(0,38),(45,36),(68,28),(90,15),(112,3),(140,-28),(180,-34)],cap=.07); R=random.Random(9); n=0
    def q(r,f,l,o=.10):
        nonlocal n; n+=1; l*=1+R.uniform(-.08,.08); s.m(f"loc-{n:02d}",r,f,[(o,-.30*l),(o*.9,-.68*l),(o*.6,-l)],1,lift=.10+.03*(n%2),hund=-.05,esp=True)
    for p0,p1,e1,l in ((8,44,27,.62),(16,58,22,.78),(30,71,17,.9),(50,84,14,1.0),(70,97,13,1.0),(92,110,10,1.05),(112,123,8,1.1),(132,137,6,1.1),(152,151,5,1.1),(171,166,4,1.1)): q((p0,66),(p1,e1),l,.20 if 78<p1<112 else .13)
    for p,e0,e1,l in ((101,42,-2,.75),(118,40,-6,.85),(134,38,-8,.9),(150,36,-10,.9),(170,36,-10,.9)): q((p,e0),(p,e1),l,.07 if p>110 else .2)
    for p,e0 in ((5,33),(16,32),(27,31),(39,29)): n+=1; s.m(f"loc-{n:02d}",(p,e0),(178-p*.9,44),[(.10,-.30),(.08,-.75-.004*p)],1.05,lift=.15,hund=-.05,esp=True,emer=12)
    return s
LARGA_={0:(-.15,-.10,0),2:(-.10,-.02,0),3:(-.04,.06,0)}
def p_larga(P,l=1.9):
    s=P("larga",(.46,.12),ROMO,[(0,50),(45,42),(68,32),(90,15),(112,5),(140,-30),(180,-38)],curva=-.13)
    s.m("back-01",(180,74),(180,8),[(.10,-.40),(.10,-l*.6),(.02,-l)],[1,1.25,1.25,1.25,1.2,1],lift=.13)
    s.m("back-02",(150,78),(138,8),[(.12,-.40),(.14,-l*.6),(.04,-l*.98)],[.8,.95,1.25,1.25,1.2,1],lift=(.08,.12),esp=True)
    s.m("side-01",(95,80),(100,14),[(.17,-.30),(.22,-l*.5),(.10,-l*.95)],[.7,.85,1.2,1.25,1.2,1],lift=(.05,.16),esp=True)
    o=s.m("front-01",(3,52),(66,24),[(.16,-.28),(.24,-.75),(.12,-l*.85)],[.5,.72,.7,.62,.75,.95],lift=(.10,.15),hund=-.10,esp=True,emer=12)
    for i,d in LARGA_.items(): o.data.splines[0].bezier_points[i].co+=Vector(d)      # en la sien gira mucho: mas estrecho y con la curva abierta, o se pliega y deja una costura junto a la ceja
    s.m("front-02",(2,70),(88,26),[(.16,-.25),(.24,-.7),(.12,-l*.9)],[.8,1,1.1,1.1,1,1],lift=(.10,.17),esp=True); return s
def converge(s,B,esp_todo=False):
    h=dict(hund=-.10,emer=13)
    s.m("front-01",(0,25),(178,B+8),[(-.02,-.02)],1.1,lift=(.07,.15),**h); s.m("front-02",(27,24),(174,B+7),[(-.02,-.02)],1.05,lift=(.055,.135),esp=True,**h)
    for i,(p,e) in enumerate(((52,20),(76,12),(101,1),(136,-24))): s.m(f"side-{i+1:02d}",(p,e),(170,B+4-i*2),[(-.02,0)],1.05,lift=(.07,.15) if i%2==0 else (.055,.135),esp=True,**h)
    s.m("nape-01",(180,-38),(180,B-6),[(-.02,0)],1.25,lift=(.07,.15),**h)
LC=[(0,46),(45,44),(68,34),(90,23),(112,12),(140,-16),(180,-24)]
def p_mono(P):
    s=P("mono",(.31,.10),[((0,.95),(-.1,.9),(.12,1)),((.35,1),(.22,1),(.6,1)),((1,.2),(.88,.5),(1.1,-.1))],LC,curva=-.07,cap=.06); converge(s,48)
    d=s.dire(180,50); c=s.sup(d,.30)                # mono: un rollo de tres gajos
    for i in range(3):
        a=math.radians(120*i+20); cu=bpy.data.curves.new(f"{s.p}-bun-{i+1}","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.17; cu.bevel_resolution=5; cu.use_fill_caps=True; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(3); sp.use_smooth=True
        for j,b in enumerate(sp.bezier_points): t=a+j*.75; b.co=(math.cos(t)*.20,math.sin(t)*.20,.05+.05*math.sin(j)); b.radius=(.6,1.15,1.1,.5)[j]; b.handle_left_type=b.handle_right_type="AUTO"
        cu.materials.append(s.mat); o=bpy.data.objects.new(cu.name,cu); s.col.objects.link(o); o.parent=s.emp; o.matrix_basis=Matrix.Translation(c)@d.to_track_quat("Z","Y").to_matrix().to_4x4()
    return s
def p_coletas(P,goma=(.75,.12,.2)):
    s=P("coletas",(.36,.11),ROMO,LC,curva=-.08,cap=.06); B=(112,24); h=dict(esp=True,lift=(.07,.13),hund=-.08)
    for i,(r,w) in enumerate((((6,70),1.1),((40,34),1.25),((63,23),1.35),((88,8),1.1),((128,-18),1.1),((172,-30),1.2),((172,12),1.2),((172,52),1.2))): s.m(f"base-{i+1:02d}",r,B,[(.02,0)],w,**h)
    s.m("fringe-01",(0,72),(2,33),[(.15,-.24),(.16,-.50)],[1,1.1,1,.95],lift=.17); s.m("fringe-02",(24,68),(32,31),[(.15,-.24),(.15,-.48)],[1,1,1,.9],lift=.15,esp=True)
    s.m("pigtail",B,None,[(.30,.12),(.50,-.22),(.42,-.95)],[.55,1,1.35,1],hund=0,esp=True)
    cu=bpy.data.curves.new(s.p+"-tie","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.075; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(3); sp.use_cyclic_u=True
    for b,(x,y) in zip(sp.bezier_points,((1,0),(0,1),(-1,0),(0,-1))): b.co=(x*.17,y*.17,0); b.handle_left_type=b.handle_right_type="AUTO"
    d=s.dire(*B); o=bpy.data.objects.new(cu.name,cu); s.col.objects.link(o); o.parent=s.emp; o.matrix_basis=Matrix.Translation(s.sup(d,.20))@d.to_track_quat("Z","Y").to_matrix().to_4x4()
    m=bpy.data.materials.get(s.p+"-tie") or bpy.data.materials.new(s.p+"-tie"); m.diffuse_color=(*goma,1); cu.materials.append(m)
    q=o.modifiers.new("Espejo","MIRROR"); q.use_axis=(False,True,False); q.mirror_object=s.emp; return s

def cinta(s,nm,T):
    """mechon ancho y plano. T: [(centro, eje del ancho, medio ancho, medio grosor)]"""
    C=[Vector(t[0]) for t in T]; se=[]
    for k,(c,up,a,b) in enumerate(T):
        tg=(C[min(k+1,len(C)-1)]-C[max(k-1,0)]).normalized(); u=Vector(up); u=(u-tg*u.dot(tg)).normalized(); se.append((c,u,tg.cross(u),a,b))
    return masa(s,nm,se)
def p_melena(P,largo=2.1,vuelo=1.0,flequillo=((-88,.25,.12),(-67,.23,.06),(-45,.21,.22),(-26,.17,.17),(-9,.19,.24),(11,.20,.16),(31,.17,.23),(48,.20,.19),(68,.23,.06),(89,.25,.12)),puntas=True):
    """melena lisa y larga con flequillo. flequillo: (azimut, medio ancho, altura de la punta)"""
    s=P("melena",(.40,.14),PUNTA,[(0,52),(45,48),(68,36),(90,24),(112,8),(140,-30),(180,-40)],cap=.09); g=vuelo; B=-1.2-largo
    z=lambda t:-.9+(B+.9)*t
    masa(s,"back",[((cx,0,h),(0,1,0),(1,0,0),hy,hx) for h,cx,hx,hy in [(1.21,-.34,.34,.42),(1.13,-.36,.60,.78),(.86,-.46,.74,.98),(.42,-.62,.66,1.03),(-.1,-.84,.42,1.02),(-.7,-.98,.28,1.04),(z(.35),-1.0,.26,1.04+.08*g),(z(.7),-1.0,.27,1.04+.18*g),(z(.92),-.98,.25,1.04+.24*g),(B,-.96,.15,.98+.16*g)]])
    for nm,q in(("L",1),("R",-1)):
        cinta(s,"lock."+nm,[((.02,q*.66,.70),(1,0,0),.10,.025),((.10,q*.80,.40),(1,0,0),.13,.045),((.12,q*.86,.0),(1,0,0),.10,.05),((.13,q*.87,-.50),(1,0,0),.075,.04),((.14,q*.84,-1.0),(1,0,0),.055,.032),((.17,q*.81,-1.40),(1,0,0),.02,.015)])      # mechon fino delante de la oreja
        cinta(s,"side."+nm,[((-.60,q*.60,.92),(1,0,0),.18,.03),((-.56,q*.90,.55),(1,0,0),.26,.09),((-.70,q*.99,.02),(1,0,0),.22,.10),((-.78,q*1.02,-.8),(1,0,0),.26,.16),((-.70,q*(1.0+.08*g),z(.4)),(1,0,0),.34,.22),((-.66,q*(1.0+.18*g),z(.75)),(1,0,0),.36,.22),((-.68,q*(.98+.22*g),B+.05),(1,0,0),.16,.10)])
    for i,(az,w,zt) in enumerate(flequillo):                             # cada cinta nace arriba, se solapa con la vecina y acaba casi recta
        a=math.radians(az); f=Vector((math.cos(a),math.sin(a),0)); tv=Vector((-math.sin(a),math.cos(a),0)); T=[]; o_=.025*(i%2)
        for el,l,k in((104,.20,.9),(84,.27,1.2),(64,.27,1.35),(47,.24,1.32),(33,.20,1.18),(22,.16,1.0)):
            e=math.radians(el); T.append((s.sup(f*math.cos(e)+Vector((0,0,math.sin(e))),l+o_),tv,w*k,.065))
        p=T[-1][0]; T.append((Vector((p.x,p.y,zt+.05))+f*.02,tv,w*.62,.04)); T.append((Vector((p.x,p.y,zt))+f*.015,tv,w*.40,.02)); cinta(s,f"fringe-{i+1:02d}",T)
    if puntas:                                                           # mechones que rompen el corte recto y se abren abajo
        for i,(y,x,w,l,d) in enumerate(((1.06,-.62,.15,.30,.26),(.98,-.95,.17,.16,.12),(.55,-1.06,.26,.34,.08),(.05,-1.08,.24,.24,-.03),(-.45,-1.06,.26,.38,-.07),(-.98,-.95,.17,.14,-.12),(-1.06,-.62,.15,.32,-.28))):
            q=y; n_=(1,0,0) if abs(y)>1 else (0,1,0); e=lambda t:y*(1+.20*g*t)
            cinta(s,f"tip-{i+1:02d}",[((x,e(.1),z(.45)),n_,w*.7,.05),((x,e(.5),z(.70)),n_,w*1.05,.10),((x,e(.9),z(.93)),n_,w*1.1,.11),((x,e(1)+d*.35,B-l*.35),n_,w*.75,.07),((x,e(1)+d,B-l),n_,w*.12,.015)])
    return s

def via(s,nm,W):
    """mechon ancho que recorre la cabeza. W: [(azimut, elevacion, separacion, medio ancho, medio grosor)]; azimut + = izquierda del personaje"""
    P=[s.sup(s.dire(a,e),l) for a,e,l,_,_ in W]; T=[]
    for i,(a,e,l,w,g) in enumerate(W):
        tg=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); T.append((P[i],s.dire(a,e).cross(tg),w,g))
    return cinta(s,nm,T)
def p_raya(P,volumen=1.0,mono=True):
    """raya a un lado, ondas pegadas hacia atras y mono rizado bajo, al lado izquierdo"""
    s=P("raya",(.36,.11),ROMO,[(0,40),(45,34),(68,17),(90,4),(112,-6),(140,-32),(180,-44)],cap=.07); v=volumen
    via(s,"top-01",[(-34,78,.06,.20,.05),(20,86,.20*v,.34,.11),(95,66,.20*v,.40,.12),(130,36,.16,.42,.11),(150,-4,.12,.28,.09),(162,-44,.06,.15,.05)])
    via(s,"front-02",[(-30,60,.06,.16,.05),(-4,64,.22*v,.26,.11),(45,58,.24*v,.31,.12),(86,38,.19,.30,.11),(118,8,.14,.25,.09),(144,-24,.10,.19,.07),(156,-46,.05,.10,.04)])
    via(s,"front-01",[(-27,42,.04,.10,.04),(-12,43,.15*v,.17,.09),(14,42,.23*v,.22,.12),(38,34,.22*v,.22,.12),(58,22,.17,.21,.10),(78,8,.13,.19,.085),(102,-8,.11,.17,.075),(126,-30,.09,.15,.06),(148,-48,.05,.07,.04)])
    via(s,"side-01",[(-32,44,.04,.10,.04),(-47,37,.12,.18,.08),(-63,22,.13,.21,.08),(-82,7,.12,.20,.08),(-106,-9,.10,.18,.07),(-132,-32,.09,.15,.06),(-160,-50,.05,.07,.04)])
    via(s,"side-02",[(-34,62,.05,.14,.05),(-62,58,.14,.25,.09),(-92,40,.14,.29,.10),(-120,14,.12,.25,.09),(-148,-22,.10,.22,.07),(-174,-48,.05,.10,.04)])
    via(s,"back-01",[(-40,80,.05,.20,.05),(-130,74,.14,.38,.11),(-165,44,.13,.44,.11),(-174,6,.11,.32,.09),(176,-46,.06,.20,.05)])
    if mono:
        R=random.Random(5); c=s.sup(s.dire(150,-38),.20); c=Vector((c.x-.02,c.y+.10,c.z-.12))
        masa(s,"bun-core",[(c+Vector((0,.05,.22)),(0,1,0),(1,0,0),.12,.12),(c+Vector((0,.06,.08)),(0,1,0),(1,0,0),.31,.22),(c+Vector((0,.08,-.16)),(0,1,0),(1,0,0),.34,.24),(c+Vector((0,.10,-.38)),(0,1,0),(1,0,0),.25,.18),(c+Vector((0,.12,-.52)),(0,1,0),(1,0,0),.06,.06)])
        for i,(x,y,z,k) in enumerate(((.14,-.04,.06,1),(.10,.27,.04,1.05),(-.17,.14,.02,1.05),(.17,.14,-.14,1.05),(.06,.35,-.18,1),(-.16,.28,-.20,1),(.12,-.06,-.24,.9),(.14,.16,-.38,.95),(-.08,.10,-.42,.9),(.04,.34,-.42,.8),(.08,.18,-.58,.62))):      # rizos: caracolas gordas que se pisan sobre un nucleo
            cu=bpy.data.curves.new(f"{s.p}-bun-{i+1:02d}","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.088*k; cu.bevel_resolution=5; cu.use_fill_caps=True; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(6); sp.use_smooth=True; a0=R.uniform(0,6.28)
            for j,b in enumerate(sp.bezier_points): t=a0+j*1.15; q=.145*k*(1-.13*j); b.co=(math.cos(t)*q,math.sin(t)*q,.022*j-.05); b.radius=(.25,1,1.1,1.1,1.05,.95,.2)[j]; b.handle_left_type=b.handle_right_type="AUTO"
            cu.materials.append(s.mat); o=bpy.data.objects.new(cu.name,cu); s.col.objects.link(o); o.parent=s.emp; d=Vector((x*1.6+.12,(y-.12)*1.6,R.uniform(-.1,.15))); o.matrix_basis=Matrix.Translation(c+Vector((x,y,z)))@d.to_track_quat("Z","Y").to_matrix().to_4x4()
    for q,nm in((-1,"lock.R"),):                                         # mechon suelto en la sien
        cinta(s,nm,[((.30,q*.62,.36),(1,0,.2),.05,.02),((.26,q*.76,.16),(1,0,.1),.055,.028),((.20,q*.83,-.06),(1,0,0),.045,.026),((.22,q*.84,-.24),(1,0,0),.03,.02),((.28,q*.82,-.34),(1,0,0),.008,.008)])
    return s

def p_revuelta(P,volumen=1.0,cuernos=0):
    """media melena revuelta: raya alta a su izquierda, tupe hacia atras, mechones sobre la frente y puntas que se abren en orejas y nuca"""
    s=P("revuelta",(.36,.11),PUNTA,[(0,46),(45,42),(68,30),(90,18),(112,4),(140,-32),(180,-46)],cap=.08); v=volumen
    via(s,"back-01",[(40,82,.10,.25,.06),(-165,78,.24*v,.50,.14),(180,42,.22*v,.56,.15),(180,2,.17,.48,.13),(180,-32,.12,.34,.10),(180,-52,.14,.12,.05)])
    via(s,"top-01",[(24,62,.06,.14,.05),(0,78,.34*v,.32,.14),(-100,74,.34*v,.42,.15),(-134,42,.24*v,.44,.14),(-146,6,.18,.36,.12),(-150,-28,.16,.22,.09),(-146,-46,.24,.04,.03)])
    via(s,"top-02",[(30,60,.06,.14,.05),(62,74,.30*v,.30,.13),(118,58,.28*v,.42,.14),(140,24,.20*v,.40,.13),(148,-12,.17,.30,.11),(148,-36,.20,.10,.05)])
    via(s,"back-02",[(30,80,.14,.10,.04),(170,74,.35*v,.24,.10),(166,44,.33*v,.28,.11),(165,10,.28,.27,.10),(167,-22,.23,.19,.08),(171,-44,.22,.06,.03),(176,-51,.29,.01,.01)])      # tapa el cruce de las dos masas de atras
    via(s,"front-01",[(22,46,.04,.10,.04),(8,56,.28*v,.22,.12),(-18,58,.38*v,.30,.15),(-48,48,.36*v,.32,.15),(-76,28,.28*v,.30,.13),(-98,4,.22,.24,.10),(-112,-16,.24,.14,.07),(-112,-27,.44,.02,.015)])
    via(s,"front-02",[(26,46,.04,.10,.04),(38,54,.24*v,.20,.11),(60,48,.28*v,.28,.13),(84,30,.24*v,.28,.12),(104,8,.19,.24,.10),(118,-14,.19,.15,.07),(112,-25,.42,.02,.015)])
    # flequillo: cae desde la raya hacia su derecha, en mechones de distinto largo
    via(s,"fringe-01",[(20,48,.06,.08,.03),(4,50,.30*v,.17,.08),(-14,40,.31*v,.19,.085),(-27,24,.24,.17,.075),(-34,8,.19,.12,.055),(-33,-6,.19,.055,.03),(-28,-14,.21,.01,.01)])
    via(s,"fringe-02",[(18,50,.06,.08,.03),(-8,54,.34*v,.17,.08),(-32,42,.33*v,.20,.085),(-50,22,.25,.18,.075),(-58,2,.20,.13,.055),(-57,-14,.20,.06,.03),(-51,-24,.23,.01,.01)])
    via(s,"fringe-03",[(21,46,.06,.06,.03),(12,44,.23*v,.10,.055),(2,32,.22,.105,.055),(-5,18,.17,.08,.045),(-7,4,.16,.045,.03),(-3,-6,.18,.008,.008)])
    via(s,"fringe-04",[(27,45,.05,.06,.03),(36,42,.20*v,.10,.05),(48,30,.19,.11,.05),(56,14,.16,.085,.04),(60,-2,.16,.045,.028),(57,-12,.19,.008,.008)])
    for q,a,h in((-1,44,1),(1,50,.8)) if cuernos else ():                # dos mechones que se levantan y se curvan: insinuan cuernos
        via(s,f"tuft.{'L' if q>0 else 'R'}",[(q*(a-26),44,.10*v,.08,.05),(q*(a-14),54,.27*v,.17,.09),(q*(a+2),61,.37*v,.17,.10),(q*(a+20),65,.40*v+.07*cuernos*h,.13,.08),(q*(a+36),66,.40*v+.20*cuernos*h,.08,.05),(q*(a+46),65,.40*v+.36*cuernos*h,.035,.025),(q*(a+48),64,.40*v+.47*cuernos*h,.006,.006)])
    # puntas abiertas alrededor de las orejas y en la nuca
    for q,nm in((-1,"R"),(1,"L")):
        via(s,"side-01."+nm,[(q*70,34,.12,.12,.05),(q*78,16,.20,.19,.08),(q*82,-2,.18,.16,.07),(q*80,-16,.15,.09,.045),(q*70,-26,.22,.012,.012)])
        via(s,"side-02."+nm,[(q*104,26,.14,.16,.06),(q*112,4,.22,.22,.09),(q*118,-18,.22,.18,.08),(q*120,-34,.26,.09,.05),(q*106,-40,.48,.01,.01)])
        via(s,"nape-01."+nm,[(q*146,6,.12,.18,.06),(q*146,-20,.18,.22,.09),(q*140,-42,.18,.16,.07),(q*132,-54,.22,.07,.04),(q*120,-54,.44,.01,.01)])
    via(s,"nape-02",[(176,0,.14,.22,.06),(172,-28,.18,.26,.09),(170,-50,.17,.18,.07),(162,-61,.22,.07,.04),(152,-64,.34,.01,.01)])
    for i,W in enumerate(([(8,62,.34),(-30,62,.44),(-66,42,.43),(-84,24,.36),(-92,12,.40)],[(34,60,.28),(62,56,.36),(84,34,.33),(98,14,.30),(102,2,.36)],[(20,48,.20),(8,40,.33),(-10,22,.27),(-16,10,.22),(-12,0,.24)])):      # pelos sueltos
        cu=bpy.data.curves.new(f"{s.p}-strand-{i+1:02d}","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.026; cu.bevel_resolution=3; cu.use_fill_caps=True; cu.materials.append(s.mat); sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(W)-1); sp.use_smooth=True
        for b,(a,e,l),r in zip(sp.bezier_points,W,(.8,1,1,.7,.1)): b.co=s.sup(s.dire(a,e),l*(v if l>.3 else 1)); b.radius=r; b.handle_left_type=b.handle_right_type="AUTO"
        o=bpy.data.objects.new(cu.name,cu); s.col.objects.link(o); o.parent=s.emp
    return s

def p_puntas(P,volumen=1.0,flecos=1.0):
    """pelo corto con mucho volumen, raya casi al centro, dos cortinas que enmarcan la frente y puntas que se disparan a los lados"""
    s=P("puntas",(.36,.11),PUNTA,[(0,50),(45,44),(68,28),(90,16),(112,2),(140,-32),(180,-46)],cap=.08); v=volumen
    via(s,"back-01",[(40,82,.10,.25,.06),(-165,78,.28*v,.50,.14),(180,42,.28*v,.56,.16),(180,2,.22,.48,.14),(180,-32,.14,.34,.10),(180,-54,.15,.12,.05)])
    via(s,"top-01",[(6,58,.06,.14,.05),(-14,76,.40*v,.32,.15),(-100,74,.42*v,.42,.17),(-130,42,.32*v,.44,.16),(-144,6,.22,.36,.13),(-150,-28,.17,.22,.09),(-146,-46,.24,.04,.03)])
    via(s,"top-02",[(8,58,.06,.14,.05),(40,76,.44*v,.32,.15),(110,62,.42*v,.42,.17),(134,28,.30*v,.42,.15),(146,-8,.20,.32,.12),(148,-36,.20,.10,.05)])
    via(s,"back-02",[(30,80,.14,.10,.04),(170,74,.40*v,.24,.10),(166,44,.38*v,.28,.11),(165,10,.32,.27,.10),(167,-22,.25,.19,.08),(171,-44,.22,.06,.03),(176,-51,.29,.01,.01)])
    via(s,"front-01",[(6,52,.04,.10,.04),(-14,58,.34*v,.22,.13),(-42,52,.40*v,.30,.15),(-68,36,.36*v,.30,.14),(-86,14,.26,.25,.11),(-94,-8,.20,.18,.085),(-90,-26,.19,.08,.05),(-82,-36,.24,.01,.01)])
    via(s,"front-02",[(8,52,.04,.10,.04),(26,58,.36*v,.22,.13),(50,52,.42*v,.30,.15),(74,36,.38*v,.30,.14),(90,14,.28,.25,.11),(97,-8,.21,.18,.085),(92,-26,.19,.08,.05),(84,-36,.24,.01,.01)])
    # cortinas a cada lado de la frente y un mechon en pico
    via(s,"fringe-01",[(5,54,.05,.07,.03),(-10,55,.34*v,.14,.08),(-28,45,.36*v,.17,.085),(-43,28,.29,.15,.075),(-51,10,.22,.12,.06),(-55,-8,.18,.075,.045),(-55,-24,.20,.01,.01)])
    via(s,"fringe-02",[(4,54,.05,.06,.03),(-5,51,.32*v,.10,.065),(-15,40,.33,.115,.065),(-21,27,.26,.09,.055),(-22,15,.21,.055,.04),(-19,5,.21,.007,.007)])
    via(s,"fringe-03",[(8,54,.05,.07,.03),(22,55,.36*v,.14,.08),(36,45,.38*v,.17,.085),(45,28,.31,.15,.075),(49,12,.25,.11,.06),(48,-1,.21,.055,.04),(43,-10,.22,.008,.008)])
    via(s,"fringe-04",[(10,56,.05,.07,.03),(38,54,.36*v,.14,.07),(56,38,.34*v,.15,.07),(66,18,.25,.13,.06),(70,-4,.19,.09,.05),(68,-24,.20,.01,.01)])
    # puntas disparadas: nacen pegadas a la masa, se despegan hacia fuera y acaban en pico. El ancho va en vertical: de frente se ven como hojas
    k=flecos; Z=Vector((0,0,1))
    for i,(a,e,l,sube,w,at) in enumerate(((-72,44,.36,.18,.95,-22),(-84,22,.72,.10,1.35,-18),(-94,2,.38,.12,.95,-14),(-102,-20,.60,.03,1.2,-12),(-122,36,.50,.18,1.15,-20),(-128,8,.40,.10,1.15,-18),
                         (70,48,.44,.22,1.05,22),(84,28,.48,.16,1.1,18),(92,8,.70,.13,1.3,14),(102,-18,.46,.09,1.1,12),(120,38,.36,.14,1.05,20),(128,8,.54,.06,1.2,18))):
        f=s.dire(a,0); p0=s.sup(s.dire(a-at*1.5,e+20),.06); p1=s.sup(s.dire(a-at*.7,e+12),.13*v); p2=s.sup(s.dire(a,e),.20*v); b=(p2-p1).normalized(); l*=k; g=lambda t,z:p2+b*l*.30*min(1,t*1.5)+f*l*t+Z*z
        cinta(s,f"flick-{i+1:02d}",[(p0,Z,.10*w,.05),(p1,Z,.19*w,.085),(p2,Z,.21*w,.095),(g(.34,-.07),Z,.17*w,.08),(g(.66,-.05+sube*.25),Z,.105*w,.055),(g(.88,sube*.62),Z,.05*w,.03),(g(1.0,sube*1.15),Z,.006,.006)])
    for q,nm in((-1,"R"),(1,"L")):                                        # nuca
        via(s,"nape-01."+nm,[(q*142,6,.12,.18,.06),(q*142,-20,.18,.22,.09),(q*137,-40,.18,.16,.07),(q*130,-52,.22,.07,.04),(q*119,-53,.40*flecos+.04,.01,.01)])
    via(s,"nape-02",[(176,0,.14,.22,.06),(172,-28,.18,.26,.09),(170,-48,.17,.18,.07),(163,-58,.22,.07,.04),(154,-61,.32,.01,.01)])
    for nm,W in(("crest-01",[(60,64,.10,.12,.05),(30,78,.36*v,.22,.11),(-40,84,.44*v,.24,.12),(-104,80,.47*v+.03*k,.18,.09),(-112,73,.50*v+.08*k,.10,.055),(-112,66,.52*v+.17*k,.006,.006)]),("crest-02",[(-40,60,.10,.12,.05),(-10,74,.38*v,.20,.10),(40,78,.46*v,.23,.11),(84,70,.47*v+.05*k,.17,.08),(90,61,.48*v+.14*k,.09,.05),(90,55,.50*v+.26*k,.006,.006)])): via(s,nm,W)
    return s

# ---------- una persona
def persona(n,c):
    ns=dict(BASE)
    exec(codigo("partes/cara.py"),ns); g=ns; F,N,CT,OB=g["F"],g["N"],g["CT"],g["OB"]; clave,ga,fr,ss,sx,desliza=(g.get(k) for k in ("clave","ga","fr","ss","sx","desliza"))
    # rasgos nuevos
    tono=c["piel"]; osc=lambda k:srgb(*[x*k for x in tono]); M=g["mat"]
    M(n+"_skin",srgb(*tono)); M(n+"_lid",osc(c.get("parpado_tono",.88))); M(n+"_iris",srgb(*c["iris"])); M(n+"_brow",srgb(*c.get("ceja_color",c["pelo"]))); M(n+"_mouth",srgb(70,18,20))
    LAB=M(n+"_lips",srgb(*c["labio"])); LIN=M(n+"_line",osc(.72)); PEL=M(n+"_beard",srgb(*c.get("barba_color",c["pelo"])))
    me=F.data; me.materials[2]=LAB; TG={int(a):b[0] for a,b in json.loads(F["etiquetas"]).items()}; r4={a for a,b in TG.items() if b[:2] in("m5","m6","mf")}
    g["estado"](1,dict(c["E"]))
    for o in col.objects:
        o.animation_data_clear()
        if o.data and getattr(o.data,"shape_keys",None): o.data.shape_keys.animation_data_clear()
    g["correctores"](F); g["sigue_ojo"](F,OB["eyeL"]); g["acopla"](F,N); [g["acopla"](F,o) for o in g["LABIOS"]+g["DENTRO"]]; [g["mueve_pestana"](F,o) for o in g["PEST"]]; M(n+"_lash",srgb(*c.get("pestanas",(34,24,22))))
    for L in "LR": OB["brow"+L].data.bevel_depth=.042*c.get("ceja",1)
    e=bpy.data.objects[n+"_ears"].data; k=c.get("orejas",.85)
    for v in e.vertices: ctr=Vector((-.41,math.copysign(.80,v.co.y),-.283)); v.co=ctr+(v.co-ctr)*k
    q=bpy.data.objects[n+"_neck"].data; k=c.get("cuello",.9); z=np.array([v.co.z for v in q.vertices]); x=np.array([v.co.x for v in q.vertices]); pf=np.polyfit(z,x,3)
    for v in q.vertices: cx=float(np.polyval(pf,v.co.z)); v.co.x=cx+(v.co.x-cx)*k; v.co.y*=k
    cuello_recto(q,c.get("cuello_atras",1))
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    VP=[];CP_=[]                                                           # piel = cara + nariz
    for o in (F,N):
        e_=o.evaluated_get(dg); m_=e_.to_mesh(); k0=len(VP); VP+=[v.co.copy() for v in m_.vertices]; CP_+=[[k0+j for j in p.vertices] for p in m_.polygons]; e_.to_mesh_clear()
    piel=BVHTree.FromPolygons(VP,CP_)                                          # en local
    def en(y,z,o=0):
        p=piel.ray_cast(Vector((4,y,z)),Vector((-1,0,0)))[0]; return p+Vector((o,0,0)) if p else Vector((0,y,z))
    def trazo(nm,P,gr,rad,mt,sep=0,esp=True):
        cu=bpy.data.curves.new(f"{n}_{nm}","CURVE"); cu.dimensions="3D"; cu.bevel_depth=gr; cu.bevel_resolution=3; cu.use_fill_caps=True; cu.materials.append(mt)
        sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(P)-1); sp.use_smooth=True
        for b,(y,z),r in zip(sp.bezier_points,P,rad): b.co=en(y,z,sep); b.radius=r; b.handle_left_type=b.handle_right_type="AUTO"
        o=bpy.data.objects.new(cu.name,cu); col.objects.link(o); o.parent=CT
        if esp: m=o.modifiers.new("Espejo","MIRROR"); m.use_axis=(False,True,False); m.mirror_object=CT; m.use_mirror_merge=False
        return o
    dz=.10*c["E"].get("r_cara_corta",0)
    if c.get("arrugas",0)>=1:
        trazo("line-nasolabial",[(.235,-.60),(.295,-.72),(.345,-.90)],.016,(.4,1,.3),LIN,-.004)
    if c.get("arrugas",0)>=2:
        for j,zf in enumerate((.36,.46)): trazo(f"line-forehead-{j+1}",[(-.30+.05*j,zf-.015),(-.12,zf+.01),(.12,zf+.01),(.30-.05*j,zf-.015)],.013,(.2,1,1,.2),LIN,-.003,False)
        for j,zz in enumerate((-.12,-.23)): trazo(f"line-eye-{j+1}",[(.635,zz),(.662,zz+(.02 if j==0 else -.02)),(.688,zz+(.045 if j==0 else -.05))],.011,(.2,1,.2),LIN,-.002)
    if c.get("barba"):
        nv=[v.co.copy() for v in me.vertices]; kb=me.shape_keys.key_blocks
        for k in kb[1:]:
            if k.value: nv=[a+(k.data[i2].co-kb[0].data[i2].co)*k.value for i2,a in enumerate(nv)]
        lab={i2 for i2 in range(216,256)}; fs=[]
        for p in me.polygons:
            C0=sum((kb[0].data[v].co for v in p.vertices),Vector())/4
            if any(TG.get(q,'')[:1] in('m','n') and TG[q][:2]!='m1' for q in p.vertices): continue
            if C0.x>-.25 and (C0.z<-1.0 or (abs(C0.y)>.43 and C0.z<-.62) or (c["barba"]>1 and abs(C0.y)>.5 and C0.z<.20 and -.30<C0.x<.06)) and not (C0.x<-.10 and C0.z<-.70): fs.append(list(p.vertices))
        us=sorted({v for f in fs for v in f}); mp={v:j for j,v in enumerate(us)}
        ar={}                                                          # borde de la barba: suavizado y pegado a la piel
        for f in fs:
            for v0,v1 in zip(f,f[1:]+f[:1]): ar[frozenset((v0,v1))]=ar.get(frozenset((v0,v1)),0)+1
        vec={}
        for e2,c2 in ar.items():
            if c2==1: v0,v1=e2; vec.setdefault(v0,[]).append(v1); vec.setdefault(v1,[]).append(v0)
        for _ in range(6):
            nu={v:nv[v]*.5+sum((nv[w] for w in L2),Vector())/len(L2)*.5 for v,L2 in vec.items()}
            for v,q2 in nu.items(): nv[v]=q2
        for v in vec: nv[v]=piel.find_nearest(nv[v])[0]
        mb=bpy.data.meshes.new(n+"_beard"); mb.from_pydata([nv[v] for v in us],[],[[mp[v] for v in f] for f in fs]); mb.materials.append(PEL)
        for p in mb.polygons: p.use_smooth=True
        o=bpy.data.objects.new(mb.name,mb); col.objects.link(o); o.parent=CT
        m=o.modifiers.new("Grosor","SOLIDIFY"); m.thickness=c.get("barba_grosor",.09); m.offset=1; m=o.modifiers.new("Subdivisión","SUBSURF"); m.levels=m.render_levels=2
    if c.get("bigote"): trazo("moustache",[(-.02,-.775),(.15,-.785),(.31,-.91)],.060*c["bigote"],(1.05,1.1,.25),PEL,.015)
    if c.get("gafas"):
        mg=M(n+"_glasses",srgb(*c["gafas"]))
        def alambre(nm,P,cic,esp=True):
            cu=bpy.data.curves.new(f"{n}_{nm}","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.024; cu.materials.append(mg); sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(P)-1); sp.use_cyclic_u=cic
            for b,p in zip(sp.bezier_points,P): b.co=p; b.handle_left_type=b.handle_right_type="AUTO"
            o=bpy.data.objects.new(cu.name,cu); col.objects.link(o); o.parent=CT
            if esp: m=o.modifiers.new("Espejo","MIRROR"); m.use_axis=(False,True,False); m.mirror_object=CT
        gx=lambda y:.80-.42*max(0,y-.1)**1.3
        alambre("glasses-rim",[(gx(.36+.26*math.cos(t)),.36+.26*math.cos(t),-.19+.235*math.sin(t)) for t in [k*math.pi/4 for k in range(8)]],True)
        alambre("glasses-bridge",[(gx(.1),-.10,-.16),(.83,0,-.12),(gx(.1),.10,-.16)],False,False); alambre("glasses-arm",[(gx(.62),.62,-.15),(.25,.76,-.13),(-.35,.80,-.10)],False)
    # pelo
    s=None
    if c.get("peinado"):
        np_=dict(BASE); np_["COL_PELO"]=col; exec(codigo("partes/mechones.py"),np_); np_["cabeza"]=F; Pe=np_["Peinado"]; np_["craneo"]=BVHTree.FromObject(bpy.data.objects["source_head"],dg)
        BASE["Matrix"]=globals()["Matrix"]=np_["Matrix"]
        def P(nombre,perfil,taper,linea,**k): 
            s=Pe(n+"_hair",nombre,srgb(*c["pelo"]),perfil,taper,linea,**k); s.dire,s.sup=np_["dire"],np_["sup"]; return s
        s=globals()["p_"+c["peinado"]](P,**c.get("peinado_op",{}))
        s.emp.parent=CT
        for o in (s.perf,s.tap): o.parent=s.emp; o.hide_set(True)
    CT.scale=(c.get("escala",1),)*3; CT["persona"]=c["desc"]; CT["valores"]=json.dumps(c["E"])
    bpy.context.view_layer.update(); return CT

# ---------- banco de pruebas: la misma cara con todas las poses en la linea de tiempo
def banco(n,c):
    global FRAMES
    ns=dict(BASE); exec(codigo("partes/cara.py"),ns); FRAMES=[]
    for i,(_,E) in enumerate(EXP): FRAMES.append(1+10*i); ns["estado"](FRAMES[-1],dict(E))
    for i,(_,E) in enumerate(RAS): FRAMES.append(101+10*i); ns["estado"](FRAMES[-1],dict(E))
    ns["CT"]["persona"]=c["desc"]; return ns["CT"]
