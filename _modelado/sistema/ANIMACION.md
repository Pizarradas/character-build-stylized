# Animar un plano

Guía para escribir y corregir las tomas (`toma` de la ficha y `tomas/<id>.json`). Los campos están explicados en `LEEME.md`, apartado «Tomas»; aquí está cómo usarlos bien.

## Orden de trabajo

1. **Escribe los compases** antes que las claves: qué pasa, en qué fotograma, **qué siente**, con cuánta fuerza y qué parte del cuerpo manda (apartado siguiente). `P.boceto` escribe la toma entera a partir de eso.
2. **Poses clave** en `cara` y `cuerpo`. Cada una debe entenderse en silueta (en CAST, dibujo «Silueta»).
3. **Anticipación, pasada y asiento** alrededor de cada cambio grande.
4. **Desfases**: ojos, cabeza, cuello, torso y pelo no llegan a la vez.
5. **Mirada y parpadeos**: `contacto`, golpes de vista y un parpadeo por cambio de idea.
6. `P.toma("vera")` y `P.repasa("vera")` hasta que devuelva `{}`.
7. `P.web("vera")` y míralo en CAST a velocidad real, y después al 25 %. El repaso mide; si el plano cuenta algo, se decide mirando.

Si cambias una ficha, una toma o sus frases, ejecuta `P.actualiza("vera")`: la línea de tiempo guarda las claves viejas hasta entonces, y solo vuelve a poner lo que ha cambiado. `P.repasa` y `P.web` solo cuentan las tomas que están puestas; `P.ensayo("vera")` las pone todas. Si cambias `partes/habla.py`, ejecuta antes `P.voz("<id>")`.

## Primero, la emoción

Cada compás declara su intención. Sin ella el vigilante no puede juzgar la toma, y lo avisa.

```json
{"f": 51, "nombre": "Incredulidad", "siente": "incredulidad", "fuerza": 1, "manda": "cejas", "nota": "Estalla hacia arriba, se pasa y se asienta."}
```

- `siente`: una palabra, la emoción, no la acción. «Se gira» no es una emoción; «desconfianza», sí.
- `fuerza`: de 0 a 1, comparada con el resto del plano. Un solo momento llega a 1; si todos son fuertes, ninguno lo es.
- `manda`: la parte que se mueve primero: `ojos`, `parpados`, `cejas`, `boca`, `cabeza` o `cuerpo`. En una emoción que nace de dentro mandan los ojos; en una decisión, la cabeza.
- `paso`: `true` en un compás que solo prepara el siguiente y no sostiene una pose.

Cómo se mueve cada emoción (recetas en `partes/emociones.py`; `P.emociones()` las lista):

| Emoción | Cuerpo | Cambio | Manda |
|---|---|---|---|
| Calma | casi quieto, ladeo leve | 8 fotogramas | párpados |
| Alegría | sube y se abre | 4, con rebote | cejas |
| Tristeza | baja y se encoge, mirada al suelo | 11, sin prisa | ojos |
| Miedo | hacia atrás y congelado, tiembla | 3 | ojos |
| Ira | hacia delante y abajo | 4, tras 6 de aviso | cejas |
| Asco | se aparta y se ladea | 5 | boca |
| Sorpresa | atrás y arriba, se estira | 3, tras 5 de aviso | cejas |
| Ternura | se ladea mucho | 9 | párpados |
| Duda | gira y mira de lado | 6 | ojos |
| Picardía | baja la barbilla, una ceja arriba | 5 | ojos |
| Orgullo | barbilla arriba, mira desde lo alto | 7 | cabeza |
| Vergüenza | se gira y baja, aparta la mirada | 6 | ojos |

Lo pesado (tristeza, ternura) tarda; lo que asusta va rápido. Una emoción no salta a la siguiente: la suelta, parpadea y entra en la otra.

## Boceto con los principios puestos

```python
P.boceto("noticia", [("calma", 40), ("sorpresa", 45, 1), ("tristeza", 80, .6, "Lo entiende")])   # (emoción, fotogramas[, fuerza[, nombre]])
P.toma("vera", "noticia")
```

Escribe `tomas/noticia.json` con anticipación, pasada y asiento, arcos, desfases, mirada, parpadeos y deriva. Es el punto de partida, no el resultado: ajusta los tiempos, quita lo que sobre y busca un detalle que solo haría ese personaje. No pisa una toma que ya exista y no pone voz.

