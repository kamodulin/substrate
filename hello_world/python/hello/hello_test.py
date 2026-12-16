"""Tests for hello."""

import unittest

from hello_world.python.hello import hello


class MessageTest(unittest.TestCase):
    def test_message_includes_name(self):
        self.assertEqual(hello.message("Ada"), "Hello, Ada!")

    def test_message_trims_surrounding_whitespace(self):
        self.assertEqual(hello.message("  Ada  "), "Hello, Ada!")

    def test_message_rejects_blank_name(self):
        with self.assertRaises(hello.BlankNameError):
            hello.message("   ")


if __name__ == "__main__":
    unittest.main()
