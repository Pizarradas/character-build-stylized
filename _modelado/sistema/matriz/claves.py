# Controles de la plantilla. ET: {indice: (etiqueta, lado)}
VS=[x.co.copy() for x in F.data.vertices]
def parte(t):
    """('nariz',col,fila) | ('fosa',anillo,esquina) | ('boca',anillo,k) | ('fondo',0,k)"""
    if t[:3]=="mf_": return ("fondo",7,int(t[3:]))
    if t[0]=="m": a,k=t[1:].split("_"); return ("boca",int(a),int(k))
    if t[0]=="n": return ("fosa",int(t[1]),int(t[2]))
    c,f=t[0],t[1:]
    if f=="t0": return ("nariz","0" if c=="g" else c,0,"0")
    if f=="ta": return ("nariz","a" if c=="g" else c,0,"a")
    if f=="b0": return ("nariz","0" if c=="g" else c,5,"0")
    if f=="ba": return ("nariz","a" if c=="g" else c,5,"a")
    return ("nariz",c,int(f),c)
PT={i:parte(t) for i,(t,s) in ET.items()}; IDX={tuple(x):i for i,x in ET.items()}
ESQ=("a4","gba","g5","g4")
VEC={}
for e in F.data.edges:
    for a,b in (e.vertices,tuple(e.vertices)[::-1]):
        if a not in PT and b in PT and PT[b][0]=='nariz' and PT[b][1]=='c': VEC.setdefault(a,(0,[]))[1].append(b)
def clave_i(n,fn,lo=-1,hi=1.5):
    """fn(indice, co con y>=0, parte) -> desplazamiento del lado izquierdo; las fosas siguen a sus esquinas"""
    k=F.shape_key_add(name=n,from_mix=False); k.slider_min,k.slider_max=lo,hi; D={}
    for i,(t,s) in ET.items():
        p=PT[i]
        if p[0]=="fosa": continue
        c=VS[i].copy(); c.y*=s; r=fn(i,c,p)
        if r: D[i]=Vector((r[0],r[1]*s,r[2]))
    for i,(t,s) in ET.items():
        p=PT[i]
        if p[0]!="fosa": continue
        r=fn(i,VS[i],p); e=[D.get(IDX[q,s],Vector()) for q in ESQ]; m=sum(e,Vector())/4; w=(.66,.56,.42)[p[1]]; D[i]=m+(e[p[2]]-m)*w
        if r: D[i]+=Vector((r[0],r[1]*s,r[2]))
    for i,(q,L_) in VEC.items(): D[i]=sum((D.get(j,Vector()) for j in L_),Vector())/len(L_)*.5      # la mejilla acompana a la nariz
    for i,d in D.items(): k.data[i].co=VS[i]+d
    return k
