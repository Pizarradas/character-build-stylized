# Sistema de personajes

Un personaje = una ficha (`fichas/<nombre>.json`) + la cabeza matriz (`base_*`). Todo lo demás se genera.

Este documento detalla rasgos, campos y nombres. Para una visión general, empieza por el [README](../../README.md); para recetas paso a paso, [Procesos](../../docs/procesos.md); para la lista de funciones, [Referencia](../../docs/referencia.md).

## Nombres

`<dueño>_<pieza>[-detalle][-NN][.L|.R]`, en minúsculas y sin acentos. El guion bajo separa al dueño de la pieza y aparece una sola vez.

| Dueño | Qué es | Ejemplo |
|---|---|---|
| `base` | cabeza matriz | `base_face`, `base_eye.L` |
| nombre del personaje | sus piezas | `amara_lid-up.R`, `amara_hair-curl-01` |
| `lib-<peinado>` | peinados de muestra | `lib-bob_hair-side-01` |
| `source` | piezas originales modeladas a mano | `source_head` |
| `setup` | cámara y luz | `setup_camera` |
| `shared` | materiales idénticos en todos | `shared_teeth` |

Las mallas, curvas, claves y acciones se llaman igual que su objeto. Si dos lados comparten malla, va sin `.L`/`.R`.

## Colecciones

```
BASE          BASE_face  BASE_eyes  BASE_rig
CHARACTERS
  CH-<nombre>           <nombre>_root: mueve, gira y escala todo el personaje
    CH-<nombre>_face    cara, nariz, labios, dientes, lengua, orejas, cuello, arrugas
    CH-<nombre>_eyes    ojos, párpados, pestañas, cejas
    CH-<nombre>_hair    pelo, barba, bigote
    CH-<nombre>_extras  gafas, ropa y lo que añadas
    CH-<nombre>_rig     rig (esqueleto: torso, cuello y cabeza), gaze (mirada), cranium (cráneo), brow-taper (perfil de ceja), hair-root, hair-rig y hair-sway (movimiento del pelo), perfiles del pelo
HAIR          HAIR-quiff  HAIR-bob  HAIR-ponytail  HAIR-spiky
SOURCES       no borrar: la matriz y el pelo se apoyan en source_head
SETUP
```

## Uso (en la consola o el editor de texto de Blender)

```python
import sys; sys.path.insert(0, bpy.path.abspath("//_modelado/sistema"))      # con personajes.blend abierto
import personajes as P

P.lista()                                   # fichas y cuáles están en escena
P.ficha_nueva("noa", desde="priya", peinado="mono", piel=[230,190,160], E={"ojo": 1.2})
P.crear("noa")                              # se coloca en el primer hueco libre
P.actualiza("noa")                          # tras editar la ficha, una toma o el código: rehace solo lo que haga falta y no pisa retoques sin permiso
P.quitar("noa")                             # la ficha se conserva
P.ordenar()                                 # tras añadir piezas a mano con la norma de nombres
P.comprueba()                               # todo de una vez; {} = correcto. P.comprueba("noa", completo=True) añade labios, cejas y párpados
P.revisar()                                 # solo datos y mallas: campos mal escritos, tomas que se pisan, piezas contra la matriz
P.repasa("vera")                            # repasa la animación de sus tomas; {} = nada que corregir
P.rehacer_matriz()                          # solo si cambias matriz/*.py; luego, P.actualiza()
```

`crear`, `quitar` y `rehacer_matriz` guardan antes una copia en `_modelado/copias`. Las copias no se borran solas.

Un nombre mal escrito (campo, control, gesto, peinado, toma, emoción) se para con un mensaje que dice cuál es y el parecido que sí existe. `P.crear` comprueba la ficha antes de quitar al personaje que ya estuviera.

## De un cambio a CAST

1. Cambia la ficha o la toma y ejecuta `P.actualiza("noa")`.
2. `P.comprueba("noa")` hasta que devuelva `{}`. Si has tocado la matriz, los labios, las cejas o los párpados, con `completo=True`.
3. Exporta. Dos maneras:

