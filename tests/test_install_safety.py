"""Regression cases for changes that occur while a movie is encoding."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import deband


class InstallationSafety(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "Steam test"
        self.source, self.target, self.receipt = deband.paths(self.root)
        self.source.parent.mkdir(parents=True)
        self.source.write_bytes(b"original")

    def render(self, source, output, encoder):
        output.write_bytes(b"processed")

    @patch("deband.steam_running", side_effect=[False, True])
    def test_restart_during_render(self, running):
        with self.assertRaises(deband.DebandError):
            deband.run_action("install", self.root, renderer=self.render)
        self.assertFalse(self.target.exists())
        self.assertFalse(self.receipt.exists())

    @patch("deband.steam_running", return_value=False)
    def test_custom_movie_arrives_during_render(self, running):
        def racing_render(*args):
            self.render(*args)
            self.target.write_bytes(b"custom")

        with self.assertRaises(FileExistsError):
            deband.run_action("install", self.root, renderer=racing_render)
        self.assertEqual(self.target.read_bytes(), b"custom")
        self.assertFalse(self.receipt.exists())

    @patch("deband.steam_running", return_value=False)
    @patch("deband.os.link", side_effect=OSError("hard links unsupported"))
    def test_link_failure_rolls_back_receipt(self, link, running):
        with self.assertRaises(OSError):
            deband.run_action("install", self.root, renderer=self.render)
        self.assertEqual(deband.inspect(self.root)["state"], "original")
        self.assertEqual(self.source.read_bytes(), b"original")