def nar(fn): return lambda i,c,p: fn(p[1],p[2],c,p[3]) if p[0]=="nariz" else None
cx=lambda c,d: d.get(c,0)
T3={"0":1,"a":1,"g":1,"b":.6,"c":0}
clave_i("r_nariz_ancha",nar(lambda c,f,v,h:(0,v.y*.50*(0,.1,.35,.8,1,1)[f]*(1 if c!="c" else .85),0)))
clave_i("r_nariz_larga",nar(lambda c,f,v,h:(.08*(0,0,.25,.9,1,.5)[f]*T3[c],0,-(0,0,.015,.055,.075,.06)[f]*(1 if c!="c" else .75))))
clave_i("r_nariz_corta",nar(lambda c,f,v,h:(-.05*(0,0,.3,.8,1,.6)[f]*T3[c],0,(-.04,-.03,.02,.07,.10,.10)[f]*(1 if c!="c" else .9))))
clave_i("r_nariz_aguilena",nar(lambda c,f,v,h:((.02,.07,.085,.02,-.01,0)[f]*cx(c,{"0":1,"a":.8,"g":.4}),0,(0,0,0,-.04,-.05,-.01)[f]*cx(c,{"0":1,"a":1,"g":.3}))))
clave_i("n_respingona",nar(lambda c,f,v,h:((0,-.02,-.045,-.01,-.005,0)[f]*cx(c,{"0":1,"a":1,"g":.4}),0,(0,0,0,.055,.075,.03)[f]*cx(c,{"0":1,"a":1,"g":.45,"b":.1}))))
clave_i("n_punta_bola",nar(lambda c,f,v,h:((0,0,-.01,.045,.04,0)[f]*cx(c,{"0":1,"a":1,"g":.5}),v.y*(0,0,0,.55,.6,.3)[f]*cx(c,{"a":1,"g":.45}),(0,0,0,.005,-.025,-.008)[f]*cx(c,{"0":1,"a":1,"g":.4}))))
clave_i("n_punta_fina",nar(lambda c,f,v,h:((0,0,0,.03,.025,0)[f]*cx(c,{"0":1,"a":1}),-v.y*(0,0,.2,.45,.42,.25)[f]*cx(c,{"a":1,"g":.8,"b":.3}),0)),-1,1)
clave_i("n_aletas",nar(lambda c,f,v,h:((0,0,0,.01,.03,.01)[f]*cx(c,{"b":1,"g":-.6}),(0,0,0,.02,.045,.035)[f]*(cx(h,{"b":1,"c":.8}) if h==c else 0),(0,0,0,0,.015,0)[f]*cx(c,{"b":1}))))
clave_i("n_fosas",lambda i,c,p:((VS[i].x-.835)*.45,(abs(VS[i].y)-.085)*.55,.006) if p[0]=="fosa" else ((0,.016,.010) if p[0]=="nariz" and p[1]=="b" and p[2] in(4,5) and p[3]=="b" else None))
clave_i("n_puente_alto",nar(lambda c,f,v,h:((.05,.07,.055,.01,0,0)[f]*cx(c,{"0":1,"a":.9,"g":.5,"b":.35 if f==0 else .1,"c":.15 if f==0 else 0}),0,0)))
clave_i("n_puente_ancho",nar(lambda c,f,v,h:(0,v.y*(.5,.6,.5,.15,0,0)[f]*(1 if c!="c" else .25),0)))
k=clave_i("n_torcida",nar(lambda c,f,v,h:(0,(0,.02,.045,.03,.01,0)[f]*cx(c,{"0":1,"a":1,"g":1,"b":.6}),0)))
for i,(t,s) in ET.items():                                                # torcida: los dos lados van al mismo
    if s<0: d=k.data[i].co-VS[i]; k.data[i].co=VS[i]+Vector((d.x,-d.y,d.z))
def plano(i,p):                                                           # la fosa, a ras de la piel
    s=ET[i][1]; e=[VS[IDX[q,s]] for q in ESQ]; m=sum(e,Vector())/4; w=(.66,.40,.16)[p[1]]; return m+(e[p[2]]-m)*w
def sinf(i,c,p):
    if p[0]!="fosa": return None
    d=plano(i,p)-VS[i]; return (d.x,d.y*ET[i][1],d.z)
clave_i("n_sin_fosas",sinf,0,1)
# nariz de bola: posiciones absolutas sobre una esfera que nace de la cara
CB,RB=Vector((.80,0,-.545)),.180
def bola(i,c,p):
    if p[0]!="nariz": return None
    col,f,h=p[1:]; az={"0":0,"a":34,"g":68,"b":100}
    ruta={"0":0,"a":.35,"g":1,"b":1,"c":1}[h] if h in "0a" and col in "bc" else None
    if f==0 and col=="b": return None
    if f==1 and col=="b": return (0,-.004,0)
    if f<=1 and not(col=="c"):
        y={"0":0,"a":.022,"g":.048,"b":.078}[h if h in "0a" else col]; z=((-.235,-.32)[f] if col in "0ag" else (-.19,-.31)[f])
        alt={"0":(.030,.066),"a":(.026,.056),"g":(.014,.030),"b":(.006,.004)}[h if h in "0a" else col][f]; q=Vector((sx(y,z)+alt,y,z))
    elif col=="c":
        if h in "0a" or f==0: 
            if f<5: return None
            q=Vector((sx(.06,-.715)+.004,c.y*.75,-.728))
        else:
            if f<3: return None
            y,z=((0,0),(.095,-.30),(.135,-.405),(.172,-.52),(.160,-.635),(.105,-.715))[f]; q=Vector((sx(y,z)+.002,y,z))
    else:
        el=math.radians((0,0,50,10,-28,-60)[f]); a=math.radians(az[h if h in "0a" else col])
        if col=="b" and h in "0a": el=math.radians(-84); a=math.radians(az[h])
        q=CB+RB*Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)))
        if col=="b" and h in "0a": q=CB+RB*Vector((-.18,{"0":0,"a":.30}[h],-.96))
        if col=="b" and h=="b" and f==5: q=CB+RB*Vector((-.15,.62,-.76))
    return tuple(q-c)