| | Cuándo | Qué exporta |
|---|---|---|
| `P.web("noa")` en Blender | un personaje, o si has retocado claves a mano | lo que hay en la línea de tiempo. Alrededor de un minuto; dos o tres si lleva todas las tomas y la prueba de estrés |
| `herramientas/exporta.cmd noa omar` (sin nombres, todos) | varios, o para seguir trabajando mientras | la versión **guardada** de `personajes.blend`, con sus retoques, más las tomas que falten. Si algo está anticuado o no pasa la comprobación, no se instala |

`exporta.cmd -Completo` añade labios, cejas y párpados.

## Ficha

Obligatorios: `desc`, `piel`, `labio`, `iris`, `pelo` y `E`. El resto tiene un valor de serie.

| Campo | Valores |
|---|---|
| `piel`, `labio`, `iris`, `pelo`, `ceja_color`, `pestanas`, `barba_color` | color RGB de 0 a 255 |
| `peinado` | `tupe`, `afro`, `locs`, `larga`, `melena` (con flequillo), `mono`, `coletas`, `raya` (raya lateral y moño rizado bajo), `revuelta` (media melena revuelta con mechones en la frente), `puntas` (raya al centro, cortinas en la frente y puntas disparadas a los lados); sin el campo, calvo |
| `peinado_op` | opciones del peinado (`tupe`: `k`, `e`, `g`, `atras`; `larga`: `l`; `melena`: `largo`, `vuelo`, `flequillo`, `puntas`; `revuelta`: `volumen`, `cuernos` (0–1: dos mechones levantados); `puntas`: `volumen`, `flecos` (largo de las puntas)) |
| `cuello`, `orejas`, `ceja`, `escala` | multiplicadores, 1 = matriz |
| `arrugas` | 0, 1 o 2 |
| `barba` (1–2), `bigote`, `barba_grosor`, `gafas` (color) | opcionales |
| `pos` | posición; sin el campo, el primer hueco libre |
| `craneo` | `c_alto`, `c_ancho`, `c_redondo`, `c_frente`, `c_nuca` |
| `E` | valores de rasgos y expresión: los controles de `base_face` más `ojo`, `up`, `low`, `int`, `ext`, `arco`, `yaw` |
| `labios`, `pestanas_ver` | `false` los oculta |
| `cuenca` | `o_relleno` (−1 a 0.5; en positivo tapa el borde del párpado superior), `o_ojo` |
| `ojeras` | 0 = piel lisa bajo el ojo; 1 = con el caballete de la matriz. De serie 0, salvo que `E.o_bolsa` sea mayor que 0. Lo aplica `P.limites` (clave `o_suave` de la cara) |
| `parpado`, `parpado_inf` | tamaño del párpado respecto al ojo. Si lo encoges, `P.limites` le da grosor hasta el rabillo para que no asome blanco; al cerrar, el inferior toma la inclinación (`roll`) del superior |
| `canto` | 1 de serie: esquina exterior del ojo lisa, sin el cordón redondo de la cuenca; 0 = con el cordón. Lo aplica `P.limites` (misma clave `o_suave`); la matriz y `test` llevan su propia esquina lisa: `P.esquina("base")` |
| `nariz` | nariz más pequeña solo en este personaje: `escala` (número o `[x, y, z]`) y `mueve` |
| `parpado_tono` | 0.88 por defecto; 1 = igual que la piel (más joven) |
| `ceja_recta` | `[alto por dentro, alto por fuera]`: ceja recta en reposo; los gestos se suman |
| `ceja_plana` | ceja en cuña de canto vivo; grosor respecto al alto (0.45) |
| `ceja_fuera` | separa la ceja de la piel (0.03) si se hunde |
| `ceja_forma` | perfil de la ceja `[[0..1 de dentro a fuera, grosor], ...]`. La ceja se asienta sola sobre la piel real (cara + párpado) y lleva puntas redondeadas; es así de serie; este campo solo cambia el perfil. Con `ceja_radios` se usa el sistema antiguo |
| `menton` | `{m_redondo, m_boca, m_liso}`: barbilla llena y redonda / boca más atrás / quita la arista central entre nariz y boca (útil sin labios). Son claves de la cara; dientes y lengua las siguen |
| `raya_radio` | separación de la raya del ojo (1.065); súbelo un poco si el párpado la muerde |
| `rabillo` | 0–1, punta final de la raya |
| `iris_tam` | grados de pupila e iris, p. ej. `[34, 42]` |
| `raya` | raya de ojos: `[[ángulo, grosor], …]` de lagrimal a rabillo |
| `brillo` | `[x, y, z, tamaño, luz]`; con `y` pequeña y `z` baja no lo tapa el párpado |
| `ceja_radios`, `parpado_inf` | grosor por punto; escala del párpado inferior |
| `oreja` | oreja con relieve `pendientes` y `punta` (0.1–0.25, oreja puntiaguda) |
| `rubor` | `color`, `centro`, `radio`, `fuerza`, `nariz`, `orejas`, `ojos` (0–1: sombra alrededor de los ojos) |
| `marcas` | lunares, trazos y `pecas` (`[[y, z, radio], …]`) sobre la piel; siguen las expresiones |
| `camiseta` | `color`, `alto`, `manga.L`, `manga.R`, `panel`, `bloque` |
| `traje` | americana abierta, camisa desabrochada y pañuelo: `chaqueta`, `solapa`, `camisa`, `panuelo`, `boton` (colores), `alto`, `escote` (0–1). No se combina con `camiseta`. Con `"tipo": "sudadera"`: sudadera abierta con capucha y camiseta (`chaqueta`, `solapa` = capucha, `camiseta`, `cremallera`, `cordon`). Con `"tipo": "abierta"`: chaqueta abierta con banda y pespunte sobre camiseta de escote amplio (`chaqueta`, `solapa` = banda, `camiseta`, `pespunte`, `baja` = escote). Ejemplo: `dorian` |
| `forma` | jaula `<n>_shape` que da forma a ojos y mentón sin perder mirada ni parpadeo: `alargado` (ojo rasgado), `almendra` (esquinas en punta), `sesgo` (sube el rabillo), `nariz_fina` y `nariz_corta` (afinan nariz y piel a la vez; mejor que `nariz.escala`, que la despega de su asiento), `cara_larga`, `pomulo` (pómulo marcado y mejilla hundida), `entrecejo` (la frente baja sobre el ojo), `nariz_larga` y `nariz_flecha` (en su propia jaula, `<n>_shape-nose`), `mandibula_v`, `menton_punta`, de 0 a 1; `pupila` (1 redonda, 0.6 ovalada). Todos menos `pupila` se retocan en vivo en las claves de la jaula |
| `gestos`, `toma` | expresiones y plano actuado; tienen su apartado más abajo |
| `voz` | `"grave"`: usa la voz guía grave en las tomas habladas |
| `vida` | `{respira, deriva, micro}`: cuánta vida automática lleva; 0 la quita |
| `cuello_atras` | 0 deja el cuerpo donde está, para melenas largas |
| `desc` | descripción para ti; no cambia nada |
| `extra` | código propio en `extras/<nombre>.py` (solo para piezas únicas, como `ruby`) |

