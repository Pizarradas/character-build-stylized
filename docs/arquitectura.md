# Arquitectura

## La idea

**Un personaje no se modela: se describe.** Una ficha JSON dice en qué se diferencia de una cabeza matriz común, y el generador construye el resto. Lo mismo con la animación: una toma es un JSON con poses, tiempos e intención.

Así, una mejora en la matriz llega a todos, un gesto sirve para cualquier cara y todo se puede comparar, comprobar y versionar como texto.

```mermaid
flowchart TD
  FU["<b>source_head</b><br/>cabeza modelada a mano"]:::dato -->|"P.rehacer_matriz"| MA
  MA["<b>Matriz</b><br/>piezas base_* y sus claves<br/>matriz/matriz.py"]:::nucleo --> CR
  FI["<b>Ficha</b><br/>fichas/nombre.json"]:::dato --> CR
  CR(["<b>P.crear</b><br/>construye el personaje"]):::paso --> PE["<b>Personaje</b><br/>en personajes.blend"]:::nucleo
  TO["<b>Toma</b><br/>tomas/id.json"]:::dato --> AN
  PE --> AN(["<b>P.toma · P.ensayo</b><br/>animan la línea de tiempo"]):::paso
  AN --> CO{"<b>P.comprueba</b><br/>¿correcto y al día?"}:::control
  CO -->|"no: corregir"| TO
  CO -->|"anticuado"| AC(["<b>P.actualiza</b><br/>rehace solo lo que falta"]):::paso
  AC --> CO
  CO -->|"sí"| EX(["<b>P.web · exporta.cmd</b><br/>mide y comprime la malla"]):::paso
  EX --> MO["<b>Modelos</b><br/>GLB + JSON + WAV<br/>en cast/modelos"]:::nucleo
  MO --> CA["<b>CAST</b><br/>se mira a velocidad real"]:::fin
  CA -->|"notas: P.notas"| TO
  classDef dato fill:#FFF0D1,stroke:#E8B860,color:#1F2328
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef nucleo fill:#1463FF,stroke:#0B4BD0,color:#FFFFFF
  classDef control fill:#FFE3EC,stroke:#EE8FB0,color:#1F2328
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

## Sistema de personajes

Todo cuelga de `personajes.py`, que se importa como `P`. Los demás archivos no son módulos: `P` los lee y ejecuta en un espacio de nombres limpio cada vez, así que un cambio en `partes/` o en un JSON se nota en la siguiente llamada. Un cambio en `personajes.py` o `nombres.py` sí exige reiniciar Blender o volver a importar.

| Carpeta | Contenido |
|---|---|
| `fichas/` | Un JSON por personaje. `test` es un banco de poses, no un personaje |
| `matriz/` | Construye la cabeza base: malla, cuencas, nariz, labios, dientes y todas las claves de forma |
| `partes/` | Construye un personaje a partir de la matriz, lo anima y lo exporta |
| `revision/` | Las comprobaciones. No cambian nada |
| `tomas/` | Planos que sirven para cualquier personaje, con su voz |
| `extras/` | Código para piezas únicas (`ruby`) |
| `herramientas/` | Exportación por lotes, grabación de voz y control de la documentación |

### Qué hace `P.crear`

1. Valida la ficha. Si algo está mal escrito, se detiene sin tocar la escena.
2. Guarda una copia del `.blend` y retira al personaje si ya estaba.
3. Copia la matriz y le aplica rasgos, colores, pelo, ropa y accesorios.
4. Vincula las piezas: cejas, nariz, labios, barba y arrugas siguen los controles de la cara mediante controladores.
5. Aplica `limites`: las correcciones que evitan roturas en poses extremas.
6. Monta el esqueleto (`torso` > `neck` > `head`) y el movimiento del pelo.
7. Coloca cada pieza en su colección y con su nombre.

Si falla a medias, retira los restos.

```mermaid
flowchart TD
  A(["<b>P.crear</b>"]):::paso --> B{"¿La ficha es válida?<br/>revision/fichas.py"}:::control
  B -->|"no"| X["Se detiene y dice qué falla<br/>la escena no cambia"]:::control
  B -->|"sí"| D(["Copia del .blend<br/>y retirada del anterior"]):::paso
  D --> E(["<b>Cara, rasgos, pelo, ropa</b><br/>partes/persona.py<br/>partes/cara.py · partes/piezas.py"]):::paso
  E --> F(["<b>Vínculos</b><br/>partes/seguir.py<br/>partes/vinculos.py"]):::paso
  F --> G(["<b>Correcciones</b><br/>partes/limites.py"]):::paso
  G --> H(["<b>Esqueleto y pelo</b><br/>partes/esqueleto.py<br/>partes/vuelo.py"]):::paso
  H --> I["<b>Personaje montado</b><br/>nombres y colecciones"]:::fin
  E & F & G & H -.->|"si algo falla"| Y["Retira los restos<br/>y avisa"]:::control
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef control fill:#FFE3EC,stroke:#EE8FB0,color:#1F2328
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

