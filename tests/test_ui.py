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
