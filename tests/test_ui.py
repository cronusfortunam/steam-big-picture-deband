import sys
import unittest
from desktop import button_states, STRINGS

class UiTests(unittest.TestCase):
    def test_foreign_override_allows_only_preview(self):
        self.assertEqual(button_states(True, "foreign"), (True, False, False))
    def test_installed_allows_restore_not_install(self):
        self.assertEqual(button_states(True, "installed"), (True, False, True))
    def test_missing_source_disables_all(self):
        self.assertEqual(button_states(False, "original"), (False, False, False))
    def test_busy_disables_all(self):
        self.assertEqual(button_states(True, "original", busy=True), (False, False, False))
    def test_translations_have_same_keys(self):
        self.assertEqual(set(STRINGS["en"]), set(STRINGS["es"]))


@unittest.skipUnless(sys.platform == "win32", "Windows desktop test")
class WindowTests(unittest.TestCase):
    def test_preview_and_download_states(self):
        import tempfile
        import tkinter as tk
        from pathlib import Path
        import deband
        import portable_encoder as pe
        from desktop import App

        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = deband.paths(folder)[0]
            source.parent.mkdir(parents=True)
            source.write_bytes(b"fixture")
            root = tk.Tk()
            root.withdraw()
            app = App(root, steam=folder)
            self.addCleanup(root.destroy)
            self.addCleanup(app.temp.cleanup)
            self.assertEqual(str(app.buttons["preview"].cget("style")), "Accent.TButton")
            app.busy = True
            app.refresh()
            app.events.put(("bytes", pe.WHEEL_BYTES // 2))
            app.poll()
            self.assertEqual(float(app.progress["value"]), 50)
            self.assertIn("50%", app.status["text"])
            result = Path(app.temp.name) / "preview.webm"
            result.write_bytes(b"preview")
            app.events.put(("done", ("preview", folder, result)))
            app.poll()
            self.assertEqual(str(app.buttons["install"].cget("style")), "Accent.TButton")
            app.switch_language()
            self.assertEqual(app.status["text"], STRINGS["es"]["done_preview"])
            app.folder.set(str(folder / "missing"))
            self.assertIsNone(app.preview)
            self.assertTrue(app.buttons["install"].instate(["disabled"]))
