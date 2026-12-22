# Compara cada cabeza con la matriz: malla, claves, recorridos, formas, modificadores, vinculos, ojos y piezas
from mathutils import Vector as _V
PROPIAS_=("o_suave","boca_honda","m_redondo","m_boca","m_liso","labio_alza.L","labio_alza.R","labio_baja.L","labio_baja.R")                     # claves que anaden la ficha (menton) y limites.py (encias), siempre al final
PZ_=["face","nose","lip-up","lip-low","teeth-up","teeth-low","tongue"]; R_={}
def co_(k): a=np.empty(len(k.data)*3,dtype=np.float32); k.data.foreach_get("co",a); return a
def nom_(p,n): return n+"_"+p
for n_ in PERSONAJES:
    f_=[]; cara_=bpy.data.objects.get(n_+"_face")
    for p_ in PZ_:
        a_=bpy.data.objects["base_"+p_]; b_=bpy.data.objects.get(nom_(p_,n_))
        if not b_: f_.append("falta "+p_); continue
        A_=[k for k in a_.data.shape_keys.key_blocks if k.name!="o_suave"]; B_=b_.data.shape_keys.key_blocks      # o_suave se recalcula para cada cara
        if p_=="face" and "o_suave" not in B_ and "o_suave" in a_.data.shape_keys.key_blocks and not(n_ in FICHAS_ and FICHAS_[n_].get("canto",1)==0): f_.append("face: falta la esquina del ojo (P.limites)")
        if [tuple(x.vertices) for x in a_.data.polygons]!=[tuple(x.vertices) for x in b_.data.polygons]: f_.append(p_+": topologia"); continue
        EX_=[k for k in PROPIAS_ if k not in {q.name for q in A_}]
        if sorted(k.name for k in A_)!=sorted(k.name for k in B_ if k.name not in EX_): f_.append(p_+": claves "+str({k.name for k in A_}^{k.name for k in B_}))
        else:
            for x,y in zip(A_,[B_[k.name] for k in A_]):
                if np.abs(co_(x)-co_(y)).max()>1e-4: f_.append(f"{p_}: forma {x.name}")
                if abs(x.slider_min-y.slider_min)+abs(x.slider_max-y.slider_max)>1e-5: f_.append(f"{p_}: recorrido {x.name}")
                if p_!="face" and y!=B_[0] and x.name in cara_.data.shape_keys.key_blocks and abs(y.value-cara_.data.shape_keys.key_blocks[x.name].value)>1e-4 and not (x.name=="l_comisura" and y.value>cara_.data.shape_keys.key_blocks[x.name].value*(1-max([0,*(q.value for q in B_ if q.name.startswith("abierta_cierre"))]))-1e-4): f_.append(f"{p_}: no sigue {x.name}")
        if p_!="face":
            s_=b_.data.shape_keys; D_={d.data_path:d for d in (s_.animation_data.drivers if s_.animation_data else [])}
            for k in B_[1:]:
                d=D_.get(f'key_blocks["{k.name}"].value')
                if not d or d.driver.variables[0].targets[0].id!=cara_.data.shape_keys: f_.append(f"{p_}: {k.name} sin vincular a su cara")
        if not any(m.type=="SUBSURF" for m in b_.modifiers): f_.append(p_+": sin subdivision")
        if [x.material_index for x in a_.data.polygons]!=[x.material_index for x in b_.data.polygons]: f_.append(p_+": materiales")
    for p_ in [f"lash-{c}.{L}" for c in("up","low") for L in "LR"]:
        a_=bpy.data.objects["base_"+p_]; b_=bpy.data.objects.get(n_+"_"+p_)
        if not b_: f_.append("falta "+p_); continue
        A_=a_.data.shape_keys.key_blocks; B_=b_.data.shape_keys.key_blocks; s_=b_.data.shape_keys
        if [tuple(x.vertices) for x in a_.data.polygons]!=[tuple(x.vertices) for x in b_.data.polygons] or [k.name for k in A_]!=[k.name for k in B_]: f_.append(p_+": topologia o claves"); continue
        f_+=[f"{p_}: forma {x.name}" for x,y in zip(A_,B_) if x.name!="abre" and np.abs(co_(x)-co_(y)).max()>1e-4]
        if not b_.parent or b_.parent.name!=b_.name.replace("lash","lid"): f_.append(p_+": no cuelga de su parpado")
        q={d.data_path:d for d in (s_.animation_data.drivers if s_.animation_data else [])}
        f_+=[f"{p_}: {k.name} sin vincular" for k in B_[1:] if f'key_blocks["{k.name}"].value' not in q or any(v.targets[0].id not in(cara_.data.shape_keys,b_.parent) for v in q[f'key_blocks["{k.name}"].value'].driver.variables)]
    for L in "LR":
        for q in("eye","lid-up","lid-low"):
            o=bpy.data.objects[f"{n_}_{q}.{L}"]; m=bpy.data.objects[f"base_{q}.{L}"]
            if (o.location-m.location).length>1e-4: f_.append(f"{o.name}: posicion")
            h_=lambda x:sorted(tuple(round(c,2)+0. for c in v.co) for v in x.data.vertices)
            if q!="eye" and (len(o.data.vertices)!=len(m.data.vertices) or max(abs(i-j) for x,y in zip(h_(o),h_(m)) for i,j in zip(x,y))>.0201): f_.append(f"{o.name}: malla del parpado ({len(o.data.vertices)} y {len(m.data.vertices)})")
    q={d.data_path.split('"')[1] for d in cara_.data.shape_keys.animation_data.drivers if all(v.targets[0].id==cara_.data.shape_keys for v in d.driver.variables)} if cara_.data.shape_keys.animation_data else set()
    f_+=[f"face: {k} sin vincular al ancho de la boca" for k in("comisura_estrecha.L","comisura_estrecha.R","comisura_baja.L","comisura_baja.R","mandibula_estrecha") if k not in q]
    q=[d for d in cara_.data.shape_keys.animation_data.drivers if "o_ojo" in d.data_path] if cara_.data.shape_keys.animation_data else []
    if n_ not in CUENCA_FIJA and not q: f_.append("cuenca sin vincular al ojo")
    for L in "LR":                                                        # mirada y cejas
        o=bpy.data.objects[f"{n_}_eye.{L}"]; c=[c for c in o.constraints if c.type=="DAMPED_TRACK" and c.target and c.target.name==f"{n_}_gaze.{L}"]
        if not c: f_.append(f"{o.name}: sin objetivo de mirada")
        elif c[0].target.parent!=bpy.data.objects.get(n_+"_gaze"): f_.append(f"{o.name}: objetivo suelto")
        o=bpy.data.objects[f"{n_}_brow.{L}"]; m=bpy.data.objects[f"base_brow.{L}"]; sk=o.data.shape_keys
        if [k.name for k in sk.key_blocks if k.name!="asienta"]!=[k.name for k in m.data.shape_keys.key_blocks]: f_.append(f"{o.name}: claves"); continue
        dr={d.data_path:d for d in (sk.animation_data.drivers if sk.animation_data else [])}
        for k in("sigue_ceja","sigue_ceno"):
            d=dr.get(f'key_blocks["{k}"].value')
            if not d or d.driver.variables[0].targets[0].id!=cara_.data.shape_keys: f_.append(f"{o.name}: {k} sin vincular")
            elif abs(sk.key_blocks[k].value)>1e-4 and not(cara_.data.shape_keys.animation_data and cara_.data.shape_keys.animation_data.action): f_.append(f"{o.name}: {k} activo en reposo")
    R_[n_]=f_
result=R_
