# Steam Big Picture Deband

[English](#english) · [Español](#español) · [Source ZIP / Código fuente ZIP](https://github.com/cronusfortunam/steam-big-picture-deband/archive/refs/heads/main.zip)

## Portable Windows app / Aplicación portable para Windows

[**Download for Windows x64 / Descargar para Windows x64**](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip) · [Releases](https://github.com/cronusfortunam/steam-big-picture-deband/releases)

1. Download the portable release ZIP, extract the entire folder and open `Steam-Big-Picture-Deband.exe`. No Python installation or command prompt needed.
2. Select your Steam folder if it isn't detected. Click **Preview**, then **Play original** and **Play preview** to compare. On first use, the app asks permission to download FFmpeg (about 31 MB) from PyPI and verifies SHA-256 before running it.
3. Exit Steam fully, click **Install**, then open Steam with the default startup movie selected. **Restore original** undoes only our verified override; it never deletes the original.
 
En español: descarga el ZIP portable, extrae la carpeta completa y abre el ejecutable. Cambia el selector a `es`, pulsa **Previsualizar** y compara ambos vídeos. Cierra Steam antes de **Instalar** o **Restaurar original**. La descarga de FFmpeg del primer uso requiere tu autorización. No necesitas instalar Python.

The portable release is unsigned; if Windows or your organization blocks it, don't turn off security protections. The source and CLI remain available below. See [third-party notices](THIRD_PARTY_NOTICES.md).

## English

If the dark background of the Steam Big Picture intro looks like a series of rings, this Windows tool can soften those steps. It processes your own copy of the intro locally. No Steam login, Millennium, CSS Loader or Float required.

**Try it first.** Download and extract the ZIP, then open a terminal in the folder containing `deband.py`. Use Python 3.10+ and a drive with hard link support such as NTFS. If you already have FFmpeg with libvpx-vp9 on PATH, skip the first command. If your Python launcher is `python`, use that instead of `py`.

```bat
py -m pip install imageio-ffmpeg
py deband.py status
py deband.py preview
```

Open `bigpicture-preview.webm` and compare it with the original shown by `status` on the same display. Look at the dark areas around the logo. You may notice fine grain. If you prefer the original, simply discard the preview.

**Install.** Exit Steam completely, then run the following command. It renders a fresh copy. Restart Steam and enter Big Picture with the default startup movie selected.

```bat
py deband.py install
```

**Undo.** Exit Steam and run `py deband.py undo`. This removes the generated movie only if it still matches the saved SHA-256 checksum. Restart Steam.

- Custom location? Append `--steam "D:\Steam"` to each command.
- An existing override or receipt blocks installation. Back up your custom files outside the movies folder before trying again. Never remove an unfamiliar file just to get past this warning.
- This targets the Windows intro only. Display processing, HDR settings and compression elsewhere can still cause banding.

## Español

Si ves anillos o franjas en el fondo oscuro de la introducción de Big Picture, esta herramienta para Windows suaviza las transiciones. Procesa en tu PC el vídeo que ya tienes instalado. Funciona sin iniciar sesión y sin Millennium, CSS Loader ni Float.

**Prueba primero.** Descarga y descomprime el ZIP. Abre una terminal en la carpeta de `deband.py`. Necesitas Python 3.10 o posterior y una unidad compatible con enlaces físicos, como NTFS. Si ya tienes FFmpeg con libvpx-vp9 en el PATH, omite el primer comando. Puedes sustituir `py` por `python`.

```bat
py -m pip install imageio-ffmpeg
py deband.py status
py deband.py preview
```

Compara `bigpicture-preview.webm` con el original que indica `status`, en la misma pantalla. Fíjate en las sombras alrededor del logotipo. Puede apreciarse un grano fino. Si prefieres el original, basta con descartar la vista previa.

**Instalación.** Cierra Steam por completo y ejecuta el siguiente comando. Se generará una copia nueva. Abre Steam y entra en Big Picture con el vídeo de inicio predeterminado.

```bat
py deband.py install
```

**Deshacer.** Cierra Steam, ejecuta `py deband.py undo` y vuelve a abrirlo. Solo se retira la copia generada si coincide con la huella SHA-256 guardada.

- Para otra ubicación añade `--steam "D:\Steam"` a cada comando.
- Si ya hay un vídeo personalizado o un archivo de verificación, la instalación se detiene. Guarda tus archivos personalizados fuera de la carpeta de vídeos antes de repetirla. Conserva cualquier archivo que no reconozcas.
- El cambio solo afecta a la introducción de Windows. La pantalla, el HDR y otras fuentes de compresión pueden seguir produciendo bandas.

## Technical details

| | |
|---|---|
| Original, read only | `Steam/steamui/movies/bigpicture_startup.webm` |
| Steam override | `Steam/config/uioverrides/movies/bigpicture_startup.webm` |
| FFmpeg filters | `gradfun=strength=1.4:radius=24,noise=c0s=3:c0f=u` |
| Encoder | VP9, CRF 4, 8-bit YUV 4:2:0, original audio copied |

The gradient filter smooths small steps. A little uniform luma noise breaks up flat areas. The high quality encode helps preserve this texture at the cost of a larger file. On a Windows test with Steam build 1797911173, the six-second clip kept its 1920 × 1200 resolution and 60 fps. File size grew from about 1.3 MB to 16.9 MB. Results depend on the input and FFmpeg build.

[Steam Client Beta discussion](https://steamcommunity.com/groups/SteamClientBeta/discussions/3/3710432845029406827/) · [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html#gradfun)

Unofficial community project. No Valve video, audio or FFmpeg binaries are included.
