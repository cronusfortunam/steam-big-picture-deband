import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import deband


class SteamFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "steamui" / "movies" / deband.MOVIE
        self.source.parent.mkdir(parents=True)
        self.source.write_bytes(b"original")
        self.target = self.root / "config" / "uioverrides" / "movies" / deband.MOVIE
        self.marker = self.target.with_suffix(".deband.sha256")

    def render(self, source, destination, ffmpeg=None):
        self.assertEqual(source, self.source)
        destination.write_bytes(b"processed")

    def test_preview_does_not_change_steam(self):
        preview = self.root / "preview.webm"
        deband.run_action("preview", self.root, preview=preview, renderer=self.render)
        self.assertEqual(preview.read_bytes(), b"processed")
        self.assertFalse(self.target.exists())
        self.assertEqual(self.source.read_bytes(), b"original")

    def test_install_then_restore(self):
        with patch("deband.steam_running", return_value=False):
            deband.run_action("install", self.root, renderer=self.render)
            self.assertEqual(deband.inspect(self.root)["state"], "installed")
            self.assertEqual(self.target.read_bytes(), b"processed")
            deband.run_action("undo", self.root)
            self.assertFalse(self.target.exists())
            self.assertFalse(self.marker.exists())
            self.assertEqual(self.source.read_bytes(), b"original")

    def test_foreign_override_never_overwritten_or_removed(self):
        self.target.parent.mkdir(parents=True)
        self.target.write_bytes(b"custom")
        with patch("deband.steam_running", return_value=False):
            for action in ("install", "undo"):
                with self.assertRaises(deband.DebandError):
                    deband.run_action(action, self.root, renderer=self.render)
        self.assertEqual(self.target.read_bytes(), b"custom")

    def test_corrupt_receipt_is_foreign_and_never_deleted(self):
        self.target.parent.mkdir(parents=True)
        self.target.write_bytes(b"custom")
        self.marker.write_bytes(b"\xff")
        self.assertEqual(deband.inspect(self.root)["state"], "foreign")
        with patch("deband.steam_running", return_value=False):
            with self.assertRaises(deband.DebandError):
                deband.run_action("undo", self.root)
        self.assertTrue(self.target.exists())
        self.assertTrue(self.marker.exists())

    def test_modified_override_never_removed(self):
        with patch("deband.steam_running", return_value=False):
            deband.run_action("install", self.root, renderer=self.render)
            self.target.write_bytes(b"changed")
            with self.assertRaises(deband.DebandError):
                deband.run_action("undo", self.root)
        self.assertEqual(self.target.read_bytes(), b"changed")

    def test_failed_render_leaves_no_override_or_receipt(self):
        def fail(*args):
            raise OSError("simulated failure")
        with patch("deband.steam_running", return_value=False):
            with self.assertRaises(OSError):
                deband.run_action("install", self.root, renderer=fail)
        self.assertFalse(self.target.exists())
        self.assertFalse(self.marker.exists())

    def test_steam_running_blocks_install_and_restore(self):
        with patch("deband.steam_running", return_value=True):
            for action in ("install", "undo"):
                with self.assertRaisesRegex(deband.DebandError, "Steam"):
                    deband.run_action(action, self.root, renderer=self.render)
        self.assertFalse(self.target.exists())

    def test_preview_does_not_overwrite_existing_file(self):
        preview = self.root / "preview.webm"
        preview.write_bytes(b"keep")
        with self.assertRaises(deband.DebandError):
            deband.run_action("preview", self.root, preview=preview, renderer=self.render)
        self.assertEqual(preview.read_bytes(), b"keep")

    def test_missing_source_blocks_install(self):
        self.source.unlink()
        with patch("deband.steam_running", return_value=False):
            with self.assertRaises(deband.DebandError):
                deband.run_action("install", self.root, renderer=self.render)

if __name__ == "__main__":
    unittest.main()
