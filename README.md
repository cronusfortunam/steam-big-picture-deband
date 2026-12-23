# Steam Big Picture Deband

See dark rings around the controller when Steam starts? Reduce **color banding in the Big Picture startup animation** without replacing Valve’s original file.

[**Download for Windows x64 (ZIP)**](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest/download/Steam-Big-Picture-Deband-Windows-x64.zip) · [Release & checksum](https://github.com/cronusfortunam/steam-big-picture-deband/releases/latest) · [Español](README.es.md)

Portable · No Python installation or terminal · No Steam login

## Real Steam startup frame

![Steam controller at 2.4 seconds. The original on the left shows rings above the controller. Deband on the right smooths the gradient.](docs/media/controller-comparison-preview.png)

Look above the controller at **2.4 seconds**. The top row shows the original and processed frames. The bottom row boosts contrast equally on both sides to reveal the steps. Your intro keeps its normal brightness.

[Full-size PNG](https://raw.githubusercontent.com/cronusfortunam/steam-big-picture-deband/main/docs/media/controller-comparison-preview.png) · [Animated comparison (APNG)](https://raw.githubusercontent.com/cronusfortunam/steam-big-picture-deband/main/docs/media/controller-lossless-demo.png) · [Watch the 24-second walkthrough (MP4)](https://raw.githubusercontent.com/cronusfortunam/steam-big-picture-deband/main/docs/media/Steam-Big-Picture-Deband.mp4)

## Try it on your PC

1. **Extract all** files from the ZIP. Open `Steam-Big-Picture-Deband.exe` inside the extracted folder. The app is unsigned. Leave Windows security protections enabled.
2. Check the Steam folder and click **Preview**. On first use, approve the FFmpeg download from PyPI (~31 MB). The app checks both the package and executable against pinned SHA-256 hashes.
3. Compare **Play original** and **Play preview** in your WebM player. You can stop here without changing Steam.
4. Choose Steam’s default startup movie, exit Steam completely, then click **Install**. Restart Steam and enter Big Picture.

**To undo**, exit Steam and click **Restore original**. The app removes its copy only if it matches the saved checksum. If it detects an unfamiliar movie or receipt, leave those files in place.

## What changes?

Deband processes the video locally, adds fine grain to smooth dark gradients and copies the audio. Steam loads a separate file from its override folder. Use a drive that supports hard links, such as NTFS.

The fix applies only to the default Windows intro. It leaves games, menus, HDR and display settings alone. No Millennium or Float required.

[App screenshot](docs/media/app-preview.png) · [Technical details & optional CLI](docs/advanced.md) · [Steam guide](https://steamcommunity.com/sharedfiles/filedetails/?id=3861599961) · [Report a problem](https://github.com/cronusfortunam/steam-big-picture-deband/issues/new)

Unofficial community project. Startup frame © Valve Corporation. The ZIP contains no Valve video or audio. [Third-party notices](THIRD_PARTY_NOTICES.md)
