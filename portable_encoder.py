"""Obtain the FFmpeg binary from a pinned, hashed upstream PyPI wheel.

The app never redistributes the wheel, and does not run pip or install Python.
The user chooses to fetch it directly on first use.
"""
import hashlib
import io
import os
import ssl
from pathlib import Path
import tempfile
import urllib.request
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


def ensure_encoder(folder=None, progress=lambda count: None):
    folder = Path(folder if folder is not None else cache_dir())
    verified = cached_encoder(folder)
    if verified:
        return verified
    data = bytearray()
    with urllib.request.urlopen(URL, timeout=60, context=download_context()) as response:
        while chunk := response.read(256 * 1024):
            data += chunk
            if len(data) > WHEEL_LIMIT:
                raise ValueError("Upstream download is larger than expected.")
            progress(len(data))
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
