# Procesos

Recetas paso a paso. Todas suponen Blender abierto con `personajes.blend` y el sistema cargado:

```python
import sys; sys.path.insert(0, bpy.path.abspath("//_modelado/sistema"))
import personajes as P
```

- [Qué ejecuto según lo que he cambiado](#qué-ejecuto-según-lo-que-he-cambiado)
- [Crear un personaje](#crear-un-personaje)
- [Cambiar un personaje](#cambiar-un-personaje)
- [Añadir gestos](#añadir-gestos)
- [Crear una toma](#crear-una-toma)
- [Crear una toma con voz](#crear-una-toma-con-voz)
- [Exportar a CAST](#exportar-a-cast)
- [Revisar en CAST](#revisar-en-cast)
- [Cambiar la matriz](#cambiar-la-matriz)
- [Ampliar el sistema](#ampliar-el-sistema)
- [Comprobar](#comprobar)
- [Volver atrás](#volver-atrás)

## Qué ejecuto según lo que he cambiado

```mermaid
flowchart TD
  A["<b>Editar</b><br/>ficha, toma, correcciones o matriz"]:::dato --> B(["<b>P.actualiza</b>"]):::paso
  B --> C{"¿Queda algo<br/>pendiente?"}:::control
  C -->|"sí: perdería retoques a mano"| D{"¿Importan?"}:::control
  D -->|"no"| E(["<b>P.actualiza</b> con<br/>pierde_retoques=True"]):::paso --> F
  D -->|"sí"| G(["Pasarlos a la ficha<br/>o a la toma"]):::paso --> E
  C -->|"no"| F{"<b>P.comprueba</b><br/>¿devuelve vacío?"}:::control
  F -->|"no"| A
  F -->|"sí"| H["<b>Guardar, exportar<br/>y mirar en CAST</b>"]:::fin
  classDef dato fill:#FFF0D1,stroke:#E8B860,color:#1F2328
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef control fill:#FFE3EC,stroke:#EE8FB0,color:#1F2328
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

`P.actualiza()` busca qué ha cambiado y hace solo lo necesario, en este orden: voz, matriz, personajes y animación. `P.actualiza("vera")` se limita a un personaje. Antes guarda una copia; el `.blend` lo guardas tú.

| Has cambiado | Lo que hace |
|---|---|
| Rasgos, pelo o ropa de una ficha | Rehace al personaje en su sitio y le devuelve sus tomas |
| Gestos o tomas | Vuelve a poner solo los tramos afectados |
| Frases de una toma | Graba la voz y vuelve a poner la toma |
| `partes/limites.py` | Repite las correcciones en todos |
| `matriz/` | La reconstruye y la lleva a todos |
| El código de `partes/` que construye | Rehace a los personajes que lo usan |

Para saber qué falta sin tocar nada, `P.al_dia()`. También lo incluye `P.comprueba`, y `exporta.cmd` se niega a exportar algo anticuado.

Dos cambios no pasan por ahí: con `personajes.py` o `nombres.py`, reinicia Blender; con `cast/scss`, ejecuta `compilar.cmd` y recarga CAST.

### Retoques a mano

El sistema recuerda cómo dejó cada pieza y cada tramo de animación, así que sabe qué has cambiado tú: `P.retoques()` lo lista. `P.actualiza` no los pisa: deja ese personaje o esa toma en `pendiente` y dice qué se perdería.

- **Piezas de malla:** `P.hereda` y `P.limites` las respetan; rehacer al personaje, no.
- **Claves de animación:** se exportan tal cual mientras la toma no cambie.

Si un cambio de código no afecta al resultado, o quieres dejar al personaje como está, `P.da_por_bueno("vera")` lo marca al día sin tocarlo.

## Crear un personaje

1. Parte del que más se parezca:

   ```python
   P.ficha_nueva("noa", desde="priya", peinado="mono", piel=[230, 190, 160], E={"ojo": 1.2})
   ```
2. Constrúyelo con `P.crear("noa")`. Se coloca en el primer hueco libre.
3. Afina `fichas/noa.json` y repite con `P.actualiza("noa")`. Todos los campos están en [LEEME.md](../_modelado/sistema/LEEME.md#ficha).
4. Llévalo al límite con `P.estres("noa")` y mira dónde se rompe.
5. Prueba gestos y tomas ajenos con `P.ensayo("noa")`.
6. `P.comprueba("noa", completo=True)` hasta que devuelva `{}`.
7. Guarda el `.blend` y exporta.

## Cambiar un personaje

| Quieres | Haz | Se conservan los retoques a mano |
|---|---|---|
| Cambiar rasgos, pelo o ropa | Editar la ficha y `P.actualiza(n)` | Sí: si los hay, avisa antes |
| Rehacerlo desde cero | `P.crear(n, rehacer=True)` | No |
| Pasarle una mejora de la matriz | `P.hereda(n)` | Sí |
| Repetir las correcciones de animación | `P.limites(n)` | Sí |
| Añadir una pieza modelada a mano | Nómbrala `<personaje>_<pieza>` y ejecuta `P.ordenar()` | Sí |
| Quitarlo de la escena | `P.quitar(n)`; la ficha se queda | No |

## Añadir gestos

1. Busca la expresión en vivo, sin guardar nada:

   ```python
   P.gesto("vera", {"mandibula": .6, "int": 1.4, "comisura": -.3})
   ```
2. Cuando funcione, cópiala al campo `gestos` de la ficha con un nombre.
3. Pruébala en otras caras: `P.gesto("omar", P.ficha("vera")["gestos"]["sorpresa"])`.
4. `P.gesto("vera")` vuelve al reposo.

La fuerza de un gesto está en la asimetría.

## Crear una toma

1. Decide primero qué siente el personaje en cada momento y escribe el boceto:

   ```python
   P.boceto("noticia", [("calma", 40), ("sorpresa", 45, 1), ("tristeza", 70, .6, "Lo entiende")])
   ```

   Cada compás es `(emoción, fotogramas, fuerza, nombre)`. Las emociones están en `P.emociones()`. Se guarda en `tomas/noticia.json` con anticipaciones, pasadas, asientos y desfases ya puestos.
2. Ponla: `P.toma("vera", "noticia")`.
3. Corrige lo que diga el repaso hasta que `P.repasa("vera")` devuelva `{}`. Si un aviso es una decisión, decláralo en `adrede`.
4. Edita el JSON hasta que la actuación sea tuya. El boceto es un punto de partida.
5. Exporta y mírala a velocidad real.

```mermaid
flowchart TD
  A["<b>Intención</b><br/>qué siente, cuánto, qué manda"]:::dato --> B(["<b>P.boceto</b><br/>escribe tomas/id.json"]):::paso
  B --> C(["<b>P.toma</b><br/>la pone y la repasa"]):::paso
  C --> D{"¿Hay avisos?"}:::control
  D -->|"es un error"| E(["Editar el JSON"]):::paso
  D -->|"es a propósito"| F(["Declararlo en adrede"]):::paso
  E & F --> C
  D -->|"no"| G(["<b>P.web</b>"]):::paso
  G --> H{"En CAST:<br/>¿se entiende y emociona?"}:::control
  H -->|"no: dejar notas"| E
  H -->|"sí"| I["<b>Toma terminada</b>"]:::fin
  classDef dato fill:#FFF0D1,stroke:#E8B860,color:#1F2328
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef control fill:#FFE3EC,stroke:#EE8FB0,color:#1F2328
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

La guía completa, con tiempos y lista de revisión, está en [ANIMACION.md](../_modelado/sistema/ANIMACION.md).

## Crear una toma con voz

1. Añade `frases` a la toma: texto, fotograma, ritmo, tono y palabras acentuadas.
2. `P.voz("noticia")` graba la voz guía sin internet y calcula qué boca toca en cada fotograma.
3. `P.toma("vera", "noticia")`.
4. Si cambias una frase, repite `P.voz`: la comprobación avisa si el texto y la voz no coinciden.

```mermaid
sequenceDiagram
  participant T as tomas/id.json
  participant P as P.voz
  participant W as Voz de Windows
  participant B as P.toma
  participant C as CAST
  T->>P: frases, ritmo, tono y acentos
  loop cada frase, en voz normal y grave
    P->>W: texto
    W-->>P: sonido, visemas y palabras
  end
  P->>P: encaja los visemas en el sonido real
  P-->>T: id.wav, id-grave.wav, id.habla.json
  T->>B: bocas por fotograma
  B->>B: suma cada boca al reposo del personaje
  B->>C: P.web lleva el plano y su WAV
```

## Exportar a CAST

| | `P.web("noa")` | `herramientas\exporta.cmd noa omar` |
|---|---|---|
| Dónde | Blender abierto, que se queda esperando | Segundo plano |
| Qué exporta | Lo que hay en la línea de tiempo | El `.blend` **guardado**. Añade lo que falte: gestos, tomas o prueba de estrés |
| Retoques a mano en la línea de tiempo | Salen | Salen |
| Si algo está anticuado | Avisa | No lo exporta |
| Comprobaciones | Avisa | No instala lo que no las pasa |
| Para | Un personaje, probar | Varios, entrega |

```mermaid
flowchart TD
  A(["<b>exporta.cmd</b>"]):::paso --> B{"¿Existen las fichas?"}:::control
  B -->|"no"| X["Lista los nombres válidos<br/>salida 1"]:::control
  B -->|"sí"| C(["Copia temporal del .blend<br/>guardado y del sistema"]):::paso
  C --> D(["Un Blender por personaje<br/>de dos en dos"]):::paso
  D --> E(["Añade las tomas, gestos<br/>o estrés que falten"]):::paso
  E --> F{"<b>P.comprueba</b>"}:::control
  F -->|"avisos o algo anticuado"| Y["No se instala<br/>CAST conserva el anterior<br/>salida 2"]:::control
  F -->|"vacío"| G["<b>Instalado en CAST</b><br/>salida 0"]:::fin
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef control fill:#FFE3EC,stroke:#EE8FB0,color:#1F2328
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

Para una prueba rápida, `P.web("noa", solo=["tarta"])` exporta un plano. Sustituye al archivo entero: los demás planos no se ven hasta exportar otra vez.

## Revisar en CAST

1. `cast\abrir-cast.cmd`.
2. Mira el plano a velocidad real, después al 25 %, y después solo en silueta.
3. Pulsa **N** donde algo falle y escribe qué ves.
4. Las notas quedan en `cast/salida/notas-<personaje>.json`, con el fotograma de Blender para ir directo.
5. En Blender, `P.notas("vera")` las lista y `P.notas("vera", ve=0)` te lleva al fotograma de la primera.
6. Corrige, exporta y vuelve a la ventana: la versión nueva se carga sola en el mismo fotograma.

| Tecla | Acción |
|---|---|
| Espacio | Reproducir o parar |
| ← → | Un fotograma; con Mayús, a la clave siguiente |
| 1 2 3 4 | Frente, tres cuartos, perfil, cara |
| I, F | Principio y fin del tramo |
| C | Papel cebolla |
| N | Nota |

## Cambiar la matriz

Afecta a todo el reparto.

1. Edita `matriz/*.py`.
2. `P.rehacer_matriz()` y prueba en un personaje: `P.actualiza("vera")`.
3. `P.comprueba("vera", completo=True)`.
4. Cuando te convenza, `P.actualiza()` la lleva a los demás, incluido `test`.
5. `P.comprueba(completo=True)`, guarda y exporta el reparto entero.

```mermaid
flowchart TD
  A["Editar <b>matriz/</b>"]:::dato --> B(["<b>P.rehacer_matriz</b>"]):::paso
  B --> C(["<b>P.actualiza</b><br/>en un personaje"]):::paso
  C --> D{"<b>P.comprueba</b> con completo=True<br/>y verlo: ¿convence?"}:::control
  D -->|"no"| A
  D -->|"sí"| E(["<b>P.actualiza</b><br/>en todos"]):::paso
  E --> F["<b>Comprobar, guardar<br/>y exportar el reparto</b>"]:::fin
  classDef dato fill:#FFF0D1,stroke:#E8B860,color:#1F2328
  classDef paso fill:#DDF5F9,stroke:#6CC5D3,color:#1F2328
  classDef control fill:#FFE3EC,stroke:#EE8FB0,color:#1F2328
  classDef fin fill:#DEF5E3,stroke:#7CCB8E,color:#1F2328
```

## Ampliar el sistema

| Añadir | Dónde |
|---|---|
| Un peinado | Función `p_<nombre>` en `partes/persona.py`. Se reconoce sola |
| Un campo de ficha | Úsalo en `partes/`, decláralo en `CAMPOS_` (`revision/fichas.py`) y documéntalo en `LEEME.md` |
| Un control de la cara | Clave nueva en `matriz/claves.py` y luego el proceso de la matriz |
| Una emoción | `EMOCIONES_` en `partes/emociones.py` |
| Una pose de estrés | `ESTRES_` en `partes/estres.py` |
| Una pieza única | `extras/<nombre>.py` y `"extra": "<nombre>"` en la ficha |
| Una función pública | `personajes.py` y su línea en [referencia.md](referencia.md) |

## Comprobar

```python
P.comprueba()                         # todo el reparto, rápido
P.comprueba("noa", completo=True)     # añade labios, cejas y párpados
```

| Comprobación | Qué mira |
|---|---|
| `P.revisar` | Fichas y tomas mal escritas, nombres, piezas contra la matriz, controladores rotos |
| `P.repasa` | Técnica y 12 principios en las tomas puestas |
| `P.al_dia` | Que la escena corresponda a las fichas, las tomas y el código de ahora |
| `P.labios` | Más de cien bocas |
| `P.cejas` | Codos y cejas hundidas o despegadas |
| `P.parpados` | Rendijas, y blanco o pestañas donde no tocan |

`{}` siempre significa «nada que corregir».

La documentación tiene su propio control, que busca funciones y campos sin documentar, enlaces rotos y rutas personales:

```bat
python _modelado\sistema\herramientas\comprueba_docs.py
```

Sin Python instalado, vale el de Blender: `blender -b --python _modelado\sistema\herramientas\comprueba_docs.py`.

## Volver atrás

`crear`, `quitar` y `rehacer_matriz` guardan antes una copia en `_modelado/copias`, y `P.copia("etiqueta")` hace una cuando quieras. Para recuperarla, ábrela y guárdala como `personajes.blend`.

Las copias no se borran solas ni se suben al repositorio. Para versiones de verdad, usa Git.