### Cómo se mueve una cara

La cara usa **claves de forma**, no huesos. El mismo nombre de clave existe en la cara y en las piezas que la acompañan, y un controlador por clave las mantiene unidas. Sobre los controles que se usan a mano hay correctores automáticos (`abierta*`, `abertura`, `asienta`, `abre`, `boca_honda`…) que no se tocan: arreglan de serie lo que, si no, habría que corregir en cada animación.

### Línea de tiempo

Todos los personajes van a 24 fps y reparten la línea de tiempo igual:

| Fotogramas | Contenido |
|---|---|
| 1–100 | Gestos de la ficha, uno cada 20 |
| 101 | Toma principal |
| 301–600 | Prueba de estrés, 30 poses de 10 fotogramas |
| 701–877 | Toma «tarta» |
| 901–1105 | Toma «secreto» |
| 1151 en adelante | Tomas nuevas |

`P.revisar` avisa si dos tomas se pisan.

## Exportación

glTF no conoce retículas, subdivisión ni controladores, así que no se puede exportar el montaje tal cual. `partes/web.py` hace esto:

1. Recorre cada fotograma y mide la malla final.
2. Separa el movimiento rígido, que guarda en nodos (cabeza, cuello, torso, ojos, huesos del pelo).
3. Comprime lo que queda en morph targets: busca las pocas formas cuya mezcla reproduce todos los fotogramas, y añade formas hasta que el error baja del límite.
4. Escribe un GLB estándar y un JSON con planos, compases y claves.

