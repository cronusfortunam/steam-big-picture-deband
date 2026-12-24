import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import portable_encoder as pe

class EncoderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.exe = b"fixture encoder"
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as archive:
            archive.writestr(pe.MEMBER, self.exe)
            archive.writestr("../outside.exe", b"do not extract")
        self.wheel = stream.getvalue()

    def test_hash_verified_and_only_expected_binary_extracted(self):
        with patch.object(pe, "WHEEL_SHA", hashlib.sha256(self.wheel).hexdigest()), patch.object(pe, "EXE_SHA", hashlib.sha256(self.exe).hexdigest()), patch("urllib.request.urlopen", return_value=io.BytesIO(self.wheel)):
            path = pe.ensure_encoder(self.root)
            self.assertEqual(path.read_bytes(), self.exe)
            self.assertEqual(pe.cached_encoder(self.root), path)
            self.assertEqual(list(self.root.iterdir()), [path])

    def test_wrong_package_hash_never_installed(self):
        with patch("urllib.request.urlopen", return_value=io.BytesIO(self.wheel)):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                pe.ensure_encoder(self.root)
        self.assertIsNone(pe.cached_encoder(self.root))
        self.assertFalse(any(self.root.iterdir()))

    def test_connection_reset_retries_then_verifies(self):
        import urllib.error
        reset=urllib.error.URLError(ConnectionResetError(10054, "reset"))
        with patch.object(pe,"WHEEL_SHA",hashlib.sha256(self.wheel).hexdigest()), patch.object(pe,"EXE_SHA",hashlib.sha256(self.exe).hexdigest()), patch("urllib.request.urlopen",side_effect=[reset,io.BytesIO(self.wheel)]) as request:
            self.assertEqual(pe.ensure_encoder(self.root).read_bytes(),self.exe)
            self.assertEqual(request.call_count,2)

    def test_windows_fallback_still_verifies_package(self):
        import urllib.error
        reset=urllib.error.URLError(ConnectionResetError(10054, "reset"))
        with patch.object(pe,"WHEEL_SHA",hashlib.sha256(self.wheel).hexdigest()), patch.object(pe,"EXE_SHA",hashlib.sha256(self.exe).hexdigest()), patch("urllib.request.urlopen",side_effect=reset), patch.object(pe,"native_curl",return_value=Path("curl.exe")), patch.object(pe,"download_native",return_value=self.wheel) as fallback:
            self.assertEqual(pe.ensure_encoder(self.root).read_bytes(),self.exe)
            fallback.assert_called_once()

    def test_native_download_keeps_https_and_disables_curlrc(self):
        def run(args, **kwargs):
            self.assertEqual(args[1], "--disable")
            self.assertIn("=https", args)
            self.assertEqual(args[args.index("--proto-redir")+1], "=https")
            self.assertNotIn("--insecure", args)
            self.assertFalse(kwargs.get("shell",False))
            Path(args[args.index("--output")+1]).write_bytes(self.wheel)
        with patch("subprocess.run",side_effect=run):
            self.assertEqual(pe.download_native(Path("curl.exe"),lambda count:None),self.wheel)

    def test_manual_wheel_has_same_integrity_checks(self):
        wheel=self.root/"manual.whl"
        wheel.write_bytes(self.wheel)
        with patch.object(pe,"WHEEL_SHA",hashlib.sha256(self.wheel).hexdigest()), patch.object(pe,"EXE_SHA",hashlib.sha256(self.exe).hexdigest()), patch("urllib.request.urlopen") as request:
            self.assertEqual(pe.ensure_encoder(self.root/"encoder",wheel_path=wheel).read_bytes(),self.exe)
            request.assert_not_called()
        wheel.write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            pe.ensure_encoder(self.root/"other",wheel_path=wheel)
        self.assertIsNone(pe.cached_encoder(self.root/"other"))

    def test_tampered_cache_is_not_used(self):
        path = self.root / pe.EXE_NAME
        path.write_bytes(b"tampered")
        self.assertIsNone(pe.cached_encoder(self.root))


class PortableTLSTests(unittest.TestCase):
    def test_https_context_verifies_certificates_and_loads_roots(self):
        import ssl
        context = pe.download_context()
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertGreater(context.cert_store_stats()['x509_ca'], 0)

    def test_download_uses_verified_https_context(self):
        import ssl
        with tempfile.TemporaryDirectory() as folder, patch(
            'urllib.request.urlopen', side_effect=ssl.SSLCertVerificationError('bad certificate')
        ) as request, patch.object(pe, 'native_curl', return_value=None):
            with self.assertRaises(ssl.SSLCertVerificationError):
                pe.ensure_encoder(folder)
            context = request.call_args.kwargs['context']
            self.assertTrue(context.check_hostname)
            self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
            self.assertIsNone(pe.cached_encoder(folder))

if __name__ == "__main__":
    unittest.main()
