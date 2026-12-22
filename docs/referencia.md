# Referencia de `P`

Funciones públicas de `_modelado/sistema/personajes.py`. `n` es el nombre de un personaje; `t`, el de una toma.

**Animación** indica si la función cambia las claves de la línea de tiempo. **Repetible**, si se puede llamar varias veces sin acumular cambios.

## Consultar

| Función | Devuelve |
|---|---|
| `P.lista()` | Personajes, si están en escena y su descripción |
| `P.fichas()` | Nombres de todas las fichas |
| `P.en_escena()` | Personajes que están en la escena |
| `P.ficha(n)` | La ficha, como diccionario |
| `P.gestos(n)` | `{gesto: fotograma}` |
| `P.tomas()` | Tomas sueltas disponibles |
| `P.emociones()` | Emociones para `P.boceto` y la parte que manda en cada una |

## Crear y cambiar personajes

| Función | Qué hace |
|---|---|
| `P.ficha_nueva(n, desde="priya", **cambios)` | Crea `fichas/<n>.json` a partir de otra |
| `P.crear(n, rehacer=False, con_copia=True)` | Construye el personaje. Con `rehacer=True` sustituye al que hay y pierde sus retoques |
| `P.quitar(n, con_copia=True)` | Lo retira de la escena. Conserva la ficha |
| `P.ordenar()` | Coloca y nombra las piezas añadidas a mano |
| `P.copia(etiqueta)` | Guarda una copia del `.blend` en `_modelado/copias` |

## Mantener al día

| Función | Qué hace |
|---|---|
| `P.al_dia(n=None)` | Dice qué se ha quedado anticuado. `{}` = nada. No cambia nada |
| `P.actualiza(n=None, pierde_retoques=False, con_copia=True)` | Pone al día solo lo necesario. Lo que perdería retoques vuelve en `pendiente` |
| `P.retoques(n=None)` | Piezas y tramos que no están como los dejó el sistema |
| `P.da_por_bueno(n=None)` | Marca al día lo que hay, sin rehacerlo |

## Actualizar sin rehacer

`P.actualiza` llama a estas cuando hacen falta. A mano sirven para repetir un paso concreto.

Todas son repetibles y conservan los retoques.

| Función | Qué actualiza |
|---|---|
| `P.hereda(n, cuello=True)` | Todo lo nuevo de la matriz, más `limites` |
| `P.hereda_boca(n)` | Labios, dientes, lengua y formas de la boca |
| `P.hereda_ojos(n)` | Párpados y pestañas |
| `P.hereda_cejas(n)` | Curva de las cejas |
| `P.limites(n)` | Correcciones para poses extremas |
| `P.esquina(n)` | Esquina exterior del ojo y ojeras |
| `P.esqueleto(n)` | Añade el esqueleto a un personaje antiguo |
| `P.rehacer_matriz(con_copia=True)` | Regenera la cabeza matriz. Afecta a todos |

## Animar

| Función | Animación | Qué hace |
|---|---|---|
| `P.gesto(n, g=None, fuerza=1.0, **extra)` | No | Pone un gesto por nombre o un diccionario de controles. Sin gesto, reposo |
| `P.postura(n, f=None, **h)` | Solo con `f` | Cabeza, cuello y torso: `cabeza=[giro, cabeceo, ladeo]`, `cuello`, `torso`, `estira`, `sube` |
| `P.boceto(t, compases, nombre=None)` | No | Escribe una toma nueva a partir de emociones |
| `P.voz(t)` | No | Graba la voz guía y calcula las bocas |
| `P.toma(n, t=None)` | Sí | Pone la toma de la ficha, o la suelta `t` |
| `P.ensayo(n, de="vera")` | Sí | Pone gestos, toma y todas las tomas sueltas de otro personaje, adaptados |
| `P.estres(n)` | Sí | Pone la prueba de estrés desde el fotograma 301 |
| `P.pelo(n, rehace=False)` | Sí | Recalcula el movimiento del pelo. Las demás ya la llaman |

Poner una toma borra su tramo de la línea de tiempo, incluidos los retoques.

## Comprobar

Ninguna cambia el personaje. `{}` = correcto. Sin nombre, comprueban a todos, salvo `repasa`.

| Función | Qué comprueba |
|---|---|
| `P.comprueba(n=None, completo=False)` | Todo lo de abajo y `P.al_dia`; labios, cejas y párpados solo con `completo=True` |
| `P.revisar()` | Datos, nombres, matriz, controladores |
| `P.repasa(n)` | Técnica y 12 principios |
| `P.labios(n=None, azar=60)` | Labios |
| `P.cejas(n=None)` | Cejas. Deja al personaje en reposo |
| `P.parpados(n=None, azar=8)` | Párpados y pestañas. Deja al personaje en reposo |

## Exportar y revisar

| Función | Qué hace |
|---|---|
| `P.web(n, carpeta=None, solo=None)` | Exporta a CAST. Con `solo=["toma"]`, únicamente esos planos |
| `P.notas(n=None, ve=None)` | Lista las notas escritas en CAST. Con `ve=0` va al fotograma de la primera |

## Interna

| Función | Qué hace |
|---|---|
| `P.codigo(rel)` | Lee y compila un archivo del sistema |

## Línea de comandos

| Orden | Qué hace |
|---|---|
| `herramientas\exporta.cmd [nombres]` | Exporta en segundo plano. Sin nombres, todos |
| `herramientas\exporta.cmd -Completo [nombres]` | Añade labios, cejas y párpados a la comprobación |
| `herramientas\exporta.cmd -AlaVez 1 [nombres]` | Uno a uno, para equipos justos |
| `python herramientas\comprueba_docs.py` | Comprueba la documentación |
| `cast\abrir-cast.cmd` | Arranca el visor |
| `cast\herramientas\compilar.cmd` | Compila los estilos de CAST. Necesita SYX |

Códigos de salida de `exporta.cmd`: 0, todo instalado; 1, no ha podido empezar; 2, algún personaje no ha pasado.
