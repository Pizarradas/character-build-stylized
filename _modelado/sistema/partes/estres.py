# Prueba de estres: las mismas poses al limite para cualquier personaje. Cada pose dura 10 fotogramas: 4 para llegar y 6 sostenida.
ESTRES_=[("Reposo",{},{}),
 ("Ojos cerrados",dict(up=-14,low=-12),{}),
 ("Medio párpado",dict(up=4,low=-16),{}),
 ("Ojos de susto",dict(up=70,low=-70,iris=.6,parpado=.93,int=1.6,ext=.6,arco=.5),{}),
 ("Mira a su izquierda",dict(yaw=28),{}),("Mira a su derecha",dict(yaw=-28),{}),("Mira arriba",dict(pitch=20,up=45),{}),("Mira abajo",dict(pitch=-20,up=10),{}),
 ("Cejas arriba",dict(int=1.9,ext=1.6,arco=1),{}),("Ceño",dict(int=-1.1,ext=.6,ceno=1.3,up=14,low=-26,roll=-12),{}),("Una ceja",{"int.L":1.3,"ext.L":1.2,"arco.L":1,"int.R":-1,"ext.R":0,"ceno.R":1.2},{}),
 ("Grito",dict(mandibula=1.4,labio_sup=.3,labio_alza=.3,labio_baja=.4,l_comisura=1),{}),("O pequeña",dict(mandibula=.8,boca_estrecha=1.2,l_comisura=.6),{}),
 ("Sonrisa cerrada",dict(comisura=1.2,mejilla=1.1,low=-22),{}),("Risa",dict(comisura=1.15,mejilla=1.2,mandibula=.75,labio_sup=.5,low=-16,up=20),{}),
 ("Boca triste",dict(comisura=-1,int=1,ext=-.7,up=14),{}),("Dientes apretados",dict(labio_alza=1.1,labio_baja=1.1,comisura=-.2),{}),
 ("Boca torcida",dict(boca_lado=1.2,b_inclinada=1,**{"labio_alza.L":.9,"labio_baja.R":.8}),{}),("Beso",dict(boca_estrecha=1.3,l_morrito=1),{}),("Nariz arrugada",dict(arruga=1.4,labio_alza=.7,mejilla=.8,ceno=1),{}),
 ("Gira a su izquierda",{},dict(cabeza=[35,0,0],cuello=[12,0,0])),("Gira a su derecha",{},dict(cabeza=[-35,0,0],cuello=[-12,0,0])),
 ("Barbilla al pecho",{},dict(cabeza=[0,22,0],cuello=[0,10,0])),("Cabeza atrás",{},dict(cabeza=[0,-22,0],cuello=[0,-10,0])),
 ("Ladea a la derecha",{},dict(cabeza=[0,0,20],cuello=[0,0,8])),("Ladea a la izquierda",{},dict(cabeza=[0,0,-20],cuello=[0,0,-8])),
 ("Todo a la vez",dict(mandibula=1.3,labio_alza=.4,labio_baja=.4,l_comisura=1,comisura=.6,up=60,low=-60,int=1.6,ext=1,yaw=20),dict(cabeza=[28,-12,12],cuello=[8,-6,4],torso=[6,-4,3],estira=1.06)),
 ("Grito ancho",dict(mandibula=1.2,boca_lados=1,labio_alza=.35,comisura=.3,up=50,low=-50,int=1,ext=.6),{}),("Mueca",dict(labio_alza=.7,labio_baja=.7,boca_lados=1.3,comisura=.2,low=-24,ceno=.6),{}),
 ("Boca abierta a un lado",{"mandibula":.8,"boca_lados.L":1.3,"comisura.L":.5,"low":-20},{})]
def estres(n,c,inicio=301):
    """guarda la prueba en la linea de tiempo desde `inicio`; devuelve {pose: fotograma}"""
    toca={k for _,g,_ in ESTRES_ for k in g}; cero=dict(cabeza=(0,0,0),cuello=(0,0,0),torso=(0,0,0),estira=1,sube=0); L=[]
    for i,(nom,g,h) in enumerate(ESTRES_):
        a=inicio+10*i+(4 if i else 0); b=inicio+10*i+9; L.append((nom,a-inicio))
        for f in(a,b): aplica(n,c,g,1.0,f,toca); postura(n,f,None,**{**cero,**h})
    bpy.data.objects[n+"_root"]["estres"]=json.dumps(dict(inicio=inicio,fin=b,compases=L)); return {k:inicio+f for k,f in L}
