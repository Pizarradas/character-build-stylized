# Problemas y límites

## Problemas frecuentes

| Qué pasa | Por qué | Solución |
|---|---|---|
| Un cambio en `personajes.py` no hace nada | Blender lo cargó al importarlo | Reinicia Blender, o `import importlib; importlib.reload(P)` |
| `ya esta en la escena; usa rehacer=True` | Protege los retoques a mano | Usa `P.actualiza`, o confirma con `rehacer=True` |
| `P.al_dia` o `P.comprueba` dicen que algo ha cambiado | La escena se hizo con una versión anterior de ese archivo | `P.actualiza()` |
| `P.actualiza` devuelve `pendiente` | Seguir borraría retoques a mano | Decide con [Retoques a mano](procesos.md#retoques-a-mano) |
| `NO INSTALADO: {"anticuado"…` | Lee el `.blend` guardado, y no está al día | `P.actualiza()`, guarda en Blender y repite |
| Un personaje sale como `NO INSTALADO` | No ha pasado la comprobación | El motivo va en la misma línea; en CAST queda su versión anterior |
| CAST dice que no puede cargar un personaje | No está exportado | `exporta.cmd <nombre>` |
| En un clon nuevo, `P.web` deja `indice.json` con pocos personajes | Quita los que no tienen modelo | Usa `exporta.cmd`, o `git restore cast/modelos/indice.json` |
| `El puerto 4178 esta ocupado` | Lo usa otro programa | `set CAST_PUERTO=4179` |
| `No encuentro Blender` | Está en otra carpeta | `set BLENDER=C:\ruta\blender.exe` |
| `La voz de Windows no responde` | Falta la voz Helena | Configuración de Windows › Hora e idioma › Voz |
| `personajes.blend` no abre y ocupa unos bytes | Falta Git LFS | `git lfs install` y `git lfs pull` |
| La exportación va muy lenta | Hay varias a la vez | `exporta.cmd -AlaVez 1` |

## Límites conocidos

- **Bocas diminutas (Luna):** de tres cuartos y con la boca muy abierta, el lado cercano a la cámara se ve oscuro. Los dientes no se pueden acercar más: la encía atravesaría la barbilla.
- **Topes recomendados:** `comisura` hasta −0.7, `yaw` hasta ±22 y `mandibula` hasta 1.1. Más allá, la malla se resiente.
- **Rehacer mueve un poco** el cuello, las cejas o la ropa de los personajes que se fueron actualizando por partes. En Vera, Luna, Kenji, Nayra, Ruby y `test`, `P.retoques()` lista las piezas donde más se nota y `P.actualiza` pide permiso.
- **Los choques entre piezas** (pelo con ropa, mano con cara) no se comprueban solos.
- **El esqueleto es mínimo:** torso, cuello y cabeza. Los brazos no se animan.
- **El vídeo de CAST** sale sin sonido y en WebM.
- **La voz guía** sirve para sincronizar, no como voz final.