kb_=clave_i("n_bola",bola,0,1.1)
# n_bola ya cierra las fosas: no hace falta sumarle n_sin_fosas
for i,p in PT.items():
    if p[0]=="fosa":
        s=ET[i][1]; e=[kb_.data[IDX[q,s]].co for q in ESQ]; m=sum(e,Vector())/4; w=(.66,.40,.16)[p[1]]; x=m+(e[p[2]]-m)*w; d=x-CB; kb_.data[i].co=CB+d.normalized()*RB*(.984,.976,.974)[p[1]]
# puente de la bola: relajar las filas altas para que no se plieguen al encoger
VEC_A={}
for e in F.data.edges:
    for q,r_ in (e.vertices,tuple(e.vertices)[::-1]): VEC_A.setdefault(q,[]).append(r_)
_alto=[i for i,p in PT.items() if p[0]=="nariz" and (p[1]!="c" or p[2]>=0) and VS[i].z>-.46 and (kb_.data[i].co-CB).length>RB*1.03]
for _ in range(60):
    _n={i:sum((kb_.data[j].co for j in VEC_A[i]),Vector())/len(VEC_A[i]) for i in _alto}
    for i,q in _n.items(): kb_.data[i].co=kb_.data[i].co.lerp(q,.5)
# labios: piezas sueltas (labios.py). En la cara estas claves son solo mandos: la piel no se mueve
for n_,a_,b_ in (("r_labios_gruesos",-1.1,.7),("b_labio_superior",-1.1,.7),("b_labio_inferior",-1.1,.7),("l_volumen",-1,1.5),("l_arco",-1,1.5),("l_ancho",-1,1),("l_corazon",-1,1.5),("l_arista",-2,1),("l_canto",-1,1.5),("l_morrito",-1,1.5),("l_comisura",0,1.5),("d_alto",-1,1.5),("d_dentro",0,1),("lengua_fuera",0,1.2),("lengua_arriba",-.5,1.2),("pm_fina",0,1),("pm_gato",0,1.2),("pm_muneca",0,1.2),("pm_picos",0,1.2),("pm_abanico",0,1.2),("p_alto_sup",-1,1),("p_alto_inf",-1,1),("p_rabillo",-.6,1.2),("p_vuelo",-.6,1.2),("p_picos",-1,1),("p_tramo_inf",-1,1),("o_relleno",-1,1.5),("o_parpado",-.5,1.2),("o_bolsa",-.5,1.5)): clave_i(n_,lambda i,c,p:None,a_,b_)
clave_i("b_linea",lambda i,c,p:(0,0,(.010 if p[2]<5 else -.010)*max(0,1-(c.y/(.222*EB))**4)*(1 if p[1]>3 else .6)) if p[0]=="boca" and p[1] in(3,4,5) and p[2]!=5 else None,-.4,1.5)
def incl(s0):
    pass
k=F.shape_key_add(name="b_inclinada",from_mix=False); k.slider_min,k.slider_max=-1.5,1.5
for i,x in enumerate(VS):
    if i in PT and PT[i][0] in("boca","fondo"): w={1:.45}.get(PT[i][1],1); z=x.z+.20*x.y*w; k.data[i].co=Vector((x.x+(sx(x.y,z)-sx(x.y,x.z)),x.y,z))

