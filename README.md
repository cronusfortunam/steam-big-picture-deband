![Steam Big Picture Deband — Keep the intro. Lose the harsh bands.](docs/media/header.svg)

**Smooth out the dark rings in Steam's Big Picture startup movie. Keep the original animation.**

[**Download for Windows x64**](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip) · [Releases](https://github.com/cronusfortunam/steam-big-picture-deband/releases) · [English](#english) · [Español](#español)

Windows 64-bit · No Steam login · Local processing · Reversible · No Millennium or Float required

## See the difference / Mira la diferencia

![Four-second animated before/after comparison of the same synthetic moving gradient](docs/media/comparison.gif)

[Full-resolution still / Imagen original](docs/media/comparison.png) · [Full-quality video / Vídeo en MP4](https://raw.githubusercontent.com/cronusfortunam/steam-big-picture-deband/main/docs/media/comparison.mp4)

The GIF is a compressed preview of the actual filter output on an intentionally banded **synthetic test clip**, not a screenshot of Valve's video or a TV. Both sides use the same source frame and display scale. You may notice fine grain. Compare the intro yourself on your own display before installing.

Es una prueba sintética con el filtro real, no una captura del vídeo de Valve ni de un televisor. El resultado depende del vídeo y de la pantalla.

## The app / La aplicación

![Actual Windows application after creating a preview with a synthetic test video](docs/media/app-preview.png)

Preview · Install · Restore original / Previsualizar · Instalar · Restaurar original

## English

### Option 1: Portable Windows app

1. [Download the portable ZIP](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip), extract the **entire folder** and open `Steam-Big-Picture-Deband.exe`. No Python installation or command prompt needed.
2. Select your Steam folder if it isn't detected. Click **Preview**, then **Play original** and **Play preview** to compare. On first use, the app asks permission to download FFmpeg (about 31 MB) from PyPI and verifies SHA-256 before running it.
3. Exit Steam completely, then click **Install** and restart Steam with the default startup movie selected.
4. To undo, close Steam and click **Restore original**. The app removes only its verified override, never the original video.

The release is unsigned. If Windows or your organization blocks it, don't turn off security protections. Use the source or manual method below instead. See [third-party notices](THIRD_PARTY_NOTICES.md).

### Option 2: Python CLI

[Download the source ZIP](https://github.com/cronusfortunam/steam-big-picture-deband/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing `deband.py`. Use Python 3.10+ and a drive with hard link support such as NTFS. If you already have FFmpeg with libvpx-vp9 on PATH, skip the first command. If your Python launcher is `python`, use that instead of `py`.

```bat
py -m pip install imageio-ffmpeg
py deband.py status
py deband.py preview
```

Open `bigpicture-preview.webm` and compare with the original shown by `status` on the same display. If you prefer the original, discard the preview.

Exit Steam completely before running `py deband.py install`. Restart Steam. To undo, close Steam, run `py deband.py undo` and restart. Undo removes only the generated movie matching the saved SHA-256 checksum. For a custom location append `--steam "D:\Steam"` to each command. Existing custom files or receipts block installation; back them up outside the movies folder rather than deleting unfamiliar files.

### Option 3: FFmpeg only (no app or Python)

Install [FFmpeg](https://ffmpeg.org/download.html) with the libvpx-vp9 encoder, make sure `ffmpeg` is on PATH, then open a command prompt in your Steam installation folder (typically `C:\Program Files (x86)\Steam`). Render a separate preview in a writable location:

```bat
ffmpeg -n -i "steamui\movies\bigpicture_startup.webm" -map 0:v:0 -map 0:a:0 -vf "gradfun=strength=1.4:radius=24,noise=c0s=3:c0f=u" -c:v libvpx-vp9 -pix_fmt yuv420p -crf 4 -b:v 0 -threads 4 -row-mt 1 -tile-columns 2 -cpu-used 4 -deadline good -c:a copy "%TEMP%\bigpicture-preview.webm"
```

Open the preview from your temporary folder and compare with the original. If the result suits you:

- Exit Steam fully. Create `config\uioverrides\movies` if needed.
- **Only if no custom movie already exists there**, copy the preview into that folder and name the copy `bigpicture_startup.webm`. Do not overwrite another override or the original under `steamui\movies`.
- Restart Steam with the default startup movie selected. To restore, close Steam and remove only the override you created. If you are unsure which file it is, leave it alone.

## Español

### Opción 1: Aplicación portable para Windows

[Descargar ZIP de Windows x64](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip). Extrae la carpeta completa, abre el ejecutable y selecciona `es`.

1. Pulsa **Previsualizar** y compara ambos vídeos. El primer uso pide permiso para descargar FFmpeg (unos 31 MB) y verifica su huella SHA-256. No necesitas instalar Python.
2. Cierra Steam por completo y pulsa **Instalar**. Abre Steam con su animación predeterminada.
3. Cierra Steam y pulsa **Restaurar original** si quieres volver atrás. Solo se retira la modificación verificada.

El ejecutable no está firmado. No desactives la protección de Windows si lo bloquea: puedes usar el código fuente o FFmpeg directamente.

### Opción 2: Línea de comandos con Python

[Descarga el código fuente](https://github.com/cronusfortunam/steam-big-picture-deband/archive/refs/heads/main.zip), descomprímelo y abre una terminal en la carpeta de `deband.py`. Requiere Python 3.10 o posterior y una unidad compatible con enlaces físicos (p. ej. NTFS). Si ya tienes FFmpeg con libvpx-vp9 en el PATH, omite la primera línea.

```bat
py -m pip install imageio-ffmpeg
py deband.py status
py deband.py preview
```

Compara `bigpicture-preview.webm` con el original en la misma pantalla. Si te gusta, cierra Steam, ejecuta `py deband.py install` y vuelve a abrirlo. Para deshacer, cierra Steam, ejecuta `py deband.py undo` y reinicia. Solo se retira el archivo generado si coincide con la huella SHA-256 guardada. Puedes sustituir `py` por `python`. Para otra instalación añade `--steam "D:\Steam"`. Si hay un vídeo personalizado o registro previo, la instalación se detiene: conserva los archivos que no reconozcas.

### Opción 3: Solo FFmpeg (sin la app ni Python)

Descarga [FFmpeg](https://ffmpeg.org/download.html) con libvpx-vp9 y añádelo al PATH. Abre CMD en la carpeta de Steam. Ejecuta el [comando de FFmpeg de arriba](#option-3-ffmpeg-only-no-app-or-python), que genera una vista previa en la carpeta temporal.

Compara los dos vídeos. Si prefieres el nuevo:

- Cierra Steam. Crea la carpeta `config\uioverrides\movies` si no existe.
- **Si no hay ya un vídeo personalizado**, copia la vista previa allí con el nombre `bigpicture_startup.webm`. No sobrescribas el original ni otra personalización.
- Abre Steam con su animación predeterminada. Para deshacer, cierra Steam y elimina únicamente la copia añadida. Si tienes dudas, no la borres.

## Technical details / Detalles técnicos

| | |
|---|---|
| Original, read only | `Steam/steamui/movies/bigpicture_startup.webm` |
| Steam override | `Steam/config/uioverrides/movies/bigpicture_startup.webm` |
| FFmpeg filters | `gradfun=strength=1.4:radius=24,noise=c0s=3:c0f=u` |
| Encoder | VP9, CRF 4, 8-bit YUV 4:2:0, original audio copied |

The gradient filter smooths small steps. A little uniform luma noise breaks up flat areas. The high quality encode helps preserve this texture at the cost of a larger file. On a Windows test with Steam build 1797911173, the six-second clip kept its 1920 × 1200 resolution and 60 fps. File size grew from about 1.3 MB to 16.9 MB. Results depend on the input and FFmpeg build. This targets the Windows intro only: display processing, HDR settings and compression elsewhere can still cause banding.

## Community feedback / Opiniones

If you try it, please tell us whether the rings look less pronounced and whether HDR was on or off.

- [Steam Client Beta: Significant Banding Artifacts](https://steamcommunity.com/groups/SteamClientBeta/discussions/3/3710432845029406827/)
- [Steam Client Beta: Startup video has visible colour banding](https://steamcommunity.com/groups/SteamClientBeta/discussions/3/3546050190324338134/)
- [Report an issue](https://github.com/cronusfortunam/steam-big-picture-deband/issues) · [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html#gradfun)

Unofficial community project. No Valve video, audio or FFmpeg binaries are included. The demonstration uses generated test media.
