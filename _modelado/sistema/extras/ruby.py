# Lo propio de ruby: pelo de grandes masas y jersey. Un extra define p_<peinado>() y/o despues(n, CT)
JERSEY=[(-3.05,.50,.66,.05,0),(-2.95,.50,.66,.05,0),(-2.72,.44,.58,.04,0),(-2.52,.34,.40,.03,.1),(-2.44,.36,.38,.02,.15),(-2.2,.39,.41,.02,.2),(-1.90,.43,.44,.02,.25),(-1.78,.42,.43,.02,.25),(-1.78,.34,.35,.02,.25),(-1.95,.31,.32,.02,.25),(-2.3,.28,.29,.02,.2)]
LINEA=[(0,52),(45,50),(68,38),(90,22),(112,5),(140,-32),(180,-40)]
VERT={
 "back":[(1.50,-.45,0,.42,.50),(1.34,-.45,0,.86,.86),(.85,-.58,0,1.0,1.10),(.2,-.92,0,.62,1.10),(-.6,-1.12,0,.42,1.08),(-1.5,-1.20,.06,.36,1.16),(-2.2,-1.18,.12,.38,1.30),(-2.62,-1.12,.12,.34,1.2),(-2.82,-1.08,.12,.18,.85)],
 "side.R":[(.95,-.80,-.45,.20,.12),(.35,-.92,-.90,.36,.20),(-.2,-.94,-.97,.40,.23),(-.9,-.80,-1.0,.50,.28),(-1.6,-.68,-1.0,.58,.34),(-2.3,-.62,-.98,.60,.40),(-2.68,-.66,-.94,.44,.32),(-2.86,-.70,-.92,.18,.14)],
 "side.L":[(.95,-.80,.45,.20,.12),(.30,-.90,.92,.38,.21),(-.2,-.90,1.0,.42,.25),(-.8,-.80,1.10,.52,.33),(-1.5,-.66,1.26,.62,.46),(-2.1,-.58,1.32,.66,.56),(-2.58,-.60,1.20,.52,.46),(-2.84,-.64,1.10,.22,.20)]}
U1=(-.75,0,.66)
BARR={
 "fringe.R":[((.22,.56,1.26),U1,.16,.08),((.34,.34,1.22),U1,.46,.17),((.34,-.10,1.12),U1,.66,.26),((.18,-.52,.96),(-.5,-.4,.8),.70,.28),((-.14,-.82,.76),(-.2,-.5,.9),.58,.24),((-.55,-1.0,.58),(0,-.3,1),.44,.18),((-.95,-1.02,.48),(0,-.1,1),.22,.10)],
 "fringe-02.R":[((.52,.42,1.04),(-.4,0,1),.05,.05),((.66,.12,.90),(-.4,0,1),.20,.10),((.64,-.26,.72),(-.4,0,1),.24,.13),((.44,-.66,.54),(-.2,-.3,1),.23,.13),((.06,-.94,.40),(0,-.2,1),.17,.10),((-.40,-1.06,.34),(0,0,1),.05,.04)],
 "fringe.L":[((.26,.44,1.28),(-1,0,.5),.16,.08),((.34,.66,1.12),(-1,0,.5),.46,.20),((.24,.92,.80),(-1,0,.3),.54,.26),((.04,1.08,.36),(-1,0,0),.50,.25),((-.18,1.10,-.04),(-1,0,-.2),.36,.19),((-.42,1.02,-.32),(-1,0,-.2),.12,.07)],
 "sideburn.R":[((.02,-.775,.50),(1,0,0),.22,.04),((-.02,-.80,.16),(1,0,0),.15,.032),((-.05,-.785,-.26),(1,0,0),.03,.012)]}
HEBRAS=[("strand",[((.50,.50,1.10),.9),((.72,.44,.86),1),((.78,.34,.60),.7),((.765,.22,.40),.15)],.026)]


K=12
VERDE=(52,124,84)
def p_ruby(P):
    s=P("masas",(.40,.14),PUNTA,LINEA,cap=.07)
    for nm,T in VERT.items(): masa(s,nm,[((cx,cy,z),(0,1,0),(1,0,0),hy,hx) for z,cx,cy,hx,hy in T])
    for nm,T in BARR.items():
        C=[Vector(t[0]) for t in T]; se=[]
        for k,(c,up,a,b) in enumerate(T):
            tg=(C[min(k+1,len(C)-1)]-C[max(k-1,0)]).normalized(); u=Vector(up); u=(u-tg*u.dot(tg)).normalized(); se.append((c,u,tg.cross(u),a,b))
        masa(s,nm,se)
    for nm,P_,r in HEBRAS:
        cu=bpy.data.curves.new(f"{s.p}-{nm}","CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=4; cu.use_fill_caps=True; cu.materials.append(s.mat)
        sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(P_)-1); sp.use_smooth=True
        for b,(p,q) in zip(sp.bezier_points,P_): b.co=p; b.radius=q; b.handle_left_type=b.handle_right_type="AUTO"
        o=bpy.data.objects.new(cu.name,cu); s.col.objects.link(o); o.parent=s.emp
    return s
def despues(n,CT):      # jersey de cuello vuelto
    nk=bpy.data.objects[n+"_neck"].data; Zn=np.array([v.co.z for v in nk.vertices]); Xn=np.array([v.co.x for v in nk.vertices]); pf=np.polyfit(Zn,Xn,2); bm=bmesh.new(); AN=[]
    for z,rx,ry,dx,inc in JERSEY:
        cx=float(np.polyval(pf,max(z,Zn.min())))+dx; AN.append([bm.verts.new((cx+math.cos(2*math.pi*k/K)*rx,math.sin(2*math.pi*k/K)*ry,z-inc*math.cos(2*math.pi*k/K)*rx)) for k in range(K)])
    for A,Bb in zip(AN,AN[1:]):
        for k in range(K): bm.faces.new((A[k],A[(k+1)%K],Bb[(k+1)%K],Bb[k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    f=max(bm.faces,key=lambda f:f.calc_center_median().x)
    if f.normal.x<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(n+"_sweater"); bm.to_mesh(me); bm.free(); me.materials.append(matp(n+"_sweater",srgb(*VERDE),.75)); o=bpy.data.objects.new(me.name,me); CT.users_collection[0].objects.link(o); o.parent=CT
    q=o.modifiers.new("Subdivision","SUBSURF"); q.levels=q.render_levels=2
