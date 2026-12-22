# Pestanas estilizadas: una masa solida por parpado (media luna) mas picos que salen de ella. Hijas de cada parpado: heredan el parpadeo y el tamano del ojo
# Cara: pm_* = modalidades (todas a 0 = bloque); p_* = ajustes finos
from mathutils import Matrix
_ss=lambda x:(lambda t:t*t*(3-2*t))(max(0,min(1,x)))
PB0=dict(esc=1,centro=0,rab=0,vuelo=0,tramo=0)
PEC=dict(up=dict(a=-60,b=70,l=.105,g=.0125,e0=2,e1=74,r=.246,picos=(.10,.25,.40,.55,.70,.84,.97),lp=(.072,.084,.094,.104,.114,.122,.150),wp=.0185),
         low=dict(a=-48,b=64,l=.066,g=.0095,e0=6,e1=50,r=.246,picos=(.30,.50,.70,.90),lp=(.044,.050,.058,.064),wp=.0145))
LP0=dict(up=(0,0,0,0,0,0,1),low=(0,0,0,0))                                # en el bloque solo se ve el pico del rabillo
MODOS=dict(
 pm_fina  =dict(up=dict(esc=.30),low=dict(esc=.30),lu=(0,0,0,0,0,0,.45),ll=(0,0,0,0)),
 pm_gato  =dict(up=dict(esc=.85,rab=1.25),low=dict(esc=.60),lu=(0,0,0,0,0,0,0),ll=(0,0,0,0)),
 pm_muneca=dict(up=dict(esc=1.12,centro=1),low=dict(esc=.85,centro=1),lu=(0,0,0,0,0,0,0),ll=(0,0,0,0)),
 pm_picos =dict(up=dict(esc=.85),low=dict(esc=.75),lu=(0,0,0,0,.95,1.1,1.15),ll=(0,0,0,0)),
 pm_abanico=dict(up=dict(esc=.50),low=dict(esc=.45),lu=(.75,.9,1,1.05,1.1,1.15,1.1),ll=(.8,.95,1,1.05)))
AJ=dict(p_rabillo=dict(rab=1),p_vuelo=dict(vuelo=1),p_tramo_inf=dict(tramo=1))
def _perfil(c,t,p):
    if c=="up": a=.13+.87*_ss(t/.74); a*=1-.62*_ss((t-.80)/.20)**1.3      # fina en el lagrimal, gorda hacia el rabillo, remate en punta
    else: a=.12+.88*_ss((t-.05)/.85)                                      # la de abajo acaba cortada
    b=.13+.98*max(0,math.sin(math.pi*min(1,max(0,t))**1.18))**1.25
    h=a+(b-a)*p["centro"]; h+=p["rab"]*((.22 if c=="up" else .30)*_ss((t-.40)/.35)-.16*(1-t)); h*=1-(.70 if c=="up" else .35)*max(0,min(1.2,p["rab"]))*_ss((t-.74)/.26)
    if c=="low": h*=1-max(0,p["tramo"])*.0; h-=.5*max(0,-p["tramo"])*_ss((.62-t)/.35); h+=.35*max(0,p["tramo"])*(1-t)
    return max(.05,h*p["esc"])
