"""Obtain the FFmpeg binary from a pinned, hashed upstream PyPI wheel.

The app never redistributes the wheel, and does not run pip or install Python.
The user chooses to fetch it directly on first use.
"""
import hashlib
import http.client
import io
import os
import ssl
import subprocess
import time
from pathlib import Path
import tempfile
import urllib.request
import urllib.error
import zipfile

from deband import digest

URL = ("https://files.pythonhosted.org/packages/2c/c6/"
       "fa760e12a2483469e2bf5058c5faff664acf66cadb4df2ad6205b016a73d/"
       "imageio_ffmpeg-0.6.0-py3-none-win_amd64.whl")
WHEEL_SHA = "02fa47c83703c37df6bfe4896aab339013f62bf02c5ebf2dce6da56af04ffc0a"
EXE_SHA = "2ce797a0f88d7f067180338fb227f7b1928ea727bd9a4d7a1d022f7c52af71a3"
EXE_NAME = "ffmpeg-win-x86_64-v7.1.exe"
MEMBER = "imageio_ffmpeg/binaries/" + EXE_NAME
WHEEL_BYTES = 31_246_824  # Pinned PyPI wheel size for the progress indicator.
WHEEL_LIMIT = 40 * 1024 * 1024
EXE_LIMIT = 150 * 1024 * 1024


def cache_dir():
    return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "SteamBigPictureDeband" / "encoder"


def cached_encoder(folder):
    path = Path(folder) / EXE_NAME
    if path.is_file() and not path.is_symlink() and digest(path) == EXE_SHA:
        return path
    return None


def download_context():
    # Keep certificate and hostname verification enabled. Augment Windows'
    # system roots with the portable bundle's Mozilla CA roots (fresh Windows
    # profiles, including Sandbox, may not have populated system roots yet).
    context = ssl.create_default_context()
    try:
        import certifi
    except ImportError:
        # The source CLI can still use the OS trust store.
        return context
    context.load_verify_locations(cafile=certifi.where())
    return context


class NetworkDownloadError(Exception):
    """Both verified download paths failed; the user may import the pinned wheel."""


def bounded_read(path):
    with Path(path).open("rb") as stream:
        data = stream.read(WHEEL_LIMIT + 1)
    if len(data) > WHEEL_LIMIT:
        raise ValueError("Upstream download is larger than expected.")
    return data


def download_python(progress):
    data = bytearray()
    with urllib.request.urlopen(URL, timeout=30, context=download_context()) as response:
        while chunk := response.read(256 * 1024):
            data += chunk
            if len(data) > WHEEL_LIMIT:
                raise ValueError("Upstream download is larger than expected.")
            progress(len(data))
    return data


def native_curl():
    if os.name != "nt":
        return None
    path = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "curl.exe"
    return path if path.is_file() else None


def download_native(curl, progress):
    # Use only Windows' bundled curl with its normal certificate/hostname
    # validation; ignore curlrc and refuse non-HTTPS redirects.
    with tempfile.TemporaryDirectory(prefix="deband-download-") as temp:
        target = Path(temp) / "encoder.whl"
        args = [str(curl), "--disable", "--fail", "--location", "--silent", "--show-error",
                "--proto", "=https", "--proto-redir", "=https", "--retry", "2",
                "--retry-all-errors", "--retry-delay", "1", "--connect-timeout", "15",
                "--max-time", "90", "--max-filesize", str(WHEEL_LIMIT),
                "--output", str(target), URL]
        progress(0)
        subprocess.run(args, check=True, timeout=190, capture_output=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        data = bounded_read(target)
        progress(len(data))
        return data


def download_wheel(progress):
    last_error = None
    for attempt in range(2):
        try:
            progress(0)
            return download_python(progress)
        except (urllib.error.URLError, ConnectionError, TimeoutError, ssl.SSLError, http.client.IncompleteRead) as exc:
            last_error = exc
            cause = getattr(exc, "reason", exc)
            if isinstance(cause, ssl.SSLCertVerificationError):
                break  # do not weaken TLS; use Windows' own trusted client
            if attempt == 0:
                time.sleep(0.5)
    curl = native_curl()
    if curl is None:
        raise last_error
    try:
        return download_native(curl, progress)
    except (OSError, subprocess.SubprocessError) as exc:
        raise NetworkDownloadError("FFmpeg download was interrupted. Retry or use the verified package option.") from exc


def ensure_encoder(folder=None, progress=lambda count: None, *, wheel_path=None):
    folder = Path(folder if folder is not None else cache_dir())
    verified = cached_encoder(folder)
    if verified:
        return verified
    data = bounded_read(wheel_path) if wheel_path is not None else download_wheel(progress)
    if hashlib.sha256(data).hexdigest() != WHEEL_SHA:
        raise ValueError("FFmpeg package SHA-256 verification failed. Nothing installed.")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if archive.getinfo(MEMBER).file_size > EXE_LIMIT:
            raise ValueError("Unexpected FFmpeg binary size.")
        binary = archive.read(MEMBER)
    if hashlib.sha256(binary).hexdigest() != EXE_SHA:
        raise ValueError("FFmpeg binary SHA-256 verification failed. Nothing installed.")
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        path = Path(temp) / EXE_NAME
        path.write_bytes(binary)
        os.replace(path, folder / EXE_NAME)
    return folder / EXE_NAME
