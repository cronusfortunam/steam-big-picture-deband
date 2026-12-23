"""Reduce dark gradient banding in the Steam Big Picture intro on Windows."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

MOVIE = "bigpicture_startup.webm"
FILTER = "gradfun=strength=1.4:radius=24,noise=c0s=3:c0f=u"


def steam_dir():
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
                return Path(winreg.QueryValueEx(key, "SteamPath")[0])
        except OSError:
            pass
    return Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Steam"


def encoder():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
    except ImportError:
        raise SystemExit("Install FFmpeg or run: py -m pip install imageio-ffmpeg")
    return imageio_ffmpeg.get_ffmpeg_exe()


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def render(source, dest):
    ff = [encoder(), "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror"]
    subprocess.run(ff + [
        "-n", "-stats", "-i", str(source), "-map", "0:v:0", "-map", "0:a:0",
        "-vf", FILTER, "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p",
        "-crf", "4", "-b:v", "0", "-threads", "4", "-row-mt", "1",
        "-tile-columns", "2", "-cpu-used", "4", "-deadline", "good",
        "-c:a", "copy", str(dest)
    ], check=True)
    subprocess.run(ff + ["-i", str(dest), "-map", "0:v:0", "-map", "0:a:0",
                         "-f", "null", "-"], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["status", "preview", "install", "undo"])
    parser.add_argument("--steam", type=Path, default=steam_dir(), help="Steam folder")
    args = parser.parse_args()
    source = args.steam / "steamui" / "movies" / MOVIE
    target = args.steam / "config" / "uioverrides" / "movies" / MOVIE
    marker = target.with_suffix(".deband.sha256")
    present = os.path.lexists(target)
    tracked = os.path.lexists(marker)
    if args.action == "status":
        print("Source:", source, source.is_file())
        print("Override:", target, present)
        print("Matches this tool's receipt:", present and target.is_file() and
              marker.is_file() and digest(target) == marker.read_text().strip())
        return
    if args.action == "undo":
        if not (target.is_file() and marker.is_file() and
                digest(target) == marker.read_text().strip()):
            raise SystemExit("No matching override. Nothing removed.")
        target.unlink()
        marker.unlink()
        print("Override removed. Restart Steam.")
        return
    if not source.is_file():
        raise SystemExit("Steam intro missing. Check --steam and the original movie.")
    install = args.action == "install"
    if install and (present or tracked):
        raise SystemExit("Existing override or receipt. Nothing overwritten. See README.")
    output = target if install else Path.cwd() / "bigpicture-preview.webm"
    if os.path.lexists(output):
        raise SystemExit("Output already exists. Move it first.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        result = Path(tmp) / MOVIE
        render(source, result)
        if install:
            checksum = digest(result)
            with marker.open("x", encoding="ascii") as f:
                f.write(checksum + "\n")
        try:
            # Atomically refuse any existing destination, including a racing install.
            os.link(result, output)
        except OSError:
            if install:
                marker.unlink()
            raise
    print("Created:", output)
    if install:
        print("Restart Steam and enter Big Picture.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
