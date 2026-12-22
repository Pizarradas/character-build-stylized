# Personajes estilizados y CAST

Sistema para crear, animar y revisar personajes 3D estilizados. Cada personaje sale de una ficha de texto y de una cabeza matriz común; la animación se escribe como datos, se comprueba contra los 12 principios y se revisa en un visor web propio.

![Los doce personajes del reparto](docs/img/reparto.jpg)

| Parte | Qué hace | Tecnología |
|---|---|---|
| **Sistema de personajes** (`_modelado/sistema`) | Construye los personajes, los anima, los comprueba y los exporta | Python dentro de Blender 5.2 |
| **CAST** (`cast`) | *Character Animation Screening Tool*: revisión fotograma a fotograma, con notas, voz guía y salida de vídeo | three.js y SYX, sin paso de compilación para usarlo |

![CAST, el visor de revisión](docs/img/cast.jpg)

## Empezar

Necesitas Windows, [Blender 5.2](https://www.blender.org/download/), [Node.js](https://nodejs.org) 18 o posterior y Git LFS. La instalación completa está en [docs/instalacion.md](docs/instalacion.md).

```bat
git lfs install
git clone <url-del-repositorio> personajes
cd personajes
_modelado\sistema\herramientas\exporta.cmd vera
cast\abrir-cast.cmd
```

`exporta.cmd` genera el modelo que lee el visor: los modelos no están en el repositorio porque se regeneran. Sin nombres, exporta los doce.

Para trabajar en Blender, abre `personajes.blend` y, en la consola de Python:

```python
import sys; sys.path.insert(0, bpy.path.abspath("//_modelado/sistema"))
import personajes as P

P.lista()                                   # el reparto
P.ficha_nueva("noa", desde="priya", peinado="mono")
P.crear("noa")
P.ensayo("noa")                             # le pone los gestos y las tomas de vera
P.actualiza("noa")                          # tras cambiar su ficha o una toma
P.comprueba("noa")                          # {} = todo correcto
P.web("noa")                                # la lleva a CAST
```

## Documentación

| Quiero… | Documento |
|---|---|
| Instalarlo y comprobar que funciona | [Instalación](docs/instalacion.md) |
| Entender cómo encajan las piezas y por qué | [Arquitectura](docs/arquitectura.md) |
| Saber qué ejecutar tras un cambio | [Flujo de cambios](docs/procesos.md#qué-ejecuto-según-lo-que-he-cambiado) |
| Hacer algo concreto, paso a paso | [Procesos](docs/procesos.md) |
| Buscar una función `P.…` | [Referencia](docs/referencia.md) |
| Saber qué contiene cada archivo de datos | [Formatos](docs/formatos.md) |
| Resolver un fallo o conocer los límites | [Problemas](docs/problemas.md) |
| Rasgos, campos de la ficha y nombres, en detalle | [Sistema de personajes](_modelado/sistema/LEEME.md) |
| Animar bien un plano | [Guía de animación](_modelado/sistema/ANIMACION.md) |
| Usar el visor | [CAST](cast/LEEME.md) |
| Hacer cambios y subirlos | [Contribuir](CONTRIBUTING.md) |
| Ver qué ha cambiado | [Historial](CHANGELOG.md) |

## Carpetas

```
personajes.blend         la escena: matriz, reparto y fuentes
head.blend               modelado original a mano del que nació la matriz
_modelado/sistema/       generador, fichas, tomas y comprobaciones
cast/                    visor web
docs/                    documentación general
```

`_modelado/copias`, `_modelado/laminas`, `_modelado/_archivo`, `cast/modelos` (salvo el índice y los retratos) y `cast/salida` solo existen en local.

## Licencias

El proyecto se publica con licencia [MIT](LICENSE). El material de terceros conserva la suya: está en [docs/terceros.md](docs/terceros.md).