## Ancho de la boca

En `E`, de más estrecha a más ancha. La mejilla, los labios y los dientes acompañan.

| Control | Recorrido | Para |
|---|---|---|
| `boca_estrecha` | 0 a 1.4 | boca pequeña o diminuta |
| `r_boca_ancha` | −1 a 4 | 0.3–0.6 normal, 2 ancha, 4 enorme |
| `b_sellada` | 0 a 1 | cierra la ranura si no hay labios; con `labios: false` se calcula solo |

No toques `comisura_estrecha`, `comisura_baja` ni `mandibula_estrecha`: son correctores con controlador que adaptan la sonrisa y la apertura al ancho.

## Gestos exagerados

Campo `gestos` de la ficha: `{"nombre": {control: valor}}`. Lo que un gesto no nombra se queda como en `E`. Ejemplo completo: `fichas/vera.json`.

```python
P.gestos("vera")                            # {gesto: fotograma}; reposo en el 1 y un gesto cada 20
P.gesto("vera", "incredulidad")             # lo pone ahora; P.gesto("vera") vuelve al reposo
P.gesto("vera", "inquietud", fuerza=1.3)    # 0.5 lo suaviza, 1.3 lo exagera
P.gesto("omar", P.ficha("vera")["gestos"]["sorpresa"])   # el gesto de una, en otro
```

Con `gestos` en la ficha, el personaje los lleva en la línea de tiempo: al cambiar de fotograma mandan esas claves.

