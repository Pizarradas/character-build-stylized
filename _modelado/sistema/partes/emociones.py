# Emociones: receta de actuacion de cada una (cara, cuerpo, mirada y tiempo) y el boceto de una toma con los 12 principios ya puestos.
# Escritas sobre los rasgos de `vera`; en otro personaje las adapta P.ensayo.
# cara: controles de gesto | cabeza y torso: [giro, cabeceo, ladeo] | mira: [giro, cabeceo] de los ojos respecto al frente | entra: fotogramas del cambio | avisa: fotogramas de anticipacion | manda: lo que se mueve primero | estira: hacia donde va el cuerpo
EMOCIONES_={
 "calma":dict(cara=dict(up=30,low=-34,comisura=.12,**{"arco.L":.35}),cabeza=[3,1,3],torso=[1,0,0],mira=[0,0],entra=8,avisa=3,manda="parpados",estira=1.0),
 "alegria":dict(cara={"up":28,"low":-20,"int.L":.6,"int.R":.3,"ext.L":.6,"ext.R":.35,"arco.L":.7,"arco.R":.45,"comisura.L":1.1,"comisura.R":.9,"mejilla":1,"mandibula":.4,"labio_sup":.35},cabeza=[5,-6,7],torso=[2,-3,2],mira=[0,0],entra=4,avisa=5,manda="cejas",estira=1.04),
 "tristeza":dict(cara={"up":21,"low":-32,"int.L":1.2,"int.R":.95,"ext":-.6,"comisura.L":-.45,"comisura.R":-.65,"labio_baja":.1},cabeza=[-5,11,-7],torso=[-2,5,-2],mira=[-6,-9],entra=11,avisa=4,manda="ojos",estira=.985),
 "miedo":dict(cara={"up":64,"low":-66,"int.L":1.5,"int.R":1.2,"ext":.3,"ceno":.5,"iris":.45,"ojo":1.3,"mandibula":.22,"boca_lados":.7,"labio_baja":.3,"comisura":-.3},cabeza=[-7,-6,5],torso=[-3,-5,1],mira=[0,0],entra=3,avisa=4,manda="ojos",estira=1.04),
 "ira":dict(cara={"up":22,"low":-42,"roll":-11,"int.L":-1.3,"int.R":-1.0,"ext":.5,"ceno":1.2,"arruga.L":.9,"arruga.R":.5,"labio_alza.L":.7,"labio_alza.R":.4,"labio_baja":.5,"mandibula":.08},cabeza=[4,10,4],torso=[1,6,0],mira=[0,0],entra=4,avisa=6,manda="cejas",estira=1.03),
 "asco":dict(cara={"up":15,"low":-18,"int.L":-.7,"int.R":-.3,"ext":.2,"ceno":.8,"arruga.L":1.3,"arruga.R":.6,"labio_alza.L":.8,"labio_alza.R":.25,"comisura":-.4,"mejilla":.4},cabeza=[-13,-5,-8],torso=[-5,-4,-2],mira=[0,0],entra=5,avisa=4,manda="boca",estira=.98),
 "sorpresa":dict(cara={"up":60,"low":-60,"int.L":1.6,"int.R":1.25,"ext":.8,"arco.L":.9,"arco.R":.6,"ojo":1.3,"iris":.2,"mandibula":.6,"boca_estrecha":.3},cabeza=[2,-9,5],torso=[0,-5,1],mira=[0,0],entra=3,avisa=5,manda="cejas",estira=1.06),
 "ternura":dict(cara={"up":19,"low":-24,"int.L":.95,"int.R":.7,"arco":.2,"comisura.L":.6,"comisura.R":.45,"mejilla":.5},cabeza=[5,4,11],torso=[1,3,3],mira=[0,0],entra=9,avisa=3,manda="parpados",estira=.99),
 "duda":dict(cara={"up":27,"low":-32,"int.L":1.1,"ext.L":.9,"arco.L":.8,"int.R":-.5,"ceno.R":.6,"comisura.L":-.1,"comisura.R":-.35,"boca_lado":.4},cabeza=[9,2,9],torso=[3,0,2],mira=[10,4],entra=6,avisa=4,manda="ojos",estira=1.0),
 "picardia":dict(cara={"up":21,"low":-26,"int.L":.8,"ext.L":.8,"arco.L":.8,"int.R":-.4,"comisura.L":1,"comisura.R":.3,"mejilla.L":.8,"mejilla.R":.3},cabeza=[-6,5,-8],torso=[-3,3,-2],mira=[0,0],entra=5,avisa=4,manda="ojos",estira=1.0),
 "orgullo":dict(cara={"up":17,"low":-34,"int.L":.2,"int.R":-.2,"ext.L":.8,"arco.L":.7,"arco.R":.3,"comisura.L":.45,"comisura.R":.2},cabeza=[7,-10,4],torso=[2,-5,1],mira=[0,-5],entra=7,avisa=5,manda="cabeza",estira=1.03),
 "verguenza":dict(cara={"up":17,"low":-28,"int.L":1.1,"int.R":.8,"ext":-.3,"comisura.L":.4,"comisura.R":.05,"labio_baja":.1,"mejilla":.4},cabeza=[-11,10,-8],torso=[-4,4,-3],mira=[-14,-8],entra=6,avisa=4,manda="ojos",estira=.98)}
