![Steam Big Picture Deband — Keep the intro. Lose the harsh bands.](docs/media/header.svg)

**Smooth out the dark rings in Steam's Big Picture startup movie. Keep the original animation.**

[**Download for Windows x64**](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip) · [Releases](https://github.com/cronusfortunam/steam-big-picture-deband/releases) · [Español](README.es.md)

Windows 64-bit · No Steam login · Local processing · Reversible · No Millennium or Float required

## See it in action

![App preview, real Steam before and after, then an equally contrast-enhanced diagnostic comparison](docs/media/demo.gif)

The ten-second GIF shows the actual Windows app followed by a real decoded frame from Steam's original startup video and the installed Deband override. The last panel **amplifies grayscale contrast equally on both sides** to reveal the dark gradient steps; it is a diagnostic view, not a change to the actual video or display settings.

[Open the contrast-enhanced comparison as a PNG](docs/media/steam-gradient-diagnostic.png) · [Unadjusted real comparison](docs/media/steam-gradient-comparison.png) · [Windows app screenshot](docs/media/app-preview.png)

[Full-quality synthetic test video](https://raw.githubusercontent.com/cronusfortunam/steam-big-picture-deband/main/docs/media/comparison.mp4) · [Synthetic test comparison](docs/media/comparison.png)

### Real Steam startup frame

![Identical gradient crop from the original Steam animation and corrected override at 00:01.](docs/media/steam-gradient-comparison.png)

Left: the original gradient; right: the installed Deband override, decoded from the same timestamp on Windows. The crop is shown without brightness or contrast adjustment. Open the image at full size to see the difference. This is a digital comparison, not a photograph of a display.

## Get started

### Option 1: Portable Windows app

1. [Download the portable ZIP](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip), extract the **entire folder** and open `Steam-Big-Picture-Deband.exe`. No Python installation or command prompt needed.
2. Select your Steam folder if it isn't detected. Click **Preview**, then **Play original** and **Play preview** to compare. On first use, the app asks permission to download FFmpeg (about 31 MB) from PyPI and verifies SHA-256 before running it.
3. Exit Steam completely, then click **Install** and restart Steam with the default startup movie selected.
4. To undo, close Steam and click **Restore original**. The app removes only its verified override, never the original video.

The release is unsigned. If Windows or your organization blocks it, don't turn off security protections. Use the source or manual method below instead. See [third-party notices](THIRD_PARTY_NOTICES.md).

### Option 2: Python CLI

[Download the source ZIP](https://github.com/cronusfortunam/steam-big-picture-deband/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing `deband.py`. Use Python 3.10+ and a drive with hard link support such as NTFS. If FFmpeg with libvpx-vp9 is already installed and `ffmpeg -version` works in your terminal, you can skip the first command. Otherwise the Python dependency provides it. If your Python launcher is `python`, use that instead of `py`.

```bat
py -m pip install imageio-ffmpeg
py deband.py status
py deband.py preview
```

Open `bigpicture-preview.webm` and compare with the original shown by `status` on the same display. If you prefer the original, discard the preview.

Exit Steam completely before running `py deband.py install`. Restart Steam. To undo, close Steam, run `py deband.py undo` and restart. Undo removes only the generated movie matching the saved SHA-256 checksum. For a custom location append `--steam "D:\Steam"` to each command. Existing custom files or receipts block installation; back them up outside the movies folder rather than deleting unfamiliar files.

### Option 3: FFmpeg only (no app or Python)

No Windows settings or environment variables to change.

1. Download the [FFmpeg Essentials ZIP for Windows](https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip), a static build listed on [FFmpeg's download page](https://ffmpeg.org/download.html) with the required VP9 encoder. Extract the ZIP.
2. Open the extracted folder, then open its `bin` folder (you should see `ffmpeg.exe`). Click the File Explorer address bar, type `cmd` and press Enter. This opens a command prompt in that exact folder.
3. Copy and run the command below. It assumes Steam is installed in its usual location; if yours is elsewhere, change only the path following `-i`. No PATH setup needed.

```bat
ffmpeg.exe -n -i "C:\Program Files (x86)\Steam\steamui\movies\bigpicture_startup.webm" -map 0:v:0 -map 0:a:0 -vf "gradfun=strength=1.4:radius=24,noise=c0s=3:c0f=u" -c:v libvpx-vp9 -pix_fmt yuv420p -crf 4 -b:v 0 -threads 4 -row-mt 1 -tile-columns 2 -cpu-used 4 -deadline good -c:a copy "%TEMP%\bigpicture-preview.webm"
```

To open the preview, press Win + R, enter `%TEMP%` and open `bigpicture-preview.webm`. Compare with the original in Steam's `steamui\movies` folder. If the result suits you:

- Exit Steam fully. Create `config\uioverrides\movies` if needed.
- **Only if no custom movie already exists there**, copy the preview into that folder and name the copy `bigpicture_startup.webm`. Do not overwrite another override or the original under `steamui\movies`.
- Restart Steam with the default startup movie selected. To restore, close Steam and remove only the override you created. If you are unsure which file it is, leave it alone.

## Technical details

| | |
|---|---|
| Original, read only | `Steam/steamui/movies/bigpicture_startup.webm` |
| Steam override | `Steam/config/uioverrides/movies/bigpicture_startup.webm` |
| FFmpeg filters | `gradfun=strength=1.4:radius=24,noise=c0s=3:c0f=u` |
| Encoder | VP9, CRF 4, 8-bit YUV 4:2:0, original audio copied |

The gradient filter smooths small steps. A little uniform luma noise breaks up flat areas. The high quality encode helps preserve this texture at the cost of a larger file. On a Windows test with Steam build 1797911173, the six-second clip kept its 1920 × 1200 resolution and 60 fps. File size grew from about 1.3 MB to 16.9 MB. Results depend on the input and FFmpeg build. This targets the Windows intro only: display processing, HDR settings and compression elsewhere can still cause banding.

## Community feedback

If you try it, please tell us whether the rings look less pronounced and whether HDR was on or off.

- [Steam Community guide: How to fix color banding](https://steamcommunity.com/sharedfiles/filedetails/?id=3861599961)
- [Steam Client Beta: Significant Banding Artifacts](https://steamcommunity.com/groups/SteamClientBeta/discussions/3/3710432845029406827/)
- [Steam Client Beta: Startup video has visible colour banding](https://steamcommunity.com/groups/SteamClientBeta/discussions/3/3546050190324338134/)
- [Report an issue](https://github.com/cronusfortunam/steam-big-picture-deband/issues) · [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html#gradfun)

Unofficial community project. No complete Valve video, audio or FFmpeg binaries are included. The animated demo and still comparisons show small gradient crops from the actual Steam video; the separate synthetic test video uses generated media.