| Control | Recorrido | Para |
|---|---|---|
| `labio_alza.L/.R`, `labio_baja.L/.R` | 0 a 1.5 | enseñar los dientes apretados, medio labio cada vez |
| `l_comisura` | 0 a 1.5 | labio grueso también en la esquina. Solo cuenta con la boca casi cerrada: al abrirla lo hace solo `abierta` |
| `boca_lados.L/.R` | −1 a 1.5 | abre la boca también por los lados cuando está abierta: gritos, carcajadas, muecas. Parte ya sale sola al bajar `mandibula`; negativo la deja más en O |
| `boca_lado`, `b_inclinada` | −1.5 a 1.5 | boca torcida |
| `arruga.L/.R` | 0 a 1.5 | nariz arrugada |
| `iris` | −1 a 1.2 | iris pequeño (susto) o grande |
| `parpado` | 0.9 a 1 | esconde el párpado si asoma con el ojo muy abierto |
| `up`, `low`, `roll`, `ojo`, `yaw`, `pitch`, `int`, `ext`, `arco`, `ceno` | admiten `.L`/`.R` | párpados, tamaño, mirada y cejas |

La fuerza del gesto está en la asimetría: una ceja hundida y la otra arqueada, medio labio arriba.

## Esqueleto: cabeza, cuello y torso

Cada personaje lleva `<nombre>_rig`, con tres huesos: `torso` > `neck` > `head`. En reposo no cambia nada. A mano: selecciona un aro, entra en modo Pose y gira con R. En cada hueso, X asiente, Y gira y Z ladea.

```python
P.postura("vera", cabeza=[20, 5, -8])       # [giro a su izquierda, cabeceo abajo, ladeo a su hombro derecho], en grados
P.postura("vera", cuello=[5, 0, 0], torso=[0, 4, 0], estira=1.05, f=30)      # con f= lo guarda en ese fotograma
P.postura("vera")                           # vuelve al reposo
P.esqueleto("noa")                          # solo para un personaje antiguo que no lo tenga
```

Con la cabeza van cara, ojos y pelo; con el torso, la ropa y los brazos (piezas `shirt`, `sleeve`, `arm`, `sweater`). El pelo largo tiene además su propio movimiento (siguiente apartado).

## Pelo largo con movimiento propio

Se activa con el campo `vuelo` de la ficha; `{}` usa los valores de serie. Lo tienen luna, ruby, priya y malik, y en piezas cortas (`solo`) vera y lucia.

```python
P.pelo("luna")                 # recalcula el vuelo con la animación que haya
P.pelo("luna", rehace=True)    # además rehace los huesos, si has cambiado los mechones
```

`crear`, `ensayo`, `toma` y `estres` ya lo llaman. A mano solo hace falta si retocas claves de la cabeza o el campo `vuelo`.

Solo se mueve lo que baja de la mandíbula; el casco y el flequillo se quedan quietos. `<n>_hair-sway` (retícula) deforma todos los mechones a la vez y `<n>_hair-rig` la mueve con tres cadenas de huesos: `back`, `left` y `right`. Ambas piezas están ocultas. El cálculo (retardo, peso y choque con la ropa) se guarda como claves normales en los huesos: se puede retocar, pero `P.pelo` lo vuelve a escribir. En reposo no cambia nada.

| Valor | De serie | Efecto |
|---|---|---|
| `solo` | — | lista de piezas cortas que se mueven, en vez de la melena: `["hair-pigtail"]` en lucia, `["hair-bun", "hair-lock"]` en vera. Cada lado cuelga de su propia raíz |
| `fuerza` | 1 | 0 = rígido, 1 = todo el vuelo |
| `rigidez` | 1 | más alto = pelo más tieso y rápido |
| `amortigua` | 0.24 | más alto = menos balanceo al parar |
| `inercia` | 1 | cuánto se queda atrás al arrancar |
| `cuelga` | 1 | cuánto cae a plomo al inclinar la cabeza |
| `agarre` | según el largo | 1 = se queda con la espalda al girar la cabeza; 0 = gira con ella |
| `desde` | según el largo | altura donde empieza a moverse |
| `alisa` | 3 | pasadas de alisado donde roza la ropa |

## Pasar una mejora de la matriz a los personajes

```python
P.rehacer_matriz()      # tras cambiar matriz/*.py
P.actualiza()          # la lleva a todos sin rehacerlos: conserva los retoques. Por dentro usa P.hereda
```

