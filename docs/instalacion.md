# Instalación

## Requisitos

| Programa | Para qué | Obligatorio |
|---|---|---|
| Windows 10 u 11 | Los lanzadores son `.cmd` y PowerShell, y la voz guía usa la de Windows | Sí |
| Blender 5.2 | Todo el sistema de personajes. El `.blend` está guardado en 5.2 y no abre bien en versiones anteriores | Sí |
| Git y Git LFS | Los `.blend` viajan por LFS | Sí |
| Node.js 18 o posterior | El servidor de CAST | Solo para CAST |
| Voz Microsoft Helena (español) | Grabar voz guía con `P.voz` | Solo para tomas habladas nuevas |
| Repositorio de SYX | Recompilar los estilos de CAST | Solo si cambias `cast/scss` |

No hay que instalar paquetes de Python ni de npm: el sistema usa lo que trae Blender, y CAST lleva sus dependencias en `cast/vendor`.

No se ha probado en macOS ni en Linux.

## Clonar

```bat
git lfs install
git clone <url-del-repositorio> personajes
```

Clona en una carpeta normal del disco. No pongas la carpeta `.git` dentro de Google Drive, OneDrive o Dropbox: la sincronización puede corromperla.

Si `personajes.blend` ocupa unos bytes en vez de varios megas, falta LFS: ejecuta `git lfs pull`.

## Comprobar que funciona

1. Abre `personajes.blend` con Blender.
2. En el área de trabajo *Scripting*, consola de Python:

   ```python
   import sys; sys.path.insert(0, bpy.path.abspath("//_modelado/sistema"))
   import personajes as P
   P.comprueba()
   ```

   Debe devolver `{}`.
3. Exporta un personaje y abre el visor:

   ```bat
   _modelado\sistema\herramientas\exporta.cmd vera
   cast\abrir-cast.cmd
   ```

   La exportación completa de un personaje tarda unos minutos. Los que no hayas exportado aparecen en la lista con su retrato, pero no se abren.

## Ajustes

| Variable | Para qué |
|---|---|
| `BLENDER` | Ruta de `blender.exe` si no está en `Archivos de programa\Blender Foundation` |
| `CAST_PUERTO` | Puerto del visor si el 4178 está ocupado |
| `SYX` | Carpeta de SYX para compilar estilos. De serie, `C:\GIT\SYX` |
| `CAST_HILOS` | Hilos de la compresión al exportar. `exporta.cmd` lo calcula solo |
