# Expresiones y rasgos del banco de pruebas (personaje test)
EXP=[("neutra",{}),
 ("sonrisa",dict(comisura=1,mejilla=1,low=-22,up=28,int=.5,ext=.4,arco=.5)),
 ("risa",dict(comisura=1.15,mejilla=1.2,mandibula=.75,labio_sup=.5,low=-16,up=20,int=.9,ext=.7,arco=.8)),
 ("sorpresa",dict(mandibula=1,boca_estrecha=1,up=50,low=-48,int=1.9,ext=1.7,arco=1.0)),
 ("enfado",{**dict(comisura=-.6,boca_estrecha=.15,up=12,low=-24,roll=-16,int=-1.0,ext=.6,ceno=1.2)}),
 ("tristeza",dict(comisura=-.9,up=14,low=-34,roll=14,int=1.0,ext=-.7,pitch=-10)),
 ("duda",{"comisura.L":.6,"comisura.R":-.3,"up.L":36,"up.R":12,"int.L":.9,"ext.L":1.1,"arco.L":.8,"int.R":-.6,"ext.R":-.1,"yaw":14,"low":-28}),
 ("guino",{"comisura.L":1.1,"comisura.R":.6,"mejilla.L":1.1,"up.L":-16,"low.L":-17,"int.L":-.3,"ext.L":-.3,"up.R":28,"arco.R":.6,"ext.R":.5}),
 ("ojos-cerrados",dict(up=-16,low=-17,comisura=.3))]
RAS=[("base",{}),
 ("infantil",dict(r_ojos_grandes=1.1,ojo=1.2,r_nariz_corta=1,r_mandibula_ancha=.15,r_pomulos=.4,arco=.5,int=.9,ext=.4,up=38)),
 ("robusto",dict(r_mandibula_ancha=1.2,r_nariz_ancha=1,r_barbilla=.3,r_ojos_grandes=-.6,ojo=.9,int=-.5,ceno=.3,up=20)),
 ("anguloso",dict(r_pomulos=1.3,r_barbilla=1,r_nariz_aguilena=1,r_mandibula_ancha=-.35,up=20)),
 ("labios-gruesos",dict(r_labios_gruesos=.5,r_nariz_ancha=.8,r_nariz_corta=.5,r_pomulos=.6,r_ojos_grandes=.3,ojo=1.05)),
 ("infantil-risa",dict(r_ojos_grandes=1.1,ojo=1.2,r_nariz_corta=1,comisura=1.15,mejilla=1.1,mandibula=.75,labio_sup=.4,low=-18,up=24,int=.9,ext=.7,arco=.8)),
 ("robusto-enfado",dict(r_mandibula_ancha=1.2,r_nariz_ancha=1,r_barbilla=.3,r_ojos_grandes=-.6,ojo=.9,comisura=-.6,up=12,low=-24,roll=-16,int=-1,ext=.6,ceno=1.2)),
 ("anguloso-duda",{"r_pomulos":1.3,"r_barbilla":1,"r_nariz_aguilena":1,"r_mandibula_ancha":-.35,"comisura.L":.6,"comisura.R":-.3,"up.L":36,"up.R":12,"int.L":.9,"ext.L":1.1,"arco.L":.8,"int.R":-.6,"yaw":14})]
