# Una cara completa a partir de la matriz. Recibe PER (dueno) y col (coleccion)
from mathutils import Matrix, Euler
from mathutils.bvhtree import BVHTree
for n in ("base_face","base_nose","base_lip-up","base_lip-low","base_teeth-up","base_teeth-low","base_tongue"):
    if bpy.data.objects[n].mode=="EDIT": bpy.data.objects[n].update_from_editmode()
dg=bpy.context.evaluated_depsgraph_get()
BV=BVHTree.FromObject(bpy.data.objects["source_head"],dg)
def sx(y,z):
    for k in (1,.98,.95,.9,.8):
        p=BV.ray_cast(Vector((4,abs(y)*k,z)),Vector((-1,0,0)))[0]
        if p: return p.x
    return 0
def mat(n,c,r=.5):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
    for q in m.node_tree.nodes:
        if q.type=="BSDF_PRINCIPLED": q.inputs["Base Color"].default_value=(*c,1); q.inputs["Roughness"].default_value=r
    return m
PIEL=mat(PER+"_skin",(.62,.36,.25)); PARP=mat(PER+"_lid",(.50,.27,.19)); BLA=mat(PER+"_white",(.9,.9,.88)); IRIS=mat(PER+"_iris",(.10,.28,.30)); PUP=mat(PER+"_dark",(.015,.01,.01)); BOC=mat(PER+"_mouth",(.16,.02,.02)); CEJ=mat(PER+"_brow",(.10,.04,.02))
CT=bpy.data.objects.new(PER+"_root",None); col.objects.link(CT); CT.empty_display_type="CIRCLE"; CT.empty_display_size=1.3; CT.location=(0,-3.2,0)
def pon(n,datos,loc=(0,0,0)):
    o=bpy.data.objects.new(n,datos); col.objects.link(o); o.parent=CT; o.location=loc; return o
def sub(o,n): m=o.modifiers.new("Subdivisión","SUBSURF"); m.levels=m.render_levels=n
# --- malla de prueba
def dup(src,n,niv):
    me=bpy.data.objects[src].data.copy(); me.name=n; mi=[p.material_index for p in me.polygons]
    me.materials.clear(); [me.materials.append(m) for m in (PIEL,BOC,PIEL)]                  # piel, interior, labios
    for p in me.polygons: p.use_smooth=True; p.material_index=mi[p.index]
    o=pon(n,me); o["etiquetas"]=bpy.data.objects[src].get("etiquetas","{}"); sub(o,niv); return o
exec(codigo("partes/acople.py"))
F=dup("base_face",PER+"_face",2); N=dup("base_nose",PER+"_nose",2); me=F.data; correctores(F); acopla(F,N); LABM=mat(PER+"_lips",(.40,.13,.10)); LABIOS=[dup("base_lip-up",PER+"_lip-up",2),dup("base_lip-low",PER+"_lip-low",2)]
F.data.materials[2]=LABM
DIENT=mat(PER+"_teeth",(.90,.87,.79),.25); ENCIA=mat(PER+"_gum",(.52,.17,.17),.35); LENG=mat(PER+"_tongue",(.62,.20,.20),.35); DENTRO=[]
for n_,ms_ in (("teeth-up",(DIENT,ENCIA)),("teeth-low",(DIENT,ENCIA)),("tongue",(LENG,))):
    q=bpy.data.objects["base_"+n_]; o=dup("base_"+n_,f"{PER}_{n_}",q.modifiers[0].levels); mi=[p.material_index for p in o.data.polygons]; o.data.materials.clear(); [o.data.materials.append(m) for m in ms_]
    for p,k in zip(o.data.polygons,[p.material_index for p in q.data.polygons]): p.material_index=k
    acopla(F,o); DENTRO.append(o)
for o in LABIOS: o.data.materials.clear(); o.data.materials.append(LABM); acopla(F,o)
for o in LABIOS:
    for p in o.data.polygons: p.material_index=0
#      # la nariz es una pieza y sigue los controles de la cara
for n in ("ears","neck"):                         # estaticas
    e=bpy.data.objects["base_"+n]; m2=bpy.data.meshes.new_from_object(e.evaluated_get(dg)); m2.transform(e.matrix_world); m2.name=f"{PER}_{n}"
    m2.materials.clear(); m2.materials.append(PIEL)
    for p in m2.polygons: p.use_smooth=True; p.material_index=0
    pon(f"{PER}_{n}",m2)
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
ga=lambda y,z,cy,cz,sy,sz: math.exp(-((y-cy)/sy)**2-((z-cz)/sz)**2)
def desliza(c,dy,dz,dx=0): return (sx(c.y+dy,c.z+dz)-sx(c.y,c.z)+dx,dy,dz)
fr=lambda c: ss(c.x,-.1,.25)
zt=lambda c: ss(-c.z,.2,.6)
# --- ojos, parpados y cejas
R0=.215; OC=Vector((bpy.data.objects["base_face"].get("ojo_x",.265),.31,-.185)); YAW=math.radians(10); OB={}
def esfera(n,r,nu,nv,f,polo="X"):                          # polo en +X
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=nu,v_segments=nv,radius=r)
    if polo=="X": bm.transform(Matrix.Rotation(math.pi/2,4,"Y"))
    f(bm); m=bpy.data.meshes.new(n); bm.to_mesh(m); bm.free()
    for p in m.polygons: p.use_smooth=True
    return m