def _camino(c,t,p,n=20):
    """arco que nace en el filo del parpado: sale hacia delante y sube (o baja)"""
    d=PEC[c]; f=math.radians(d["a"]+(d["b"]-d["a"])*t); nr=Vector((math.cos(f),math.sin(f),0)); tg=Vector((-math.sin(f),math.cos(f),0)); up=Vector((0,0,1 if c=="up" else -1))
    la=math.radians((24+16*p["rab"])*(t-.35)*1.5+(22 if c=="up" else 8)*_ss((t-.78)/.22)); dr=(nr*math.cos(la)+tg*math.sin(la)).normalized(); sd=up.cross(dr).normalized(); L=d["l"]*_perfil(c,t,p)
    al=p["rab"]*(.105 if c=="up" else .035)*_ss((t-.70)/.30)**1.2; ini=nr*.210-up*(.004 if c=="up" else .010); q=nr*(d["r"]+.004)-up*(.002 if c=="up" else .006)+(tg*.80+up*(.62 if c=="up" else .05)+nr*.10)*al; out=[]; ini=ini+(q-ini)*min(1,al*12)
    for j in range(n+1):
        s_=j/n; e=math.radians(d["e0"]-16*p["vuelo"]+(d["e1"]-26*p["vuelo"]-(20*_ss((t-.8)/.2)*(1+p["rab"]) if c=="up" else 0))*s_); T=dr*math.cos(e)+up*math.sin(e); out.append((q.copy(),T,T.cross(sd).normalized())); q=q+T*(L/n)
    out.append((ini,dr,up*1)); return out,sd,up,dr
def _pest(c,p,lp):
    """-> vertices, caras, punto de recogida, pico (o -1)"""
    d=PEC[c]; V=[];C=[];R=[];K=[]; m=15
    for i in range(m):
        t=i/(m-1); cam,sd,up,dr=_camino(c,t,p); g=d["g"]*(.45+.55*min(1,_perfil(c,t,p)/.6)); rec=cam[0][0]*(.232/cam[0][0].length)+up*.016
        A=[(21,.62),(0,1.0),(7,1.0),(14,.72),(20,.20)]
        gj=lambda j,w:max(g*w,.0065) if j in(21,0) else g*w
        for j,w in A: q,T,nn=cam[j]; V.append(q+nn*gj(j,w))
        for j,w in A[::-1]: q,T,nn=cam[j]; V.append(q-nn*gj(j,w))
        R+=[rec]*10; K+=[-1]*10
    C+=[(10*i+k,10*i+(k+1)%10,10*i+10+(k+1)%10,10*i+10+k) for i in range(m-1) for k in range(10)]
    for o in(0,10*(m-1)): C+=[(o+i,o+i+1,o+8-i,o+9-i) for i in range(4)]
    for n_,(t,L,f) in enumerate(zip(d["picos"],d["lp"],lp)):
        f=max(.08,f); cam,sd,up,dr=_camino(c,t,p); ab=(t-.30)*34+(12 if n_==len(d["picos"])-1 else 0); dr=Matrix.Rotation(math.radians(ab),3,"Z")@dr; sd=up.cross(dr).normalized(); q,T,nn=cam[9]; r0=q.copy(); k0=len(V); N=18; cu=-34 if c=="up" else -22; pts=[]
        e=math.degrees(math.asin(max(-1,min(1,T.dot(up))))); bajo=n_==len(d["picos"])-1 and c=="up"
        if bajo: e=2                                                    # el del rabillo sale mas bajo y hacia fuera
        for j in range(N+1): a=math.radians(e-8+(46 if bajo else 30 if c=="up" else 14)*(j/N)); T2=dr*math.cos(a)+up*math.sin(a); pts.append((q.copy(),T2)); q=q+T2*(L/N)
        for j,w in((0,1.15),(6,1.0),(12,.66),(18,.16)):
            q2,T2=pts[j]; n2=T2.cross(sd).normalized()
            for y,z in((-1,-1),(1,-1),(1,1),(-1,1)): V.append(r0+((q2-r0)+sd*(y*d["wp"]*w)+n2*(z*d["wp"]*.62*w))*f); R.append(r0); K.append(n_)
        for j in range(3): C+=[(k0+4*j+k,k0+4*j+(k+1)%4,k0+4*j+4+(k+1)%4,k0+4*j+4+k) for k in range(4)]
        C+=[(k0,k0+1,k0+2,k0+3),(k0+12,k0+13,k0+14,k0+15)]
    return V,C,R,K
