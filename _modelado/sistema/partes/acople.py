# La nariz sigue los controles de su cara: mismo nombre de clave, un controlador por clave
def acopla(F,N):
    sk=N.data.shape_keys
    if sk.animation_data: sk.animation_data_clear()
    for k in sk.key_blocks[1:]:
        if k.name.startswith("abierta"): abre_labio(F,k); continue
        if k.name not in F.data.shape_keys.key_blocks: continue        # claves propias de la pieza 
        o=F.data.shape_keys.key_blocks[k.name]; k.slider_min,k.slider_max=o.slider_min,o.slider_max; k.value=o.value
        d=k.driver_add("value").driver; d.type="AVERAGE"; v=d.variables.new(); v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path=f'key_blocks["{k.name}"].value'

def separa_(F,L):
    """cuanto separa los labios cada clave de expresion junto a la comisura de ese lado: {clave: distancia}. Sale de la propia cara: una expresion nueva cuenta sola"""
    import json
    T={(t[0],t[1]):int(i) for i,t in json.loads(F["etiquetas"] if "etiquetas" in F else bpy.data.objects["base_face"]["etiquetas"]).items()}; s=1 if L=="L" else -1; KB=F.data.shape_keys.key_blocks; B=KB[0].data; r={}
    P_=[(T.get((f"m4_{a}",s),T.get((f"m4_{a}",-s))),T.get((f"m4_{b}",s),T.get((f"m4_{b}",-s))),x) for a,b,x in((3,7,.5),(4,6,.5))]
    for k in KB[1:]:
        if k.name[:2] in("r_","n_","o_","l_","m_") or k.name.startswith("b_") and k.name!="b_inclinada": continue      # rasgos fijos: no abren la boca
        d=sum(((k.data[a].co.z-B[a].co.z)-(k.data[b].co.z-B[b].co.z))*x for a,b,x in P_)
        if abs(d)>.004: r[k.name]=d
    return r
CIERRE_=(.002,.022)                                                     # y en que los extremos de los dos labios ya van juntos: antes de que empiece lo demas
ABRE_=(.025,.085)                                                         # separacion de los labios junto a la comisura en que la correccion empieza y es completa
def abre_labio(F,k):
    """la correccion del labio con la boca abierta (labios.py) depende de lo que se separan de verdad los labios en ese lado, lo haga el control que lo haga"""
    L=k.name[-1]; d=k.driver_add("value").driver; d.type="SCRIPTED"; e=[]
    def var(a,q): v=d.variables.new(); v.name=a; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path=f'key_blocks["{q}"].value'
    for i,(q,x) in enumerate(sorted(separa_(F,L).items(),key=lambda x:-abs(x[1]))[:16]): a="abcdefhijklmnopq"[i]; var(a,q); e.append(f"{x:+.3f}*{a}".replace("0.","."))
    u,w=CIERRE_ if "cierre" in k.name else ABRE_; d.expression=f"smoothstep({u},{w},{''.join(e)})".replace("0.",".")
    if "fina" in k.name or "gruesa" in k.name: var("g","r_labios_gruesos"); d.expression+=f"*min(1.1,max(0,{'-g' if 'fina' in k.name else 'g'}))"
    if len(d.expression)>250: raise RuntimeError("expresion demasiado larga: "+k.name)

def sigue_ojo(o,ojo):                                                     # el borde de la cuenca crece y mengua con el ojo
    k=o.data.shape_keys.key_blocks["o_ojo"]; k.driver_remove("value"); d=k.driver_add("value").driver; d.type="SUM"; v=d.variables.new(); v.name="e"; v.type="SINGLE_PROP"; t=v.targets[0]; t.id=ojo; t.data_path="scale[0]"
    d.type="SCRIPTED"; d.expression="e-1"

def correctores(F,pon=True):                                              # la comisura se adapta al ancho de la boca (claves comisura_estrecha y comisura_baja)
    S=F.data.shape_keys; K=S.key_blocks
    for n,eje,ex in [(f"{q}.{L}",f"comisura.{L}",x) for L in "LR" for q,x in (("comisura_estrecha","c*min(max(e,0),1.2)"),("comisura_baja","max(0,-c)*max(0,1-max(e,0))"))]+[("mandibula_estrecha","mandibula","max(0,c)*min(max(e,0),1.2)")]:
        k=K[n]; k.driver_remove("value")
        if not pon: continue
        d=k.driver_add("value").driver; d.type="SCRIPTED"
        for a,q in (("c",eje),("e","boca_estrecha")): v=d.variables.new(); v.name=a; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=S; t.data_path=f'key_blocks["{q}"].value'
        d.expression=ex
    for L in "LR":                                                       # cuanto mas baja la mandibula (o se separan los labios), mas se abre por los lados; la O pequena lo anula
        k=K.get("abertura."+L)
        if not k: continue
        k.driver_remove("value")
        if not pon: continue
        d=k.driver_add("value").driver; d.type="SCRIPTED"
        for a,q in (("m","mandibula"),("l","boca_lados."+L),("e","boca_estrecha"),("s","labio_alza."+L),("t","labio_baja."+L)): v=d.variables.new(); v.name=a; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=S; t.data_path=f'key_blocks["{q}"].value'
        d.expression="max(0,min(2,(max(0,m)+.3*(s+t))*(l+.75*min(1,max(0,(m-.3)*1.2)))*max(0,1-max(0,e))))"
