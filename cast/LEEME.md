# CAST

Visor three.js para revisar las animaciones de los personajes, montado con SYX y un tema propio. CAST son las siglas de *Character Animation Screening Tool*; *cast* también es «reparto». La carpeta y el prefijo de los estilos se llaman `cast`.

## Abrir

Doble clic en `abrir-cast.cmd`. Se abre el navegador en http://localhost:4178 y una ventana negra: al cerrarla se para. Necesita Node.js. Funciona sin internet y solo se ve desde este equipo.

## Traer una animación de Blender

```python
P.web("vera")
```

Tarda entre medio minuto y tres, según los planos, y Blender no responde mientras tanto. Para varios personajes, o para seguir trabajando, `_modelado/sistema/herramientas/exporta.cmd vera omar`. No cambia la escena. Al volver a la ventana, la versión nueva se carga sola en el mismo fotograma.

Para probar en otro personaje los gestos y la toma de `vera` sin tocar su ficha, antes de exportar: `P.ensayo("luna")`. Ocupa su línea de tiempo en Blender.

Salen los planos que tenga la ficha, `toma` y `gestos`, las tomas habladas si se ha usado `P.ensayo` (su voz va a `modelos/voz`) y la prueba de estrés si se ha puesto con `P.estres`. Un personaje sin ninguno de los dos sale quieto, en su pose actual. Los nombres de los compases están en `toma.compases` de la ficha (`f`, `nombre`, `nota`).

## Revisar

| Qué | Para qué sirve |
|---|---|
| Carta de rodaje | Una fila por control, con un punto en cada clave. Se arrastra para moverse en el tiempo |
| Papel cebolla | Calca el dibujo 4 fotogramas antes (azul) y 4 después (rojo) |
| Arco de la nariz | Recorrido de la cabeza, un punto por fotograma: puntos juntos, lento; separados, rápido |
| Silueta, Línea, Malla | Si la pose se entiende sin color, limpieza del dibujo y topología |
| Bordes de los paneles | Se arrastran para dar más o menos sitio al lateral, las notas o la carta. Si te pasas del mínimo, se cierra; un clic en el asa lo abre y el doble clic vuelve al tamaño inicial. Con el teclado: flechas e Intro |
| Desde aquí, Hasta aquí, Todo | Repetir solo un tramo |
| Cambiar de personaje | Mantiene plano, fotograma, tramo y cámara, para comparar la misma pose |
| Voz | Los planos hablados llevan voz guía sincronizada, también a cámara lenta. El vídeo que se guarda sale sin sonido |
| Notas | Se quedan en su fotograma y se guardan en `salida/notas-<personaje>.json` |

El contador da también el fotograma de Blender, para ir directo a corregirlo.

## Salida

Todo va a `salida/`: vídeo WebM del tramo, tira de 12 fotogramas, imagen e informe de notas en Markdown. Sale con la cámara y el dibujo que haya en pantalla.

## Carpetas

| Carpeta | Contenido |
|---|---|
| `modelos/` | Lo que exporta Blender, un `.glb` y un `.json` por personaje. `indice.json` decide cuáles se ven y en qué orden; se edita a mano. Los `.webp` son los retratos de la lista: el visor los renueva solo cuando vuelves a exportar |
| `js/` | `escena` (three.js), `carta` (línea de tiempo), `salida` (archivos), `app` (mandos) |
| `scss/tema/` | Tema de SYX: papel, grafito, lápiz carmín y azul |
| `scss/app.scss` | Piezas propias, con prefijo `cast-` |
| `css/` | Compilado. No se edita: `herramientas/compilar.cmd` (usa el repositorio de SYX sin modificarlo) |
| `vendor/` | three.js 0.187 y los scripts de SYX que se usan |

## Cómo viaja la animación

glTF no conoce retículas, subdivisión ni controladores. `partes/web.py` mide la malla final en cada fotograma, guarda el movimiento rígido en los nodos y comprime el resto en morph targets. El error máximo está en `error_max` de cada `.json` (unidades de Blender; la cabeza mide unas 2).
