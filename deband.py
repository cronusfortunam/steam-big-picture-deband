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


class DebandError(RuntimeError):
    """An operation stopped safely without changing someone else's files."""


def steam_running():
    if sys.platform != "win32":
        return False
    tasklist = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tasklist.exe"
    result = subprocess.run([str(tasklist), "/FO", "CSV", "/NH"],
                            capture_output=True, check=True,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return any(line.lstrip().lower().startswith((b'"steam.exe",', b'"steamwebhelper.exe",'))
               for line in result.stdout.splitlines())


def render(source, dest, ffmpeg=None):
    ff = [str(ffmpeg or encoder()), "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror"]
    # A portable windowed executable must not open surprise console windows.
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    for command in (
        ff + ["-n", "-i", str(source), "-map", "0:v:0", "-map", "0:a:0",
              "-vf", FILTER, "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p",
              "-crf", "4", "-b:v", "0", "-threads", "4", "-row-mt", "1",
              "-tile-columns", "2", "-cpu-used", "4", "-deadline", "good",
              "-c:a", "copy", str(dest)],
        ff + ["-i", str(dest), "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"],
    ):
        result = subprocess.run(command, capture_output=True, creationflags=flags)
        if result.returncode:
            raise DebandError(result.stderr.decode("utf-8", errors="replace").strip()
                              or "FFmpeg could not process the video.")


def paths(root):
    root = Path(root)
    source = root / "steamui" / "movies" / MOVIE
    target = root / "config" / "uioverrides" / "movies" / MOVIE
    return source, target, target.with_suffix(".deband.sha256")


def inspect(root):
    source, target, marker = paths(root)
    present, tracked = os.path.lexists(target), os.path.lexists(marker)
    try:
        matching = (target.is_file() and not target.is_symlink() and
                    marker.is_file() and not marker.is_symlink() and
                    digest(target) == marker.read_text(encoding="ascii").strip())
    except (OSError, UnicodeError):
        matching = False
    state = "installed" if matching else "foreign" if present or tracked else "original"
    return {"source": source, "target": target, "marker": marker,
            "source_exists": source.is_file(), "state": state}


def run_action(action, root, *, preview=None, ffmpeg=None, renderer=render):
    source, target, marker = paths(root)
    if action not in ("preview", "install", "undo"):
        raise ValueError(f"Unknown action: {action}")
    if action in ("install", "undo") and steam_running():
        raise DebandError("Close Steam completely before changing the startup video.")
    if not source.is_file():
        raise DebandError("Steam intro missing. Check the original movie or Steam folder.")
    if action == "undo":
        if inspect(root)["state"] != "installed":
            raise DebandError("No matching override. Nothing removed.")
        target.unlink()
        marker.unlink()
        return source
    install = action == "install"
    if install and (os.path.lexists(target) or os.path.lexists(marker)):
        raise DebandError("Existing override or receipt. Nothing overwritten.")
    output = target if install else Path(preview or Path.cwd() / "bigpicture-preview.webm")
    if os.path.lexists(output):
        raise DebandError("Output already exists. Move it first.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        result = Path(tmp) / MOVIE
        renderer(source, result, ffmpeg)
        if install:
            # Steam could have restarted while encoding. Don't alter it then.
            if steam_running():
                raise DebandError("Close Steam completely before installing the preview.")
            with marker.open("x", encoding="ascii") as f:
                f.write(digest(result) + "\n")
        try:
            # Atomically refuse an existing destination, including a racing install.
            os.link(result, output)
        except OSError:
            if install:
                marker.unlink()
            raise
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["status", "preview", "install", "undo"])
    parser.add_argument("--steam", type=Path, default=steam_dir(), help="Steam folder")
    args = parser.parse_args()
    if args.action == "status":
        report = inspect(args.steam)
        print("Source:", report["source"], report["source_exists"])
        print("Override:", report["target"], report["state"] != "original")
        print("Matches this tool's receipt:", report["state"] == "installed")
        return
    output = run_action(args.action, args.steam)
    print("Override removed. Restart Steam." if args.action == "undo" else f"Created: {output}")
    if args.action == "install":
        print("Restart Steam and enter Big Picture.")


if __name__ == "__main__":
    try:
        main()
    except (DebandError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