## Los 12 principios en este sistema

| Principio | Dónde se controla | Regla práctica |
|---|---|---|
| Estirar y encoger | `estira` | 0.94–0.97 al anticipar, 1.03–1.06 en el estallido, y vuelta a 1 en 3–4 fotogramas |
| Anticipación | clave previa en `cuerpo` y `cara` | 4–6 fotogramas en sentido contrario; cuanto mayor el gesto, más larga |
| Puesta en escena | `contacto`, `up`, `low` | si importa la mirada, la pupila se ve: el párpado se abre un poco cuando el ojo llega |
| Pose a pose | `cara`, `cuerpo` | pocas claves y claras; entre medias, solo las que cambian el arco o el ritmo |
| Acción continuada y solapada | `desfase`, `retraso`, `vuelo` | manda la cabeza; el cuello llega 1 fotograma después, el torso 2 y el pelo solo |
| Entradas y salidas lentas | distancia entre claves | el asiento es una clave con `fuerza` 1 tras otra con 1.1 |
| Arcos | cabeceo a mitad de un giro | en un giro o una negación, la cabeza baja 3–6° en el centro |
| Acción secundaria | torso, cejas, respiración | acompaña y no distrae: 20–35 % de lo que gira la cabeza |
| Ritmo | fotogramas entre claves | tabla siguiente |
| Exageración | `fuerza` | 1.1–1.15 en la pasada; la fuerza viene de la asimetría |
| Dibujo sólido | cabeza y torso con ladeo | ninguna pose de frente y recta; un ladeo de 2–10° le da volumen |
| Atractivo | cejas, boca, silueta | una ceja distinta de la otra; ojos y boca nunca compiten por la atención |

## Tiempos a 24 fps

| Qué | Fotogramas |
|---|---|
| Golpe de vista | 2, con clave de salida y de llegada; la cabeza sale 2–4 después |
| Parpadeo | 2 cerrar, 1–2 cerrado, 3 abrir. Lento, con intención: 3, 2–3 y 4 |
| Cambio de cejas | 3–10 |
| Cambio de gesto | 3–4 tras la anticipación |
| Reacción a un estímulo | unos 6 |
| Pausa para que se lea una idea | 6 como mínimo |
| Vocal acentuada | la boca, abierta en el fotograma del golpe o uno antes, y a la vez que el acento del cuerpo |

## Golpe de vista: cómo se escribe

Hacen falta dos claves de mirada: una que sujeta y otra que llega.

```json
{"f": 13, "solo": ["mirada"], "mas": {"yaw": -18}},
{"f": 15, "solo": ["mirada"], "mas": {"yaw": 0}}
```

Sin la primera, el ojo resbala desde la clave anterior. Las entradas sin `solo` guardan también la mirada, desplazada por `desfase.mirada`: con −2, una entrada en el 6 cae en el 4 y pisa la que hubiera ahí. Para evitarlo en una sola entrada: `"desfase": {"mirada": 0}`.

Si una entrada no dice adónde mira, en el propio personaje vale su mirada de reposo; en otro, la del personaje para el que se escribió.

## El vigilante: `P.repasa`

Toda toma pasa por él sin pedirlo: al ponerla (`P.toma`, `P.ensayo`) y al exportarla (`P.web`, que lo devuelve en `repaso`). Avisa, no impide. Una toma está lista cuando devuelve `{}`.

