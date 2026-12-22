# Historial

Formato inspirado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). El proyecto aún no numera versiones.

## 2026-12-22

### Añadido
- Vigilancia de los 12 principios: toda toma pasa por `P.repasa` al ponerla o exportarla.
- `P.boceto` y doce emociones para empezar una toma con los principios puestos.
- `P.actualiza`, que pone al día solo lo que ha cambiado, y `P.al_dia`, `P.retoques` y `P.da_por_bueno`.
- `P.notas`, para ir en Blender a las notas de CAST.
- `P.comprueba`, que reúne todas las comprobaciones.
- `exporta.cmd`, exportación en segundo plano que solo instala lo que está bien.
- Validación de fichas y tomas, con sugerencia ante una errata.
- Pruebas automáticas de labios, cejas y párpados.
- Documentación general del proyecto, con diagramas en Mermaid.

### Cambiado
- El visor pasa a llamarse CAST.
- La exportación tarda cerca de la mitad, con el mismo resultado.
- `exporta.cmd` respeta los retoques de la línea de tiempo y no exporta nada anticuado.
- `P.crear` con `rehacer=True` deja al personaje en su sitio.
- `P.crear` valida la ficha antes de retirar al personaje que hubiera.

### Corregido
- Labios que se deformaban con la boca muy abierta.
- Pestañas que se separaban de la cuenca con el ojo muy abierto.
- La voz avisa también si cambia el sitio, el ritmo, el tono, el volumen o los acentos de una frase.
- `P.hereda` ya no borra la animación de `test`.
- Cejas que hacían un codo en el centro.
- Fondo de la boca que tapaba dientes y lengua en bocas diminutas (Luna).
- Ensayar la toma de Dorian en otro personaje.

## 2026-12-20

### Añadido
- Esqueleto de cabeza, cuello y torso, y tomas actuadas.
- Prueba de estrés de 30 poses y las correcciones que salieron de ella.
- Movimiento propio del pelo largo.
- Personajes Vera y Dorian.
- Visor web, con notas, papel cebolla y salida de vídeo.
- Tomas habladas «tarta» y «secreto», con voz guía.