`P.hereda(n)` a mano recoloca también el cuello y el pivote de la cabeza (a `dorian` se los mueve); con `cuello=False`, no. `P.actualiza` solo toca el cuello si ha cambiado `partes/herencia.py`.

`test` es el banco de poses, con las cejas animadas. `P.hereda("test")` lo reconoce y solo le cambia ojos, cejas y boca.

El cuello nace atrás, en los hombros, y sube inclinado hacia delante hasta debajo de las orejas (`partes/herencia.py`). La cabeza gira desde ahí. Con melena larga, `"cuello_atras": 0` en la ficha deja el cuerpo donde está para que no se meta en el pelo.

## Prueba de estrés

Lleva cualquier personaje a 30 poses al límite (ojos, cejas, boca y cabeza) para ver dónde se rompe la malla. Pásala a cada personaje nuevo antes de animarlo.

```python
P.estres("vera")        # la coloca desde el fotograma 301, 10 por pose; devuelve {pose: fotograma}
P.web("vera")           # la lleva a CAST: plano "Prueba de estrés"
P.ensayo("luna")        # gestos y toma de vera en otro personaje, adaptados a sus rasgos; no cambia su ficha
P.limites("vera")       # correcciones que salieron de la prueba; se puede repetir. P.crear() ya las aplica
```

`P.limites` casi no cambia el reposo. Hace que la encía acompañe al labio, engorda la comisura al abrir la boca, aparta el bigote del labio y pone tope a las cejas: no chocan entre sí ni entran del todo en el pelo. Con la frente muy corta se les deja un 35 % del recorrido aunque rocen el pelo. El flequillo que ya tapa la ceja no cuenta.

También corrige lo que salió del repaso de animación: el párpado se afina hacia las sienes (no asoma por la piel), la ceja sigue la curva de la frente al subir (clave automática `asienta`), la pestaña adelgaza con el ojo muy abierto, el cuello de la ropa se centra y deja sitio para inclinarse, y los dientes y la lengua encogen si la boca es diminuta (`boca_estrecha` de .5 o más). Tres sí cambian algo el reposo: el labio de arriba sale menos de perfil (`l_arista` -1.2 y `l_volumen` -.5 salvo que la ficha diga otra cosa), el cuello de la camiseta y el interior de la boca, ahora mate.

**Cejas.** La ceja es una curva de tres puntos. Cada gesto la dobla en arco: los tiradores de todas las claves salen de la parábola que pasa por esos tres puntos, así que el doblez se reparte por toda la ceja y no hace codo en el centro, sea cual sea la mezcla de `int`, `ext`, `arco` y `ceno`. Lo pone `P.limites` al crear; en personajes ya montados, `P.hereda_cejas(n)` (no cambia el reposo ni toca animaciones; vale para `base` y `test`), también después de mover a mano los puntos de una clave. `P.cejas()` lo prueba en los gestos y las poses de estrés: `codo` (doblez brusco), `hundida` (tapada por la piel) y `suelta` (despegada); debe dar `{}`.

**Párpados y pestañas.** Con el ojo muy abierto el párpado se mete bajo la piel y la pestaña se queda en el borde: gira hacia atrás lo que el párpado sigue de largo (controlador del objeto) y la clave automática `abre` la acomoda a la cuenca de ese personaje, medida sobre su piel. Sin pestaña (`p_alto_inf` −1) no asoma nada. La malla del párpado es fina para que su contorno salga liso. Todo lo pone `P.limites` al crear; en personajes ya montados, `P.hereda_ojos(n)` (no toca animaciones; vale para `base` y `test`), también después de cambiar a mano `pm_*`, `p_*` o la cuenca. `P.parpados()` lo prueba; debe dar `{}`.

`P.limites` alisa además la piel bajo el ojo (campo `ojeras`): el borde de la cuenca hacía de bolsa y echaba años con los ojos entornados. Pecas, lunares y arrugas la siguen.

Con la boca muy abierta: los dientes de arriba y su encía acompañan al labio, la lengua es una masa entera que se queda en el suelo de la boca (la mueve la mandíbula desde la raíz), el fondo se retira hacia la garganta y los labios adelgazan al estirarse. Para un grito basta `mandibula` 1.1; más, deforma la barbilla.

