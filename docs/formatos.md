# Formatos de archivo

Todos los JSON van en UTF-8. Los fotogramas (`f`) de una toma se cuentan desde su `inicio`, no desde el principio de la línea de tiempo.

## Ficha: `fichas/<nombre>.json`

En qué se diferencia el personaje de la matriz. Son obligatorios `desc`, `piel`, `labio`, `iris`, `pelo` y `E`; el resto tiene un valor de serie.

```json
{
  "desc": "Ejemplo",
  "piel": [255, 208, 186],
  "labio": [176, 84, 78],
  "iris": [58, 36, 22],
  "pelo": [24, 18, 22],
  "peinado": "tupe",
  "E": {"ojo": 1.2, "comisura": 0.1},
  "gestos": {"sorpresa": {"mandibula": 0.6, "int": 1.4}},
  "toma": {"inicio": 101, "fin": 100, "cara": [{"f": 0}, {"f": 30, "g": "sorpresa"}]}
}
```

Los colores van de 0 a 255. `E` es la expresión en reposo. Lista completa en [LEEME.md](../_modelado/sistema/LEEME.md#ficha).

## Toma: `tomas/<id>.json` o campo `toma`

| Campo | Tipo | Contenido |
|---|---|---|
| `nombre` | texto | Título en CAST |
| `de` | texto | Personaje sobre cuyos rasgos está escrita. De serie, `vera` |
| `inicio` | número | Primer fotograma en Blender |
| `fin` | número | Duración |
| `cara` | lista | `{f, g, fuerza, mas, solo}`: gesto, intensidad, controles sueltos y grupos afectados |
| `cuerpo` | lista | `{f, cabeza, cuello, torso, estira, sube}`; giros en grados, `[giro, cabeceo, ladeo]` |
| `compases` | lista | `{f, nombre, siente, fuerza, manda, nota}`: la intención |
| `gestos` | objeto | Expresiones propias de esta toma |
| `contacto` | lista | `[inicio, fin, giro, cabeceo]`: tramos en que los ojos no sueltan su objetivo |
| `desfase`, `retraso` | objeto | Cuánto se retrasa cada parte |
| `tiembla` | lista | `[inicio, fin, fuerza]` |
| `ceja_tarda` | texto | `"L"` o `"R"`: la ceja que llega después |
| `vida` | objeto | `{respira, deriva, micro}` |
| `adrede` | lista | Avisos que son una decisión |
| `frases` | lista | `{f, texto, ritmo, tono, volumen, acentos, abre, animo}` |

`solo` admite `parpados`, `mirada`, `ojos`, `cejas` y `boca`. `manda` admite `ojos`, `parpados`, `cejas`, `boca`, `cabeza` y `cuerpo`.

## Voz: `tomas/<id>.habla.json`, `<id>.wav`, `<id>-grave.wav`

Los genera `P.voz`; no se editan. El JSON lleva `huella`, las frases con las que se grabó, y, por frase, el texto, la duración y las claves `[fotograma, boca, intensidad]`. El WAV es mono a 16 kHz.

## Modelo: `cast/modelos/<nombre>.glb` y `.json`

Los genera la exportación. El GLB es glTF estándar, con una animación por plano. El JSON:

| Campo | Contenido |
|---|---|
| `id`, `nombre`, `desc` | Identidad |
| `fps` | 24 |
| `generado` | Fecha. CAST la usa para saber si hay versión nueva |
| `error_max` | Diferencia máxima con la malla de Blender |
| `planos` | Lista de planos |

Cada plano lleva `id`, `nombre`, `inicio`, `fin`, `compases`, `pistas` (fotogramas con clave, por control), `nariz` (posición de la nariz en cada fotograma, para dibujar el arco) y, si habla, `voz`.

`indice.json` es la lista de personajes que se ven, en orden. Se edita a mano.

## Notas: `cast/salida/notas-<nombre>.json`

```json
{
 "personaje": "vera",
 "notas": [{"plano": "tarta", "f": 22, "blender": 723, "texto": "La ceja sube tarde"}]
}
```

`f` es el fotograma del plano, y `blender`, el de la línea de tiempo.
