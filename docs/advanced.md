# Advanced setup

[Back to the Windows app](../README.md)

## Python CLI

[Download the source ZIP](https://github.com/cronusfortunam/steam-big-picture-deband/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing `deband.py`. Use Python 3.10+ and a drive with hard link support such as NTFS. If FFmpeg with libvpx-vp9 is already installed and `ffmpeg -version` works in your terminal, you can skip the first command. Otherwise the Python dependency provides it. If your Python launcher is `python`, use that instead of `py`.

```bat
py -m pip install imageio-ffmpeg
py deband.py status
py deband.py preview
```

Open `bigpicture-preview.webm` and compare with the original shown by `status` on the same display. If you prefer the original, discard the preview.

Exit Steam completely before running `py deband.py install`. Restart Steam. To undo, close Steam, run `py deband.py undo` and restart. Undo removes only the generated movie matching the saved SHA-256 checksum. For a custom location append `--steam "D:\Steam"` to each command. Existing custom files or receipts block installation; back them up outside the movies folder rather than deleting unfamiliar files.

## FFmpeg only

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

