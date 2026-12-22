# Vinculos comunes: la ceja sigue los controles ceja/ceno de la cara y los ojos siguen un objetivo propio. En reposo no cambian nada
def _piel_x(bv,y,z):
    for k in(1,.98,.95,.9,.8):
        p=bv.ray_cast(Vector((4,abs(y)*k,z)),Vector((-1,0,0)))[0]
        if p: return p.x
    return 0
def cejas(F,per,frames=()):
    """ceja_base/ceno_base: valor de la cara con el que la ceja esta en su sitio; la ceja se mueve con la diferencia"""
    from mathutils.bvhtree import BVHTree as _B
    bv=_B.FromObject(bpy.data.objects["source_head"],bpy.context.evaluated_depsgraph_get()); fk=F.data.shape_keys.key_blocks
    for L,s in(("L",1),("R",-1)):
        o=bpy.data.objects[f"{per}_brow.{L}"]; sk=o.data.shape_keys; B=sk.key_blocks[0]
        for n,q,D in(("sigue_ceja","ceja",((0,.105),(0,.125),(0,.105))),("sigue_ceno","ceno",((-.045,-.03),(-.02,0),(0,0)))):
            k=sk.key_blocks.get(n)
            if k: k.driver_remove("value"); o.shape_key_remove(k)
            k=o.shape_key_add(name=n,from_mix=False); k.slider_min,k.slider_max=-3,3
            for b,p,(dy,dz) in zip(B.data,k.data,D):
                y,z=b.co.y,b.co.z; d=Vector((_piel_x(bv,abs(y)+dy,z+dz)-_piel_x(bv,y,z),dy*s,dz))
                p.co=b.co+d; p.handle_left=b.handle_left+d; p.handle_right=b.handle_right+d
            pr=q+"_base"; o[pr]=float(fk[f"{q}.{L}"].value); d=k.driver_add("value").driver; d.type="SCRIPTED"
            v=d.variables.new(); v.name="c"; v.type="SINGLE_PROP"; t=v.targets[0]; t.id_type="KEY"; t.id=F.data.shape_keys; t.data_path=f'key_blocks["{q}.{L}"].value'
            v=d.variables.new(); v.name="b"; v.type="SINGLE_PROP"; t=v.targets[0]; t.id=o; t.data_path=f'["{pr}"]'; d.expression="c-b"
            for f in frames: bpy.context.scene.frame_set(f); o[pr]=float(fk[f"{q}.{L}"].value); o.keyframe_insert(f'["{pr}"]',frame=f)
def mirada(per,frames=(),dist=2.0):
    """<per>_gaze mueve los dos ojos; <per>_gaze.L/R, cada uno por separado"""
    E={L:bpy.data.objects[f"{per}_eye.{L}"] for L in "LR"}; CT=E["L"].parent; col=E["L"].users_collection[0]
    def vacio(n,padre,loc,tipo,tam):
        o=bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
        o=bpy.data.objects.new(n,None); col.objects.link(o); o.parent=padre; o.location=loc; o.empty_display_type=tipo; o.empty_display_size=tam; return o
    p=lambda e:e.location+(lambda d:d*((dist-e.location.x)/d.x))(e.rotation_euler.to_matrix()@Vector((1,0,0)))
    T=vacio(f"{per}_gaze",CT,(p(E["L"])+p(E["R"]))/2,"SPHERE",.10)
    for L,e in E.items():
        a=vacio(f"{per}_gaze.{L}",T,p(e)-T.location,"PLAIN_AXES",.06)
        for c in [c for c in e.constraints if c.name=="Mirada"]: e.constraints.remove(c)
        for f in frames: bpy.context.scene.frame_set(f); a.location=p(e)-T.location; a.keyframe_insert("location",frame=f)
        c=e.constraints.new("DAMPED_TRACK"); c.name="Mirada"; c.target=a; c.track_axis="TRACK_X"