# ---------- expresion y rasgos: antes se creaban en cada personaje, ahora viven en la plantilla
MASC={"0":0,"a":0,"g":0,"b":.45,"c":.85}
def clave(o,n,f,lo=-1,hi=1.5):
    k=o.shape_key_add(name=n,from_mix=False); k.slider_min,k.slider_max=lo,hi
    for i,co in enumerate(VS):
        d=f(co.copy())
        if not d: continue
        w=1; p=PT.get(i)
        if n not in("r_cara_corta",) and p: w=MASC[p[3]] if p[0]=="nariz" and p[1]!="c" else .85 if p[0]=="nariz" else 0 if p[0]=="fosa" else 1
        if n=="r_ojos_grandes": w=(.12 if p[1]!="c" else .35)*(p[3] in "bc") if p and p[0]=="nariz" else w*ss(abs(co.y),.10,.27)
        k.data[i].co=co+Vector(d)*w
    return k
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
ga=lambda y,z,cy,cz,sy,sz: math.exp(-((y-cy)/sy)**2-((z-cz)/sz)**2)
def desliza(c,dy,dz,dx=0):                        # mueve siguiendo la curva de la cabeza
    return (sx(c.y+dy,c.z+dz)-sx(c.y,c.z)+dx,dy,dz)
fr=lambda c: ss(c.x,-.1,.25)
LZ=-.91
def lado(s,f):
    def g(c):
        y=c.y*s
        if y<-.001 or fr(c)==0: return None
        r=f(Vector((c.x,y,c.z)))
        if not r: return None
        m=ss(y,0,.09) if y<.09 else 1
        return (r[0]*m,r[1]*s*m,r[2]*m)
    return g
GIRO=1.0
for s,L in ((1,"L"),(-1,"R")):
    def com(c):
        w=(min(1,c.y/(.215*EB))**2)*math.exp(-(max(0,c.y-.22*EB)/.13)**2-((c.z+.905)/.14)**2); g_=math.exp(-(((c.y-.215*EB)/.085)**2+((c.z+.9095)/.085)**2))      # alrededor de la comisura la piel gira con la boca: asi no se pliega
        return desliza(c,.045*w-GIRO*(c.z+.9095)*g_,.125*w+GIRO*max(0,c.y-.215*EB)*g_,-.015*w) if w>.01 or g_>.01 else None
    def mej(c):
        w=ga(c.y,c.z,.38,-.60,.17,.15); return (.055*w,0,.045*w) if w>.01 else None
    def cej(c):
        w=ga(c.y,c.z,.33,.10,.22,.11); return desliza(c,0,.07*w) if w>.01 else None
    def cen(c):
        w=ga(c.y,c.z,.16,.07,.13,.11); return (.035*w,-.03*w,-.06*w) if w>.01 else None
    for n,f in (("comisura",com),("mejilla",mej),("ceja",cej),("ceno",cen)): clave(F,f"{n}.{L}",lado(s,f))
def abre(c):
    if fr(c)==0: return None
    y=abs(c.y)
    if c.z>LZ:
        w=.22 if (y>.17 and c.z<-.86 and y<.32) else 0
    else:
        t=ss(-c.z,.91+.06,1.25); w=(1-t)*max(0,1-(y/.31)**2)+t*.85*math.exp(-(y/.55)**2)
    w*=fr(c); return (-.05*w,0,-.24*w) if w else None
clave(F,"mandibula",abre,0,1.5)
boca=lambda c: fr(c)*ga(c.y,c.z,0,-.91,.42,.16)
# ancho de la boca: se desliza por el arco de la cara y la mejilla acompana, asi caben bocas diminutas y enormes
_SA={}
def _arco(z):
    z=round(z,3)
    if z not in _SA: ys=np.linspace(0,.75,151); xs=np.array([sx(float(y),z) for y in ys]); _SA[z]=(ys,np.concatenate([[0],np.cumsum(np.hypot(np.diff(ys),np.diff(xs)))]))
    return _SA[z]
