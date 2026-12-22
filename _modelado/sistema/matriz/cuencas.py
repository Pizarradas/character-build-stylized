# Cuencas llenas: los anillos que ya tiene la cabeza van del parpado a la ceja y el pomulo. Sin piezas anadidas
from mathutils.bvhtree import BVHTree as _BC
from mathutils.interpolate import poly_3d_calc as _pw
def _evf():
    bpy.context.view_layer.update(); e=F.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); V=[v.co.copy() for v in m.vertices]; P=[tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return V,P
_V0,_P0=_evf(); _TP=_BC.FromPolygons(_V0,_P0)
OJO=Vector((.265,.31,-.185)); RL=.256                                     # centro del ojo y radio exterior del parpado
NF=24                                                                     # gajos; 0 = sien, 90 = ceja, 180 = nariz, 270 = pomulo
def _c(tab,a):                                                            # curva periodica suave por angulos
    k=sorted(tab); a%=360
    for i,k0 in enumerate(k):
        k1=k[(i+1)%len(k)]+(360 if i==len(k)-1 else 0); b=a if a>=k[0] else a+360
        if k0<=b<=k1: t=(b-k0)/(k1-k0); t=t*t*(3-2*t); return tab[k0]*(1-t)+tab[k[(i+1)%len(k)]]*t
TETA={0:68,45:55,90:43,135:42,180:44,225:47,270:51,315:62}               # borde interior, en grados desde la mirada
def _piel(y,z): p=_TP.ray_cast(Vector((4,y,z)),Vector((-1,0,0)))[0]; return p.x if p else 0
TS=(.16,.38,.62,.83)
OB0=dict(rel=1,par=0,bol=0); ADEL=globals().get("ADEL",.06); OJO=OJO+Vector((ADEL,0,0)); F["ojo_x"]=.265+ADEL
def punto(a,anillo,p,esc=1):                                              # anillo 1: escondido tras el parpado, 2: borde que lo cine, 3: carne
    eje=Vector((math.cos(math.radians(10)),math.sin(math.radians(10)),0)); lat=Vector((-eje.y,eje.x,0))
    r_=math.radians(a); ca,sa=math.cos(r_),math.sin(r_); u=lat*ca+Vector((0,0,1))*sa; arr=max(0,sa)**1.3; aba=max(0,-sa)**1.3; te=_c(TETA,a)-p["par"]*16*arr*(1+.25*ca)
    esf=lambda t,R:OJO+(eje*math.cos(math.radians(t))+u*math.sin(math.radians(t)))*R*esc
    if anillo==1: return esf(te+22,RL-.012)
    A=esf(te,RL+.020)
    return A
def _bulto(a,p):                                                          # lo que la carne del anillo 3 sale de la superficie lisa
    sa=math.sin(math.radians(a)); return .012+.030*p["bol"]*max(0,-sa)**1.3+.016*p["par"]*max(0,sa)**1.3
KC=F.data.shape_keys.key_blocks; _B=[k.co.copy() for k in KC[0].data]; _AD={}
for e in F.data.edges: a,b=e.vertices; _AD.setdefault(a,set()).add(b); _AD.setdefault(b,set()).add(a)
_O0=Vector((.265,.31,-.185)); _ET={int(i):t[0] for i,t in json.loads(F["etiquetas"]).items()}
AN_=[{i for i,v in enumerate(_B) if v.y>0 and v.x>0 and math.hypot(v.y-_O0.y,v.z-_O0.z)<.070}]; _vis=set(AN_[0])
for _ in range(5): n_={j for i in AN_[-1] for j in _AD[i]}-_vis; _vis|=n_; AN_.append(n_)
_ang=lambda i:math.degrees(math.atan2(_B[i].z-_O0.z,_B[i].y-_O0.y))
for r in (3,4,5): AN_[r]={i for i in AN_[r] if i not in _ET and _B[i].y>.06 and _B[i].x>-.45 and not (r==5 and 5<_ang(i)<140) and not (r==4 and 20<_ang(i)<140)}      # ni el asiento de la nariz, ni la boca, ni la piel bajo la ceja
assert not any(_ET.get(i,"z")[0]=="c" for r in AN_ for i in r),"toca el asiento de la nariz"
_esp={i:min(range(len(_B)),key=lambda j:(_B[j]-Vector((_B[i].x,-_B[i].y,_B[i].z))).length) for r in AN_[1:] for i in r}
_lib=sorted(AN_[3]|AN_[4]|AN_[5]); _ban=sorted({k for i in _lib for j in _AD[i] for k in _AD[j]|{j}}|set(_lib)); _pos={i:n for n,i in enumerate(_ban)}
_fil=sorted({j for i in _lib for j in _AD[i]}|set(_lib)); _fil=[i for i in _fil if _AD[i]<=set(_ban)]; _L=np.zeros((len(_fil),len(_ban)))
for n,i in enumerate(_fil):
    _L[n,_pos[i]]=-1
    for j in _AD[i]: _L[n,_pos[j]]=1/len(_AD[i])
_cl_=[_pos[i] for i in _lib]; _cf_=[n for n in range(len(_ban)) if n not in set(_cl_)]
def _mueve(p,esc=1):                                                      # 1 y 2 sobre el globo; 3, 4 y 5, la superficie mas lisa entre el parpado y la piel de fuera
    Q={i:punto(_ang(i),r,p,esc) for r in (1,2) for i in AN_[r]}; X=np.array([Q.get(i,_B[i]) for i in _ban]); s_=np.linalg.lstsq(_L[:,_cl_],-_L[:,_cf_]@X[_cf_],rcond=None)[0]
    for i,x in zip(_lib,s_): Q[i]=Vector(x)
    for i in AN_[3]: c=(Q[i]-OJO).normalized(); Q[i]=Q[i]+(c+Vector((1,0,0))).normalized()*_bulto(_ang(i),p)
    for i in AN_[3]|AN_[4]:                                                  # la piel pasa siempre por encima del parpado
        d=Q.get(i,_B[i])-OJO; m=(RL+(.045 if i in AN_[3] else .035))*esc
        if d.length<m: Q[i]=OJO+d*(m/d.length)
    return {**Q,**{_esp[i]:Vector((q.x,-q.y,q.z)) for i,q in Q.items()}}
P0=_mueve(OB0); _rw={1:0,2:.15,3:.6,4:.9,5:1}; _AN4=AN_[4]; W_={j:_rw[r] for r in (1,2,3,4,5) for i in AN_[r] for j in (i,_esp[i])}
for k in KC[1:]:                                                          # las expresiones mueven la carne, no el borde pegado al parpado
    if k.name.startswith("o_"): continue
    for i,q in P0.items(): k.data[i].co=q+(k.data[i].co-_B[i])*W_[i]
for i,q in P0.items(): KC[0].data[i].co=q; F.data.vertices[i].co=q
def _cl(n,D,lo,hi):
    k=KC.get(n) or F.shape_key_add(name=n,from_mix=False); k.slider_min,k.slider_max=lo,hi; k.value=0
    for j in range(len(_B)): k.data[j].co=KC[0].data[j].co
    for i,d in D.items(): k.data[i].co=P0[i]+d
_cl("o_relleno",{i:q-_B[i] for i,q in P0.items()},-1,0)                 # -1 = la cuenca original
for n,c in (("o_parpado","par"),("o_bolsa","bol")): Q=_mueve({**OB0,c:.5}); _cl(n,{i:(Q[i]-P0[i])*2 for i in P0},-.5,1.5)
Q=_mueve(OB0,1.1); _cl("o_ojo",{i:(Q[i]-P0[i])*10 for i in P0},-.4,.6); sigue_ojo(F,bpy.data.objects["base_eye.L"])
for L in "LR":                                                            # la pieza suelta anterior ya no hace falta
    o=bpy.data.objects.get("socket-fill."+L)
    if o: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
for q_ in ('base_eye.','base_lid-up.','base_lid-low.'):
    for L in 'LR': bpy.data.objects[q_+L].location.x=.265+ADEL
F.data.update(); bpy.context.view_layer.update()
