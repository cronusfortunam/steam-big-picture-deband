![Steam Big Picture Deband para Windows](docs/media/header.svg)

[English README](README.md) · [Descargar para Windows](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip)

[Comparación con un fotograma real de Steam](README.md#real-steam-startup-frame) · [Guía de la comunidad Steam (en inglés)](https://steamcommunity.com/sharedfiles/filedetails/?id=3861599961)

![Tutorial en bucle de 29 segundos con el fotograma azul original, la vista previa, la instalación y la restauración.](docs/media/tutorial-blue.png)

[Descargar el tutorial con sonido (MP4)](https://raw.githubusercontent.com/cronusfortunam/steam-big-picture-deband/main/docs/media/Steam-Big-Picture-Deband.mp4)

## Guía en español

### Opción 1: Aplicación portable para Windows

[Descargar ZIP de Windows x64](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip). Extrae la carpeta completa, abre el ejecutable y pulsa **ES** arriba a la derecha.

![Vista previa de la aplicación en español](docs/media/app-preview-es.png)

1. Pulsa **Previsualizar** y compara ambos vídeos. El primer uso pide permiso para descargar FFmpeg (unos 31 MB) y verifica su huella SHA-256. No necesitas instalar Python.
2. **Sal de Steam por completo** usando Steam → Salir, o haciendo clic derecho en el icono de Steam junto al reloj de Windows (despliega los iconos ocultos si hace falta) y elige Salir. Cerrar solo la ventana puede dejar Steam en segundo plano. Pulsa **Instalar** cuando haya salido y vuelve a abrir Steam con su animación predeterminada.
3. Cierra Steam y pulsa **Restaurar original** si quieres volver atrás. Solo se retira la modificación verificada.

El ejecutable no está firmado. No desactives la protección de Windows si lo bloquea: puedes usar el código fuente o FFmpeg directamente.

### Opción 2: Línea de comandos con Python

[Descarga el código fuente](https://github.com/cronusfortunam/steam-big-picture-deband/archive/refs/heads/main.zip), descomprímelo y abre una terminal en la carpeta de `deband.py`. Requiere Python 3.10 o posterior y una unidad compatible con enlaces físicos (p. ej. NTFS). Si `ffmpeg -version` funciona en tu terminal y tu versión incluye libvpx-vp9, puedes omitir la primera línea; de lo contrario, la dependencia de Python lo proporciona.

```bat
py -m pip install imageio-ffmpeg
py deband.py status
py deband.py preview
```

Compara `bigpicture-preview.webm` con el original en la misma pantalla. Si te gusta, cierra Steam, ejecuta `py deband.py install` y vuelve a abrirlo. Para deshacer, cierra Steam, ejecuta `py deband.py undo` y reinicia. Solo se retira el archivo generado si coincide con la huella SHA-256 guardada. Puedes sustituir `py` por `python`. Para otra instalación añade `--steam "D:\Steam"`. Si hay un vídeo personalizado o registro previo, la instalación se detiene: conserva los archivos que no reconozcas.

### Opción 3: Solo FFmpeg (sin la app ni Python)

No necesitas modificar la configuración de Windows.

1. Descarga el [ZIP FFmpeg Essentials para Windows](https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip) y descomprímelo.
2. Abre la carpeta `bin`, donde está `ffmpeg.exe`. Pulsa en la barra de direcciones del Explorador de archivos, escribe `cmd` y pulsa Enter.
3. Ejecuta el [comando de FFmpeg de la documentación principal](docs/advanced.md#ffmpeg-only). Si Steam está instalado en otra ubicación, cambia solo la ruta después de `-i`. No tienes que configurar el PATH. Para ver el resultado, pulsa Win + R, escribe `%TEMP%` y abre `bigpicture-preview.webm`.

Compara los dos vídeos. Si prefieres el nuevo:

- Cierra Steam. Crea la carpeta `config\uioverrides\movies` si no existe.
- **Si no hay ya un vídeo personalizado**, copia la vista previa allí con el nombre `bigpicture_startup.webm`. No sobrescribas el original ni otra personalización.
- Abre Steam con su animación predeterminada. Para deshacer, cierra Steam y elimina únicamente la copia añadida. Si tienes dudas, no la borres.


**¿Se interrumpe la primera descarga?** Deband vuelve a intentar las descargas temporales y puede utilizar el cliente HTTPS integrado de Windows. Si sigue sin funcionar, abre **Opciones de FFmpeg**, descarga el paquete oficial en el navegador (o desde otro ordenador) y selecciona el archivo `.whl`. Las verificaciones SHA-256 y de certificados permanecen activas.

## Licencia

El código propio y la documentación original del proyecto se publican bajo la [licencia MIT](LICENSE). El software de terceros, las marcas y las imágenes de Valve conservan sus propios derechos y licencias; consulta los [avisos de terceros](THIRD_PARTY_NOTICES.md).