SC_=float(np.interp(.172,*_arco(LZ)))
_gy,_gz=[a.ravel() for a in np.meshgrid(np.linspace(0,.45,19),np.linspace(-1.25,-.74,18))]
_bq=lambda y,z:np.stack([y**(2*i)*(z-LZ)**j for i in range(3) for j in range(4-i)],-1)
_cq=np.linalg.lstsq(_bq(_gy,_gz),np.array([sx(float(a),float(b)) for a,b in zip(_gy,_gz)]),rcond=None)[0]
lisa=lambda y,z:float(_bq(np.array(y),np.array(z))@_cq)                  # la misma cara sin el canto del centro ni ondas
def ancho(c,A,dx=0,alisa=0,piel=True):
    """A: recorrido de la comisura por el arco (+ ancha, - estrecha)"""
    if fr(c)==0: return None
    dz=c.z-LZ; v=(1-ss(dz,.08,.21))*(1-ss(-dz,.10,.34))*fr(c)
    if v<.004: return None
    ys,s_=_arco(c.z); y=abs(c.y); s0=float(np.interp(y,ys,s_)); f=min(1,s0/SC_)*(1-ss(s0,SC_,.80)); y1=float(np.interp(s0+A*f*v,s_,ys))
    if alisa:                                              # al estrechar, la piel se junta: las ondas se afilarian
        q=alisa*v*(1-ss(y,.28,.45)); dx_=(sx(y1,c.z)-sx(y,c.z))*(1-q)+q*(lisa(y1,c.z)-(c.x if piel else sx(y,c.z)))
    else: dx_=sx(y1,c.z)-sx(y,c.z)
    return (dx_+dx*math.exp(-(y/.2)**2)*v,(y1-y)*(1 if c.y>=0 else -1),0)
_MB={tuple(round(q,5) for q in VS[i]) for i,p in PT.items() if p[0] in("boca","fondo")}
clave(F,"boca_estrecha",lambda c:(lambda d:d and tuple(x/1.3 for x in d))(ancho(c,-.109,.026,1,tuple(round(q,5) for q in c) not in _MB)),0,1.4)
# rasgos
clave(F,"r_ojos_grandes",lambda c:(lambda w,s:desliza(c,(c.y-.345*s)*.22*w,(c.z+.18)*.22*w))(fr(c)*math.exp(-(((abs(c.y)-.345)/.36)**4+((c.z+.18)/.38)**4)),1 if c.y>0 else -1) if abs(c.y)>.05 and fr(c)*math.exp(-(((abs(c.y)-.345)/.36)**4+((c.z+.18)/.38)**4))>.02 else None)
jaw=lambda c: ss(-c.z,.45,1.0)*ss(c.x,-.7,.0)
clave(F,"r_mandibula_ancha",lambda c:(0,c.y*.34*jaw(c)*ss(abs(c.y),.12,.45),-.03*jaw(c)) if jaw(c) else None)
clave(F,"r_barbilla",lambda c:(.09*ss(-c.z,1.0,1.3)*fr(c),-c.y*.25*ss(-c.z,.95,1.3)*fr(c),-.20*ss(-c.z,.98,1.35)*fr(c)) if c.z<-.95 else None)
clave(F,"r_pomulos",lambda c:(lambda w:(.07*w,math.copysign(.05*w,c.y),0))(ga(abs(c.y),c.z,.47,-.52,.15,.13)) if fr(c) else None)

clave_i("labio_sup",lambda i,c,p:(0,0,.06*max(0,1-(c.y/(.225*EB))**2)) if p[0]=="boca" and p[1]>1 and p[2]<5 else None,-1,1)
clave(F,"r_cara_corta",lambda v:(0,v.y*.05*ss(-v.z,.3,.9),.24*(.8*min(1,(-v.z-.5)/.85)+.2*ss(-v.z,.5,1.35))) if v.z<-.5 else None)
clave(F,"r_mejillas",lambda v:(lambda w:(.06*w,math.copysign(.09*w,v.y),0))(ga(abs(v.y),v.z,.47,-.74,.20,.24)) if fr(v) else None)
clave(F,"r_arco_cejas",lambda v:(.07*ga(abs(v.y),v.z,.28,.08,.28,.10)*fr(v),0,-.015*ga(abs(v.y),v.z,.28,.08,.28,.10)) if fr(v) else None)
clave(F,"r_papada",lambda v:(lambda w:(.02*w,math.copysign(.05*w,v.y),-.08*w))(ga(abs(v.y),v.z,.40,-1.06,.16,.16)) if v.x>-.3 else None)
clave(F,"r_boca_ancha",lambda c:(lambda d:d and tuple(x/2 for x in d))(ancho(c,.112)),-1,4)

