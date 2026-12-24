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
        ) as request:
            with self.assertRaises(ssl.SSLCertVerificationError):
                pe.ensure_encoder(folder)
            context = request.call_args.kwargs['context']
            self.assertTrue(context.check_hostname)
            self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
            self.assertIsNone(pe.cached_encoder(folder))

if __name__ == "__main__":
    unittest.main()