```mermaid
flowchart TD
  A["<b>Línea de tiempo</b><br/>claves, controladores,<br/>subdivisión, huesos"]:::dato --> B(["Mide la malla final<br/>en cada fotograma"]):::paso
  B --> C(["Separa lo rígido"]):::paso
  C -->|"cabeza, cuello, ojos…"| D["Nodos animados"]:::nucleo
  C -->|"lo que se deforma"| E(["Añade una forma<br/>partes/rapido.py"]):::paso
  E --> F{"¿Error por<br/>debajo del límite?"}:::control
  F -->|"no"| E
  F -->|"sí"| G["Morph targets"]:::nucleo
  D & G --> H["<b>GLB + JSON</b>"]:::fin
  classDef dato fill:#FFF0D1,stroke:#E8B860,color:#1F2328
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef nucleo fill:#1463FF,stroke:#0B4BD0,color:#FFFFFF
  classDef control fill:#FFE3EC,stroke:#EE8FB0,color:#1F2328
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

El error máximo queda en `error_max`, en unidades de Blender; la cabeza mide unas 2.

El numpy de Blender no trae una librería rápida de álgebra, y ese paso 3 se comía casi todo el tiempo. `partes/rapido.py` hace la misma cuenta por trozos y en varios hilos.

## CAST

Página estática y un servidor mínimo de Node, sin dependencias.

| Archivo | Papel |
|---|---|
| `herramientas/servidor.mjs` | Sirve los archivos y guarda lo que genera el visor |
| `js/app.js` | Estado, mandos, listas, notas y atajos |
| `js/escena.js` | three.js: carga, cámaras, papel cebolla, arco, silueta |
| `js/carta.js` | Carta de rodaje: una fila por control, un punto por clave |
| `js/voz.js` | Voz guía sincronizada |
| `js/salida.js` | Vídeo, tira, imagen e informe |
| `js/paneles.js` | Paneles que cambian de tamaño |

```mermaid
flowchart TD
  M["<b>cast/modelos</b><br/>GLB, JSON y voz"]:::dato --> S(["<b>servidor.mjs</b><br/>127.0.0.1:4178"]):::paso
  S --> A["<b>app.js</b><br/>estado y mandos"]:::nucleo
  A --> E(["escena.js<br/>dibuja con three.js"]):::paso
  A --> C(["carta.js<br/>claves en el tiempo"]):::paso
  A --> V(["voz.js<br/>sonido sincronizado"]):::paso
  A --> O(["salida.js<br/>vídeo, tira, informe"]):::paso
  O & A -->|"guardar"| S2(["servidor.mjs"]):::paso
  S2 --> F["<b>cast/salida</b><br/>notas y archivos"]:::fin
  classDef dato fill:#FFF0D1,stroke:#E8B860,color:#1F2328
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef nucleo fill:#1463FF,stroke:#0B4BD0,color:#FFFFFF
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

El servidor solo escucha en `127.0.0.1`, solo sirve las carpetas públicas y solo escribe en `salida/`, con nombres y tamaños limitados.

Los estilos son [SYX](https://github.com/Pizarradas/syx) con un tema propio en `scss/tema`. `css/` es el resultado compilado y se versiona, para que CAST funcione sin compilar.

## Qué está al día

Cada personaje guarda en `<nombre>_root["al_dia"]` dos clases de huella, y la matriz las suyas en `base_face`. Las calcula `revision/al_dia.py`:

- **Con qué se hizo:** ficha, código que lo construye, correcciones, matriz y cada toma ya adaptada a su cara. Si no coincide con los archivos, está anticuado.
- **Cómo quedó:** la forma de cada pieza y las claves de cada tramo. Si no coincide con la escena, lo ha retocado alguien.

La huella del código ignora comentarios y espacios, y añadir un peinado nuevo no afecta a los personajes que no lo llevan. Toda orden que cambia a un personaje actualiza su registro.

## Decisiones

| Decisión | Por qué |
|---|---|
| Corregir en la matriz y no en cada toma | Los labios se retocaban plano a plano. Ahora las correcciones miden la apertura real de la boca y valen para gestos que aún no existen |
| Las tomas se escriben sobre `vera` y se adaptan | Lo que depende de la cara (cejas, ojo, boca) se traslada como diferencia respecto al reposo de cada personaje |
| Comprobar principios de animación con medidas | Detectan errores conocidos sin mirar cada plano. No sustituyen a mirarlo: `{}` no significa que la actuación emocione |
| Un aviso intencionado se declara (`adrede`) | Romper un principio está permitido; hacerlo sin saberlo, no |
| Rechazar nombres desconocidos en fichas y tomas | Una errata se aceptaba en silencio y no hacía nada |
| Saber de qué versión sale cada cosa, y negarse a exportar lo anticuado | Con una ficha cambiada se exportaba la cara vieja sin avisar |
| No pisar retoques a mano sin permiso | El sistema no puede reproducirlos; quien los hizo, tampoco siempre |
| Exportar en segundo plano, de dos en dos | Con tres a la vez cada proceso tardaba el doble y el equipo se atascaba |
| No versionar los modelos exportados | Ocupan más de 200 MB, cambian enteros en cada exportación y se regeneran |
| Visor propio en vez de vídeo | Permite medir, comparar personajes en el mismo fotograma y dejar notas que apuntan al fotograma de Blender |