**Boca diminuta** (`boca_estrecha` de .5 o más en `E`, como Luna): `P.limites` encoge dientes y lengua y retira y ensancha el fondo de la boca con la clave fija `boca_honda` de la cara; sin ella el fondo tapa los dientes al abrir los labios.

`abertura.L/.R` es la forma que mueve `boca_lados`: la lleva un controlador, no la toques. `boca_estrecha` la anula, para la O pequeña.

`abierta*` (solo en los labios) también son automáticas: vuelven a tender el labio alrededor de la boca abierta para que siga siendo carnoso, y juntan los extremos de los dos labios en cuanto la boca se entreabre (`abierta_cierre`). No dependen de un gesto concreto: miden cuánto se separan los labios en cada lado, lo haga el control que lo haga, así que un gesto o un personaje nuevo no necesita retoques. `P.labios()` lo comprueba con más de cien bocas; hace falta tras cambiar `matriz/labios.py` o las formas de la boca, no por cada animación. El grosor de la boca abierta se decide en `matriz/labios.py`: `ABH` (alto) y `ABP` (vuelo), del centro de arriba al centro de abajo pasando por la comisura.

Límites recomendados: `comisura` hasta −0.7 (a −1 la piel de la esquina se pellizca) y `yaw` hasta ±22 (a 28 la cuenca corta el iris).

## Tomas (planos actuados)

Campo `toma` de la ficha: encadena gestos con posturas. Ejemplo completo: `fichas/vera.json`. `P.toma("vera")` la coloca en la línea de tiempo y limita a ella la reproducción.

- `inicio`, `fin`: primer fotograma y duración. Los `f` de dentro se cuentan desde `inicio`.
- `cara`: `{f, g: gesto, fuerza, mas: {control: valor}, solo: [grupos]}`. Sin `g`, reposo. Con `solo` guarda únicamente esos grupos (`parpados`, `mirada`, `ojos`, `cejas`, `boca`): así se hacen los parpadeos y los golpes de vista.
- `cuerpo`: `{f, cabeza, cuello, torso, estira, sube}`.
- `compases`: `{f, nombre, siente, fuerza, manda, nota}`. Qué siente en cada momento, con cuánta fuerza (0–1) y qué parte se mueve primero. Es obligatorio para que el vigilante juzgue la toma.
- `adrede`: avisos de `P.repasa` que en ese plano son una decisión: `["parpado"]` (párpados caídos que tapan la pupila), `["torso"]` (hombros quietos) o la clave de un principio (`"arcos"`, `"ritmo"`…; lista en `ANIMACION.md`).
- `desfase` (por grupo de la cara) y `retraso` (cuello y torso): fotogramas de diferencia, para que no se mueva todo a la vez.

**Toda animación pasa por los 12 principios.** `P.toma`, `P.ensayo` y `P.web` ejecutan solos `P.repasa`, que los mide y dice qué fotograma mirar; no se da por buena una toma hasta que devuelva `{}`. Para empezar una nueva, `P.boceto("<id>", [("calma", 40), ("sorpresa", 45, 1)])` la escribe con los principios ya puestos a partir de emociones.

Para crear o corregir un plano, sigue `ANIMACION.md`: emoción, principios, tiempos, orden de trabajo y lista de revisión.

Pauta a 24 fps: reacción unos 6 fotogramas después del estímulo · cambio de gesto en 3–4 · anticipación contraria antes del gesto grande · pasarse un 10 % y asentar en 3 · parpadeo: 2 cerrar, 1 cerrado, 3 abrir · los ojos van antes que la cabeza · en las pausas, una deriva mínima, nunca congelado.

### Vida automática de las tomas

Al poner una toma (`toma`, `ensayo`, `crear`), `partes/vida.py` añade lo que un animador haría encima de las poses:

| Qué | Cómo se controla |
|---|---|
| Pausas vivas: respiración del torso y deriva mínima de cabeza y cuello | `"vida": {"respira": 1, "deriva": 1, "micro": 1}` en la toma o en la ficha; 0 lo quita. Son modificadores de curva: no tocan las claves |
| Ojos fijos en su objetivo aunque la cabeza se mueva, con micromovimientos | `"contacto": [[inicio, fin, giro, cabeceo]]`, en grados respecto al frente; sin giro, mira al espectador. Sustituye las claves de mirada de ese tramo |
| El párpado sigue a la pupila y aguanta abierto hasta 3 fotogramas antes de parpadear | automático |
| Una ceja llega un fotograma después que la otra | `"ceja_tarda": "R"` o `"L"` |
| Temblor en la tensión máxima | `"tiembla": [[inicio, fin, fuerza]]` |

