# Stylized characters and CAST

A system for creating, animating and reviewing stylized 3D characters. Each character comes from a text spec sheet and a shared master head; animation is written as data, checked against the 12 principles and reviewed in a purpose-built web viewer.

![The twelve characters in the cast](docs/img/reparto.jpg)

| Part | What it does | Technology |
|---|---|---|
| **Character system** (`_modelado/sistema`) | Builds, animates, checks and exports the characters | Python inside Blender 5.2 |
| **CAST** (`cast`) | *Character Animation Screening Tool*: frame-by-frame review, with notes, guide voice and video output | three.js and SYX, no build step needed to use it |

![CAST, the review viewer](docs/img/cast.jpg)

## Getting started

You need Windows, [Blender 5.2](https://www.blender.org/download/), [Node.js](https://nodejs.org) 18 or later and Git LFS. Full installation steps are in [docs/instalacion.md](docs/instalacion.md) (in Spanish).

```bat
git lfs install
git clone https://github.com/Pizarradas/character-build-stylized.git personajes
cd personajes
_modelado\sistema\herramientas\exporta.cmd vera
cast\abrir-cast.cmd
```

`exporta.cmd` generates the model the viewer reads: models are not in the repository because they can be regenerated. Without names, it exports all twelve.

To work in Blender, open `personajes.blend` and, in the Python console:

```python
import sys; sys.path.insert(0, bpy.path.abspath("//_modelado/sistema"))
import personajes as P

P.lista()                                   # the cast
P.ficha_nueva("noa", desde="priya", peinado="mono")
P.crear("noa")
P.ensayo("noa")                             # gives her Vera's gestures and takes
P.actualiza("noa")                          # after changing her spec sheet or a take
P.comprueba("noa")                          # {} = all good
P.web("noa")                                # sends her to CAST
```

## Documentation

The guides, like the function names, are in Spanish.

| I want to… | Document |
|---|---|
| Install it and check that it works | [Installation](docs/instalacion.md) |
| Understand how the pieces fit together, and why | [Architecture](docs/arquitectura.md) |
| Know what to run after a change | [Change workflow](docs/procesos.md#qué-ejecuto-según-lo-que-he-cambiado) |
| Do something specific, step by step | [Processes](docs/procesos.md) |
| Look up a `P.…` function | [Reference](docs/referencia.md) |
| Know what each data file contains | [Formats](docs/formatos.md) |
| Fix a problem or learn the limits | [Troubleshooting](docs/problemas.md) |
| See traits, spec sheet fields and names in detail | [Character system](_modelado/sistema/LEEME.md) |
| Animate a shot well | [Animation guide](_modelado/sistema/ANIMACION.md) |
| Use the viewer | [CAST](cast/LEEME.md) |
| Make changes and submit them | [Contributing](CONTRIBUTING.md) |
| See what has changed | [Changelog](CHANGELOG.md) |

## Folders

```
personajes.blend         the scene: master head, cast and sources
head.blend               original hand-made model the master head came from
_modelado/sistema/       generator, spec sheets, takes and checks
cast/                    web viewer
docs/                    general documentation
```

`_modelado/copias`, `_modelado/laminas`, `_modelado/_archivo`, `cast/modelos` (except the index and the portraits) and `cast/salida` exist only locally.

## Licences

The project is released under the [MIT](LICENSE) licence. Third-party material keeps its own: see [docs/terceros.md](docs/terceros.md).
