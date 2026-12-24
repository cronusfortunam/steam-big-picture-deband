![Steam Big Picture Deband — Keep the intro. Lose the harsh bands.](docs/media/header.svg)

See dark rings around the controller when Steam starts? Reduce **color banding in the Big Picture startup animation** without replacing Valve’s original file.

[**Download for Windows x64 (ZIP)**](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip) · [Release & checksum](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest) · [Español](README.es.md)

![29-second looping tutorial showing how to preview the blue Steam intro, compare both versions, install and restore.](docs/media/tutorial-blue.png)

[Download the tutorial with sound (MP4)](https://raw.githubusercontent.com/cronusfortunam/steam-big-picture-deband/main/docs/media/Steam-Big-Picture-Deband.mp4) · [Compare the still frames](#real-steam-startup-frame)


**First download interrupted?** Deband retries a temporary connection failure and can use Windows' built-in HTTPS client. If the connection is still blocked, open **FFmpeg options**, download the pinned package in your browser (or on another computer), then select the downloaded `.whl` file. Both SHA-256 checks and certificate verification remain enabled.

## Choose one way to get started

| Method | Choose this if you want to… |
| --- | --- |
| [**Windows app**](#windows-app) | Click through a preview and restore with a button. No Python or terminal needed. |
| [**Python**](#python) | Read and run the [script](deband.py) yourself, with automatic install and undo. |
| [**FFmpeg only**](#ffmpeg-only) | Skip the app and script. Run one command, then copy the file yourself. |

All three work locally. No Steam login required. Only the first option uses the unsigned Deband executable.

## Real Steam startup frame

![Steam controller at 2.4 seconds. The original on the left shows rings above the controller. Deband on the right smooths the gradient.](docs/media/controller-comparison-preview.png)

Compare the blue glow above the controller at **2.4 seconds**. The original is on the left and Deband is on the right. Both use the same brightness and color settings.

[Full-size PNG](https://raw.githubusercontent.com/cronusfortunam/steam-big-picture-deband/main/docs/media/controller-comparison-preview.png)

## Windows app

[Download the portable ZIP](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip)

![Windows app showing the playback buttons and highlighted Install step after preview.](docs/media/app-preview.png)

1. **Extract all** files from the ZIP. Open `Steam-Big-Picture-Deband.exe` inside the extracted folder. The app is unsigned. Leave Windows security protections enabled.
2. Check the Steam folder and click **Preview**. On first use, approve the FFmpeg download from PyPI (~31 MB). Watch the download percentage, then wait for the preview. The app checks both the package and executable against pinned SHA-256 hashes.
3. Compare **Play original** and **Play preview** in your WebM player. You can stop here without changing Steam.
4. Choose Steam’s default startup movie. **Exit Steam completely**: choose Steam → Exit, or right-click the Steam icon in the Windows notification area next to the clock (expand hidden icons if needed) and select Exit. Closing the window alone may leave Steam running. Once it has exited, click **Install**, then restart Steam and enter Big Picture.

**To undo**, exit Steam and click **Restore original**. The app removes its copy only if it matches the saved checksum. If it detects an unfamiliar movie or receipt, leave those files in place.

## Python

Use Python 3.10+ and FFmpeg. The script checks for existing custom movies and can undo its own changes.

<details>
<summary><strong>Show Python setup, preview and undo commands</strong></summary>

[Download the source ZIP](https://github.com/cronusfortunam/steam-big-picture-deband/archive/refs/heads/main.zip), extract it and open a terminal in the folder containing `deband.py`. Use Python 3.10+ and a drive with hard link support such as NTFS. If FFmpeg with libvpx-vp9 is already installed and `ffmpeg -version` works in your terminal, you can skip the first command. Otherwise the Python dependency provides it. If your Python launcher is `python`, use that instead of `py`.

```bat
py -m pip install imageio-ffmpeg
py deband.py status
py deband.py preview
```

Open `bigpicture-preview.webm` and compare with the original shown by `status` on the same display. If you prefer the original, discard the preview.

Exit Steam completely before running `py deband.py install`. Restart Steam. To undo, close Steam, run `py deband.py undo` and restart. Undo removes only the generated movie matching the saved SHA-256 checksum. For a custom location append `--steam "D:\Steam"` to each `deband.py` command. Existing custom files or receipts block installation; back them up outside the movies folder rather than deleting unfamiliar files.

</details>

## FFmpeg only

Use your own FFmpeg build with VP9 support or get one below. You manage the new file yourself.

<details>
<summary><strong>Show the FFmpeg command and manual restore steps</strong></summary>

No Windows settings or environment variables to change.

1. Download the [FFmpeg Essentials ZIP for Windows](https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip), a static build listed on [FFmpeg's download page](https://ffmpeg.org/download.html) with the required VP9 encoder. Extract the ZIP.
2. Open the extracted folder, then open its `bin` folder (you should see `ffmpeg.exe`). Click the File Explorer address bar, type `cmd` and press Enter. This opens a command prompt in that exact folder.
3. Copy and run the command below. It assumes Steam is installed in its usual location; if yours is elsewhere, change only the path following `-i`. No PATH setup needed.

```bat
ffmpeg.exe -n -i "C:\Program Files (x86)\Steam\steamui\movies\bigpicture_startup.webm" -map 0:v:0 -map 0:a:0 -vf "gradfun=strength=1.4:radius=24,noise=c0s=3:c0f=u" -c:v libvpx-vp9 -pix_fmt yuv420p -crf 4 -b:v 0 -threads 4 -row-mt 1 -tile-columns 2 -cpu-used 4 -deadline good -c:a copy "%TEMP%\bigpicture-preview.webm"
```

To open the preview, press Win + R, enter `%TEMP%` and open `bigpicture-preview.webm`. Compare with the original in Steam's `steamui\movies` folder. If the result suits you:

- Exit Steam fully. In your Steam folder, create `config\uioverrides\movies` if needed.
- **Only if there is no existing bigpicture_startup.webm or bigpicture_startup.deband.sha256 there**, copy the preview into that folder and name the copy `bigpicture_startup.webm`. Do not overwrite another override or the original under `steamui\movies`.
- Restart Steam with the default startup movie selected. To restore, close Steam and remove only the override you created. If you are unsure which file it is, leave it alone.

</details>

## What changes?

Deband processes the video locally, adds fine grain to smooth dark gradients and copies the audio. Steam loads a separate file from its override folder. The app and Python script need a drive that supports hard links, such as NTFS.

The fix applies only to the default Windows intro. It leaves games, menus, HDR and display settings alone. No Millennium or Float required.

[Technical details](docs/advanced.md#technical-details) · [Steam guide](https://steamcommunity.com/sharedfiles/filedetails/?id=3861599961) · [Report a problem](https://github.com/cronusfortunam/steam-big-picture-deband/issues/new)

Unofficial community project. Startup frame © Valve Corporation. The ZIP contains no Valve video or audio. [Third-party notices](THIRD_PARTY_NOTICES.md)

## Credits

Created and maintained by [cronusfortunam](https://github.com/cronusfortunam), with AI-assisted implementation, testing and documentation using **Raspi (ChatGPT)** and ChatGPT Work.

## License

The project's own source code and original documentation are released under the [MIT License](LICENSE). Third-party software, trademarks and Valve artwork used for illustration remain subject to their own rights and licenses; see [third-party notices](THIRD_PARTY_NOTICES.md).