Al terminar un `contacto`, el golpe de vista arranca desde donde miraba el ojo si hay dos claves de mirada seguidas (la primera, a 3 fotogramas o menos del final; la segunda, a 3 o menos de la primera). La primera solo marca cuándo sale: su valor no importa. Al volver a poner una toma se borra su tramo entero: los retoques hechos a mano en la línea de tiempo de ese tramo se pierden.

## Hablar: tomas con voz

`tomas/<id>.json` es una toma suelta que sirve para cualquier personaje (`tarta` y `secreto` son los ejemplos). Se escribe sobre los rasgos de `vera` y se adapta sola.

```python
P.voz("tarta")             # graba la voz guía con Windows, sin internet, y saca qué boca toca en cada fotograma. Repetir si cambian las frases
P.toma("vera", "tarta")    # la pone en la línea de tiempo y limita a ella la reproducción
P.ensayo("omar")           # gestos, toma y todas las tomas sueltas en otro personaje; después, P.web("omar")
```

- `frases`: `{f, texto, ritmo, tono, volumen, acentos: [palabras], abre, animo: {control: valor}}`. `abre` es cuánto se abre la boca (0.7 confidencia, 1.75 grito). `animo` es la emoción que se suma a la boca mientras habla.
- `gestos`: expresiones propias de esa toma. `cara`, `cuerpo` y `compases`: como en la ficha. Durante una frase, la boca la lleva la voz y los gestos mueven el resto.
- `inicio`: cada toma en su sitio de la línea de tiempo (701 y 901; la siguiente, desde 1151).
- Con `"voz": "grave"` en la ficha, el personaje usa la versión grave.

Cómo se sincroniza (`partes/habla.py`): la mandíbula solo se abre del todo en los acentos; M, B y P cierran dos fotogramas, antes del sonido; si una de ellas pisa un acento, la vocal se adelanta un fotograma y la consonante espera; las consonantes heredan parte de la redondez de la O o la U vecinas, para que los labios no salten de forma; las consonantes sin sitio se saltan para que la boca no castañetee. La tabla de bocas es `VISEMAS_` y se suma al reposo de cada personaje.

## Revisar en el navegador

`P.web("vera")` exporta los gestos y la toma al visor three.js de la carpeta `cast`, junto al `.blend`. Se abre con `cast/abrir-cast.cmd`; detalles en `cast/LEEME.md`. Los nombres de los compases van en `toma.compases` de la ficha. Las notas de revisión quedan en `cast/salida/notas-<personaje>.json`.

## Carpetas

`partes/` construye un personaje (`piezas.py`: piezas opcionales) · `matriz/` construye la cabeza base · `revision/` compara con la matriz (`contra_matriz.py`), valida fichas y tomas (`fichas.py`: un campo nuevo se añade ahí, en `CAMPOS_`) y repasa la animación (`animacion.py`, la técnica; `principios.py`, los 12 principios) · `partes/emociones.py` guarda las recetas de cada emoción · `herramientas/` exporta por lotes y graba la voz · `partes/rapido.py` hace las cuentas pesadas de la exportación · `nombres.py` es la única fuente de la nomenclatura.

## Que parezca una niña y no una persona mayor

`o_bolsa` −0.5, `cuenca.o_ojo` fijo en 0.2–0.3 (sin aro bajo el ojo), `n_sin_fosas` 1 con `nariz.escala` cerca de 0.4, `comisura` casi 0, `ojo` 1.35 o más con `iris_tam` grande, `parpado_tono` 1, `rabillo` 0, cejas finas y cuello estrecho. Para que sea dulce y no dura: mejillas llenas (`r_mejillas` 0.9, `r_papada` 0.5), `r_mandibula_ancha` ≤ 0, mentón pequeño (`m_redondo` 0.3) y ceño casi a cero; la seriedad, solo en la mirada y una boca pequeña.