# mandibula: el labio de abajo baja y la comisura acompana, sin escalon
km=F.data.shape_keys.key_blocks["mandibula"]
for i,p in PT.items():
    if p[0] not in("boca","fondo"): continue
    r,kk=p[1],p[2]; u=min(1,abs(VS[i].y)/({1:.341,2:.24,3:.224,6:.19,7:.17}.get(r,.215)*EB))
    if p[0]=="fondo": km.data[i].co=VS[i]+Vector((-.36,0,-.17)); continue      # al abrir, el fondo se va hacia la garganta: sitio para la lengua
    elif kk<=5: w=.36*u**2.6*(.35 if r==1 else 1)
    else: w=.36+.64*(1-u*u)**.6; w*=.88 if r==1 else 1
    km.data[i].co=VS[i]+Vector((-.045*w,-.02*u*w*ET[i][1],-.24*w))
# correctores de la comisura (los activa vinculos de acople.py): su recorrido se adapta al ancho y al bajar no pellizca
def _campo(W,sube,fuera,sy,sz,est):
    def f(c,s):
        if fr(c)==0: return Vector()
        p=c.copy(); d=ancho(c,-.084) if est else None
        if d: p+=Vector(d)
        y=p.y*s
        if y<=0: return Vector()
        g=min(1,y/W)**2*math.exp(-(max(0,y-W)/sy)**2-((p.z-LZ)/sz)**2)*fr(c)
        return Vector((sx(y+fuera*g,p.z+sube*g)-sx(y,p.z),s*fuera*g,sube*g)) if g>.004 else Vector()
    return f
_KB=F.data.shape_keys.key_blocks
for s,L in ((1,"L"),(-1,"R")):
    D0=[_KB["comisura."+L].data[i].co-x for i,x in enumerate(VS)]
    for n,f,g in (("comisura_estrecha",_campo(.10,.055,.024,.15,.14,True),1),("comisura_baja",_campo(.172,.110,.035,.17,.15,False),-1)):
        k=F.shape_key_add(name=f"{n}.{L}",from_mix=False); k.slider_min,k.slider_max=-2,2
        for i,x in enumerate(VS):
            w=MASC[PT[i][3]] if i in PT and PT[i][0]=="nariz" else 0 if i in PT and PT[i][0]=="fosa" else 1
            k.data[i].co=x+(f(x,s)*w-D0[i])*g
k=F.shape_key_add(name="mandibula_estrecha",from_mix=False); k.slider_min,k.slider_max=0,2      # boca pequena: se abre menos, redonda y no en pico
for i,x in enumerate(VS):
    q=PT.get(i,("",)); k.data[i].co=x-(_KB["mandibula"].data[i].co-x)*(.38 if q[0] in("boca","fondo") and q[1]>1 else .28 if q[0]=="boca" else 0)
# boca sin labios: cierra la ranura y deja una linea limpia
def _sella(i,c,p):
    if p[0]!="boca" or p[1] not in(2,3,4,5): return None
    r=p[1]; up=p[2]<5; W=max(abs(VS[j].y) for j,q in PT.items() if q[0]=="boca" and q[1]==r); h=math.sqrt(max(0,1-(c.y/W)**2)); z=-.9095+{2:(.030,-.032),3:(.0045,-.0045),4:(.0005,-.0005),5:(.004,-.004)}[r][0 if up else 1]*h*(p[2]!=5)
    return (sx(c.y,z)+{2:.012,3:.010,4:-.003-.009*h,5:-.06}[r]-c.x,0,z-c.z)