def boceto_(nombre,compases,inicio):
    """compases: [(emocion, duracion[, fuerza[, nombre]])] -> dict de toma. Punto de partida: despues se corrige a mano y se quita lo que sobre"""
    r=lambda x,d=2:round(x,d)
    cara=[];cuerpo=[];con=[];CP=[];f=0; G={}; azul=[]; ant=None; Hp=[2,1,1]; Tp=[0,0,0]; dis=[]
    for e in (x[0] for x in compases):
        if e not in EMOCIONES_: raise ValueError(f"no hay emoción '{e}'; hay: {', '.join(EMOCIONES_)}")
    for i,x in enumerate(compases):
        e,dur=x[0],int(x[1]); q=float(x[2]) if len(x)>2 and x[2] is not None else (.2 if e=="calma" else .6); nm=x[3] if len(x)>3 else e.capitalize()
        M=EMOCIONES_[e]; av=M["avisa"] if i else 0; en=max(3,round(M["entra"]*(1.25-.4*q))); k=.55+.5*q; H=[r(v*k,1) for v in M["cabeza"]]; T_=[r(v*k,1) for v in M["torso"]]; minimo=av+en+4+8
        if dur<minimo: raise ValueError(f"«{nm}» necesita {minimo} fotogramas o mas: aviso {av}, cambio {en}, asiento 4 y pausa 8")
        G[e]=M["cara"]; fu=r(.65+.4*q); mi=dict(yaw=M["mira"][0],pitch=M["mira"][1]); CP.append(dict(f=f,nombre=nm,siente=e,fuerza=q,manda=M["manda"],nota=""))
        if not i:                                                         # empieza ya dentro de la primera emocion, no en una pose vacia
            cara.append(dict(f=0,g=e,fuerza=fu,mas=mi)); cuerpo.append(dict(f=0,cabeza=H,cuello=[r(v*.3,1) for v in H],torso=T_,estira=1,sube=0)); a=0; pe=0; g=0
        else:
            a=f+av; g=a+en; D=[h-p for h,p in zip(H,Hp)]; back=[r(p-.2*d,1) for p,d in zip(Hp,D)]; back[1]=r(back[1]+(2+4*q)*(1 if D[1]<=0 else -1),1); E1=r(1-.02-.035*q,3); E2=r(1+(M["estira"]-1)*k+.03*q,3)
            cuerpo.append(dict(f=f,cabeza=Hp2,cuello=[r(v*.3,1) for v in Hp2],torso=Tp,estira=1,sube=0))
            cuerpo.append(dict(f=a,cabeza=back,cuello=[r(v*.3,1) for v in back],torso=[r(t-.15*(b-t),1) for t,b in zip(Tp,T_)],estira=E1,sube=r(-.03*q,3)))
            if abs(H[0]-back[0])>=8: m=a+en//2; cuerpo.append(dict(f=m,cabeza=[r((back[0]+H[0])/2,1),r((back[1]+H[1])/2+3.5+.25*abs(H[1]-back[1]),1),r((back[2]+H[2])/2,1)]))      # el giro baja a mitad de camino: arco
            pasa=[r(b+(h-b)*1.12,1) for b,h in zip(back,H)]
            cuerpo.append(dict(f=g,cabeza=pasa,cuello=[r(v*.3,1) for v in pasa],torso=[r(v*1.08,1) for v in T_],estira=E2,sube=r((M["estira"]-1)*q,3)))
            cuerpo.append(dict(f=g+4,cabeza=H,cuello=[r(v*.3,1) for v in H],torso=T_,estira=1,sube=0))
            # la mirada sale antes que la cabeza y el parpado cierra el cambio de idea
            cara+= [dict(f=a-3,solo=["mirada"]),dict(f=a-1,solo=["mirada"],mas=mi)]
            N={"mirada":None}; lento=M["entra"]>=8
            cara+= [dict(f=f,g=ant,fuerza=fp,desfase=N)]
            cara+= [dict(f=a-1,solo=["parpados"],mas=dict(up=-14,low=-12)),dict(f=a+(1 if lento else 0),solo=["parpados"],mas=dict(up=-14,low=-12))]
            if lento: cara.append(dict(f=a+4,solo=["parpados"],g=e,fuerza=r(fu*.8)))
            elif q>=.75: cara.append(dict(f=a,solo=["cejas"],mas=dict(int=-.2,ceno=.7)))                                                      # aprieta la cara antes de estallar
            h=max(a+3,g-(1 if M["manda"] in("cejas","ojos","parpados") else 0)); cara+= [dict(f=h,g=e,fuerza=r(fu*1.14),mas=mi,desfase=N),dict(f=h+4,g=e,fuerza=fu,mas=mi,desfase=N)]
        fin=f+dur; con.append([a-1 if i else 0,fin+(compases[i+1:] and EMOCIONES_[compases[i+1][0]]["avisa"]-4 or 0),*M["mira"]])
        # pausa viva: la pose deriva un poco y, si es larga, parpadea
        Hp2=[r(H[0]+(1.4 if i%2 else -1.4),1),r(H[1]+1.2,1),r(H[2]*1.08,1)]; s=g+6
        while fin-s>58: s+=44+7*(i%3); cara+= [dict(f=s-2,solo=["parpados"],g=e,fuerza=fu),dict(f=s,solo=["parpados"],mas=dict(up=-14,low=-12)),dict(f=s+1,solo=["parpados"],mas=dict(up=-14,low=-12)),dict(f=s+4,solo=["parpados"],g=e,fuerza=fu)]
        if e in("miedo","ira") and q>=.6: dis.append([g+3,min(fin,g+20),r(.7*q)])
        Hp,Tp,ant,fp=Hp2,T_,e,r(fu*.94); f=fin
    cara.append(dict(f=f,g=ant,fuerza=fp,mas=mi,desfase={"mirada":None})); cuerpo.append(dict(f=f,cabeza=Hp2,cuello=[r(v*.3,1) for v in Hp2],torso=Tp,estira=1,sube=0)); cara.sort(key=lambda x:x["f"])
    return dict(nombre=nombre,de="vera",inicio=inicio,fin=f,contacto=con,tiembla=dis,desfase=dict(mirada=0,parpados=0,ojos=0,cejas=0,boca=1),gestos=G,cara=cara,cuerpo=cuerpo,compases=CP)
