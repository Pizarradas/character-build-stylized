# Contribuir

## Antes de empezar

Un `.blend` no se puede fusionar: si dos personas lo cambian a la vez, solo sobrevive una versión. Avisa antes de tocar `personajes.blend`, o bloquéalo con `git lfs lock personajes.blend`.

Las fichas, las tomas y el código son texto y se fusionan con normalidad. Siempre que se pueda, el cambio va ahí y no a mano en el `.blend`.

## Flujo

1. Crea una rama: `git switch -c boca-luna`.
2. Haz el cambio y sigue el [proceso](docs/procesos.md) que corresponda.
3. Comprueba:
   - `P.actualiza()` no deja nada `pendiente` y `P.comprueba()` devuelve `{}`. Si has tocado la matriz, labios, cejas o párpados, con `completo=True`.
   - Lo has **mirado** en CAST a velocidad real. Las medidas no bastan.
   - Si cambia la documentación, `python _modelado\sistema\herramientas\comprueba_docs.py`.
4. Guarda `personajes.blend` si ha cambiado y añádelo al commit junto con la ficha o el código del que sale. Separados, el repositorio queda incoherente.
5. Apunta el cambio en [CHANGELOG.md](CHANGELOG.md).

## Normas

- **Corrige en la raíz.** Si un fallo se repite en otra cara o en otro gesto, el arreglo va en `matriz/` o en `partes/limites.py`, con una comprobación en `revision/` que lo detecte.
- **Nombres:** `<dueño>_<pieza>[-detalle][.L|.R]`, en minúsculas y sin acentos. La única fuente es `nombres.py`.
- **No borres `source_head`** ni la colección `SOURCES`: la matriz y el pelo se apoyan en ellas.
- **Todo editable:** modificadores sin aplicar y curvas como curvas.
- **Idioma:** español en código, datos y documentación. Los comentarios del código van sin acentos.
- **Sin rutas personales** ni datos privados en ningún archivo.
- **No edites `cast/css`:** se compila desde `cast/scss`.

## Diagramas

Se escriben en [Mermaid](https://mermaid.js.org), dentro del Markdown y junto al texto que explican. Nada de imágenes: así se editan, se comparan en Git y los puede leer una IA. GitHub los dibuja solo; en VS Code hace falta una extensión de Mermaid.

| Clase | Color | Para |
|---|---|---|
| `dato` | Ámbar | Lo que se escribe a mano: fichas, tomas, intención |
| `paso` | Turquesa | Una función o un proceso |
| `nucleo` | Azul | Lo que el sistema genera y del que depende el resto |
| `control` | Rosa | Decisiones, comprobaciones y paradas |
| `fin` | Verde | Resultado terminado |

Copia las líneas `classDef` de un diagrama existente. `comprueba_docs.py` revisa que las funciones, los archivos y las clases que nombran existan.

## Qué se sube

| Se sube | No se sube |
|---|---|
| `personajes.blend` y `head.blend` (LFS) | `*.blend1` |
| Código, fichas, tomas y voz guía | `_modelado/copias`, `laminas` y `_archivo` |
| CAST, con sus estilos compilados | `cast/modelos/*.glb`, `*.json` de personaje y `voz` |
| `cast/modelos/indice.json` y los retratos `.webp` | `cast/salida` |

Para repartir los modelos ya exportados, adjúntalos a una *release* en vez de versionarlos.

## Primera subida

Con la carpeta fuera de Google Drive o OneDrive:

```bat
git init -b main
git lfs install
git add .
git status
git commit -m "Primera version"
git remote add origin <url-del-repositorio>
git push -u origin main
```

Antes del commit, revisa en `git status` que no aparezcan `copias` ni archivos `.glb`, y con `git lfs status` que los dos `.blend` vayan por LFS.