clave_i("b_sellada",_sella,0,1)
for k in F.data.shape_keys.key_blocks[1:]: k.value=0      # Blender 5.2 crea las claves con valor 1

# gestos exagerados: cada medio labio por su cuenta, boca a un lado y nariz arrugada. A 0 no cambian nada
def _gesto(n,f,lo,hi):
    k=F.shape_key_add(name=n,from_mix=False); k.slider_min,k.slider_max=lo,hi
    for i,co in enumerate(VS):
        p=PT.get(i); m=1
        if p and p[0]=="fosa": continue
        if p and p[0]=="nariz": m=MASC[p[3]] if p[1]!="c" else .85
        d=f(co,p) if fr(co)>0 else None
        if d: k.data[i].co=co+Vector(d)*m*fr(co)
def _medio(s,arriba):
    z1=1 if arriba else -1
    def f(c,p):
        y=c.y*s; w=math.exp(-((y-.10*EB)/(.135 if y<.10*EB else .11))**2); dz=(c.z-LZ)*z1; g=math.exp(-(max(0,dz-.03)/.15)**2)
        if p and p[0] in("boca","fondo"):
            q=p[2]; mio=(q<5) if arriba else (q>5); w*=(.30 if q==5 else 1 if mio else 0)*(g if p[1]==1 else 1)
        else: w*=g if dz>0 else 0
        b=ga(y,c.z,.25,-.70,.09,.12) if arriba else 0                     # el pliegue junto a la nariz se abulta
        if w<.01 and b<.01: return None
        a=(.115 if arriba else -.105)*w; return (sx(c.y,c.z+a)-sx(c.y,c.z)+.012*w+.030*b,0,a+.030*b)
    return f
for s,L in((1,"L"),(-1,"R")):
    _gesto("labio_alza."+L,_medio(s,True),0,1.5); _gesto("labio_baja."+L,_medio(s,False),0,1.5)
    _gesto("arruga."+L,lambda c,p,s=s:(lambda w:(.030*w,0,.065*w) if w>.01 else None)(ga(c.y*s,c.z,.14,-.50,.12,.15)),0,1.5)
_gesto("boca_lado",lambda c,p:(lambda w:desliza(c,.10*w,0) if w>.01 else None)(ga(c.y,c.z,0,-.93,.40,.20)),-1.5,1.5)

# la boca se abre tambien por los lados: la comisura se separa del centro y los labios se despegan junto a ella (de ovalo vertical a boca entera)
# abertura.* es la forma y la mueve acople.py segun la mandibula; boca_lados.* es el mando para pedir mas a un lado u otro
def _abertura(s):
    def f(c,p):
        y=c.y*s; me_=ss(y,-.07,.07)                                        # en el centro, mitad cada lado: sin pico
        if me_<=0: return None
        b=p and p[0] in("boca","fondo"); k=p[2] if b else 5; d=ancho(c,.085); q=Vector(d) if d else Vector()
        u=abs(y)/(.215*EB); g=math.exp(-((u-.60)/.37)**2); g5=max(g,.80) if u<.6 else g      # donde se despegan: cerca de la comisura, no en el centro
        if b and p[0]=="boca": z=(.052*max(0,1-.8*u*u) if k<5 else -.078*(max(g,.72) if u<.6 else g) if k>5 else -.012*g)*((.8 if k<5 else 1) if p[1]==1 else 1)      # el borde de fuera baja igual que el de dentro: el labio no se aplasta
        else: e=c.z-LZ; z=(.034*math.exp(-((e-.11)/.10)**2)-.062*math.exp(-((min(0,e+.15))/.17)**2)*ss(-e,.02,.12))*math.exp(-(max(0,abs(y)-.16)/.14)**2) if not b else 0
        q.z+=z; q*=me_; return q if q.length>5e-4 else None
    return f
for s,L in((1,"L"),(-1,"R")):
    _gesto("abertura."+L,_abertura(s),0,2); k=F.shape_key_add(name="boca_lados."+L,from_mix=False); k.slider_min,k.slider_max=-1,1.5
for k in F.data.shape_keys.key_blocks[1:]: k.value=0