def _clv(o,F,n,ex,vs):                                                    # un controlador por clave
    k=o.data.shape_keys.key_blocks[n]; k.slider_min,k.slider_max=-2,4; d=k.driver_add("value").driver; d.type="SCRIPTED"
    for v_,q in vs: v=d.variables.new(); v.name=v_; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path=f'key_blocks["{q}"].value'
    d.expression=ex
def mueve_pestana(F,o):                                                   # el alto manda sobre lo demas: a -1 no queda ni rastro
    sk=o.data.shape_keys; sk.animation_data and sk.animation_data_clear(); h="p_alto_sup" if "-up" in o.name else "p_alto_inf"
    for q in(*MODOS,*AJ): _clv(o,F,q,"k*min(1,1+h)",(("k",q),("h",h)))
    for q in MODOS: _clv(o,F,q+".pico","k*(1+l)*min(1,1+h)",(("k",q),("l","p_picos"),("h",h)))
    _clv(o,F,"alto","h",(("h",h),)); _clv(o,F,"largo.pico","(1+l)*min(1,1+h)-1",(("l","p_picos"),("h",h)))
    # ojo muy abierto: el parpado se mete bajo la piel y las pestanas se quedan en el borde visible (giran hacia atras lo que sobra)
    _clv(o,F,"abre","0*r",()); v=sk.animation_data.drivers[-1].driver.variables.new(); v.name="r"; t=v.targets[0]; t.id=o.parent; t.data_path="rotation_euler[1]"      # la calcula limites.pestana_abierta sobre la piel de cada personaje
def pestanas(F,col,per,mt):
    """per: dueno ('base' o el personaje)"""
    out=[]
    for c in("up","low"):
        l0=LP0[c]; V,C,R,K=_pest(c,PB0,l0); dif=lambda p,l:[b-a for a,b in zip(V,_pest(c,p,l)[0])]; Z={}; lk="lu" if c=="up" else "ll"; cero=_pest(c,PB0,[0]*len(l0))[0]
        for n,M in MODOS.items():
            p={**PB0,**M[c]}; Z[n]=dif(p,l0)                              # la masa cambia y el pico viaja con ella
            Z[n+".pico"]=[b-a for a,b in zip(_pest(c,p,l0)[0],_pest(c,p,M[lk])[0])]
        for n,M in AJ.items(): Z[n]=[x*2 for x in dif({k:PB0[k]+.5*M.get(k,0) for k in PB0},l0)]
        # alto: crece desde el filo; a -1 la masa se recoge dentro del parpado
        med=_pest(c,{**PB0,"esc":1.5},l0)[0]; nb=15*10; Z["alto"]=[(v-r) if i<nb else (b-v)*2 for i,(v,r,b) in enumerate(zip(V,R,med))]
        Z["largo.pico"]=[a-b for a,b in zip(V,cero)]
        Z["abre"]=[Vector((0,0,0)) for v in V]
        for L,s in(("L",1),("R",-1)):
            nm=f"{per}_lash-{c}.{L}"; old=bpy.data.objects.get(nm)
            if old: d_=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(d_)
            M_=lambda v:Vector((v.x,v.y*s,v.z)); bm=bmesh.new(); llen=_pest(c,PB0,[1]*len(l0))[0]; vs=[bm.verts.new(M_(v)) for v in llen]; [bm.faces.new([vs[i] for i in f]) for f in C]
            for f in bm.faces: f.smooth=True
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])            # normales con los picos fuera; luego se recogen
            for v,x in zip(vs,V): v.co=M_(x)
            me=bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.materials.append(mt)
            o=bpy.data.objects.new(nm,me); col.objects.link(o); o.parent=bpy.data.objects[f"{per}_lid-{c}.{L}"]
            m=o.modifiers.new("Subdivisión","SUBSURF"); m.levels=m.render_levels=2; o.shape_key_add(name="Basis",from_mix=False)
            for n,X in Z.items():
                k=o.shape_key_add(name=n,from_mix=False); k.value=0
                for i,x in enumerate(X): k.data[i].co=M_(V[i]+x)
            mueve_pestana(F,o); out.append(o)
    return out