def ojo(bm):
    for f in bm.faces:
        a=math.degrees(f.calc_center_median().angle(Vector((1,0,0)))); f.material_index=2 if a<13 else 1 if a<30 else 0
def parp(sg):
    def g(bm):
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,0,-sg),clear_outer=True)
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-4); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=1e-5)   # polos
    return g
MO=esfera(PER+"_eye",R0,24,30,ojo); [MO.materials.append(m) for m in (BLA,IRIS,PUP)]
MU=esfera(PER+"_lid-up",R0*1.04,32,16,parp(1),"Z"); MU.materials.append(PARP); MD=esfera(PER+"_lid-low",R0*1.035,32,16,parp(-1),"Z"); MD.materials.append(PARP)
CP=[(.13,.205),(.34,.245),(.57,.16)]
def pc(y,z,s): return Vector((sx(y,z)+.035,y*s,z))
def mango(b,P):
    for i in range(3):
        t=(P[min(i+1,2)]-P[max(i-1,0)])/ (6 if i==1 else 3); yield i,P[i],P[i]-t,P[i]+t
for s,L in ((1,"L"),(-1,"R")):
    c=(OC.x,OC.y*s,OC.z)
    OB["eye"+L]=pon(f"{PER}_eye.{L}",MO,c)
    for k,M0 in (("up",MU),("low",MD)):
        o=OB[k+L]=pon(f"{PER}_lid-{k}.{L}",M0,c); q=o.modifiers.new("Grosor","SOLIDIFY"); q.thickness=.03; q.offset=1
    if s>0: sigue_ojo(F,OB["eyeL"])
    cu=bpy.data.curves.new(f"{PER}_brow.{L}","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.042; cu.bevel_resolution=4; cu.use_fill_caps=True; cu.materials.append(CEJ)
    sp=cu.splines.new("BEZIER"); sp.bezier_points.add(2); sp.use_smooth=True
    for b,r in zip(sp.bezier_points,(.95,1.15,.35)): b.radius=r; b.handle_left_type=b.handle_right_type="FREE"
    for i,p,a,d in mango(None,[pc(y,z,s) for y,z in CP]): b=sp.bezier_points[i]; b.co,b.handle_left,b.handle_right=p,a,d
    o=OB["brow"+L]=pon(cu.name,cu); o.shape_key_add(name="Basis")
    for n,D in (("int",((0,.10),(0,.03),(0,0))),("ext",((0,0),(0,.035),(0,.10))),("arco",((0,0),(0,.07),(0,0))),("ceno",((-.045,-.03),(-.02,0),(0,0)))):
        k=o.shape_key_add(name=n,from_mix=False); k.slider_min,k.slider_max=-2,2
        for i,p,a,d in mango(None,[pc(y+dy,z+dz,s) for (y,z),(dy,dz) in zip(CP,D)]): q=k.data[i]; q.co,q.handle_left,q.handle_right=p,a,d
exec(codigo("partes/pestanas.py")); PEST=pestanas(F,col,PER,mat(PER+"_lash",(.02,.014,.012),.4))
# --- aplicar un estado y guardarlo en un fotograma
DEF=dict(up=32,low=-36,roll=0,yaw=0,pitch=0,ojo=1,int=0,ext=0,arco=0,ceno=0)
def estado(f,E):
    for L,s in (("L",1),("R",-1)):
        g=lambda k:E.get(k+"."+L,E.get(k,DEF.get(k,0))); r=math.radians
        OB["eye"+L].rotation_euler=(0,r(-g("pitch")),YAW*0+r(g("yaw")+2*s))
        OB["up"+L].rotation_euler=(-r(g("roll"))*s,r(-g("up")),YAW*s); OB["low"+L].rotation_euler=(0,r(-g("low")),YAW*s)
        for q in ("eye","up","low"):
            o=OB[q+L]; o.scale=(g("ojo"),)*3; o.keyframe_insert("rotation_euler",frame=f); o.keyframe_insert("scale",frame=f)
        for k in ("int","ext","arco","ceno"):
            q=OB["brow"+L].data.shape_keys.key_blocks[k]; q.value=g(k); q.keyframe_insert("value",frame=f)
        E={**E,f"ceja.{L}":E.get(f"ceja.{L}",(g("int")+g("ext"))*.4+g("arco")*.4)}
        if f"ceno.{L}" not in E: E[f"ceno.{L}"]=g("ceno")
    for o in (F,):
        for k in [k for k in o.data.shape_keys.key_blocks[1:] if k.name!="o_suave"]:      # correccion fija, no es una pose
            if k.name=="o_ojo": continue                        # lo lleva el tamano del ojo
            b=k.name.split(".")[0]; k.value=E.get(k.name,E.get(b,0)); k.keyframe_insert("value",frame=f)
