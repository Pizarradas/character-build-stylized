R={}
for o in bpy.data.objects:
    sk=getattr(o.data,"shape_keys",None) if o.data else None
    for k in (sk.key_blocks if sk else []):
        for p in k.data:
            c=p.co
            if any(x!=x for x in c): R.setdefault(o.name,set()).add(k.name); break
result={a:sorted(b) for a,b in R.items()}