```mermaid
flowchart TD
  A["<b>Aviso de P.repasa</b><br/>principio, fotograma y qué hacer"]:::dato --> B{"¿Lo ves al mirar<br/>ese fotograma?"}:::control
  B -->|"no está claro"| C(["Mirarlo en CAST<br/>a velocidad real y al 25 %"]):::paso --> B
  B -->|"sí"| D{"¿Lo has decidido tú<br/>y sabes explicar por qué?"}:::control
  D -->|"sí"| E(["Clave del principio en adrede<br/>y el porqué en la nota del compás"]):::paso
  D -->|"no"| F{"¿Pasa en más<br/>personajes o gestos?"}:::control
  F -->|"sí"| G(["Corregir en la raíz<br/>matriz/ o partes/limites.py"]):::paso
  F -->|"no"| H(["Corregir las claves<br/>de la toma"]):::paso
  E & G & H --> I["<b>Volver a poner la toma</b><br/>hasta que no haya avisos"]:::fin
  classDef dato fill:#FFF0D1,stroke:#E8B860,color:#1F2328
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef control fill:#FFE3EC,stroke:#EE8FB0,color:#1F2328
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

Mide los 12 principios sobre las curvas, sin contar la respiración ni la deriva automáticas (`revision/principios.py`):

| Principio | Avisa si | Clave para `adrede` |
|---|---|---|
| 1 Estirar y encoger | un compás de `fuerza` 0.7 o más no se estira ni se encoge; se queda deformado; sale de 0.90–1.12 | `estirar` |
| 2 Anticipación | un movimiento rápido de cabeza sale sin contrario, sin encogerse, sin parpadeo y sin que los ojos vayan antes | `anticipacion` |
| 3 Puesta en escena | falta la intención de un compás, o no para 6 fotogramas para que se lea | `escena` |
| 4 Pose a pose | un compás casi no se distingue del anterior | `poses` |
| 5 Acción solapada | cabeza y torso van a la vez; la parte que `manda` no sale primero | `solapada` |
| 6 Entradas y salidas lentas | la cabeza arranca y para en seco; una ceja salta en un fotograma | `lentas` |
| 7 Arcos | un giro de 14 grados o más va en línea recta | `arcos` |
| 8 Acción secundaria | los hombros no acompañan o compiten; pausas sin respiración; mucho rato sin parpadear | `secundaria` |
| 9 Ritmo | todos los compases, o todos los movimientos, duran lo mismo | `ritmo` |
| 10 Exageración | un compás fuerte no se pasa de su pose; todos tienen la misma fuerza; el más fuerte es de los que menos cambian | `exageracion` |
| 11 Dibujo sólido | la pose sostenida queda recta y de frente | `solido` |
| 12 Atractivo | los dos lados de la cara iguales y la cabeza recta | `atractivo` |

Un principio se puede romper a propósito, pero se declara: `"adrede": ["arcos"]` en la toma. Si no sabes explicar por qué, corrígelo.

**Lo que no mide:** si emociona. `{}` significa que no hay errores conocidos, no que la actuación sea buena. Eso se decide mirando el plano.

Además comprueba la técnica:

| Aviso | Arreglo |
|---|---|
| Los ojos dan un golpe al revés | clave de mirada con el valor equivocado justo antes del cambio |
| La mirada tarda *n* fotogramas | falta la clave que sujeta, 2 antes de la llegada |
| Dos claves de mirada en el mismo fotograma | mueve una o quítale el desfase |
| Ojos cerrados más de 5 fotogramas | acorta el parpadeo |
| El párpado tapa la pupila | sube `up`, baja `pitch`, o decláralo en `adrede` |
| Acentos sin vocal abierta, o acento con la boca cerrada | repite `P.voz`; revisa `acentos` y `abre` |
| El torso no acompaña | añade `torso` en `cuerpo`, o decláralo en `adrede` |
| Cabeza congelada | `vida.deriva`, o una clave que derive |
| La cabeza frena a mitad de un movimiento | sobra una clave, o le falta pasar de largo |

No mira los choques entre piezas ni la malla. Para la malla está `P.estres`.

## Revisión final en CAST

- **A velocidad real:** ¿se entiende sin leer los compases?
- **La emoción:** tapa la columna `siente`, mira cada compás y di qué siente. Si no coincide, cambia la pose antes que el tiempo.
- **Solo los ojos, solo la boca, solo la silueta:** ¿cuentan los tres lo mismo?
- **Entre compases:** ¿se ve el momento en que cambia de idea?
- **Al 25 %:** ¿algún fotograma salta?
- **Arco de la nariz:** curvas limpias; puntos juntos al salir y al llegar.
- **Papel cebolla:** ¿la anticipación va de verdad en sentido contrario?
- **Silueta:** ¿se distinguen los compases entre sí?
- **De perfil y a 60°:** cejas, pelo y ropa no se atraviesan.

## Límites

Los límites conocidos de la malla están en [Problemas y límites](../../docs/problemas.md#límites-conocidos).
