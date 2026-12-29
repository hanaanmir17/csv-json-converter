import contextlib
import csv
import io
import json
import os
import tempfile
import unittest
from unittest import mock

import convert


class ConvertTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)

    def run_cli(self, *args):
        output = io.StringIO()
        with mock.patch("sys.argv", ["convert.py", *args]), contextlib.redirect_stdout(output):
            convert.main()
        return output.getvalue()

    def write_json(self, data):
        with open("in.json", "w", encoding="utf-8") as f:
            json.dump(data, f)

    def test_keys_missing_from_the_first_object_become_columns(self):
        self.write_json([{"name": "Asha"}, {"name": "Ben", "email": "ben@example.com"}])
        self.run_cli("in.json", "out.csv")
        with open("out.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows, [
            {"name": "Asha", "email": ""},
            {"name": "Ben", "email": "ben@example.com"},
        ])

    def test_list_of_non_objects_is_reported(self):
        self.write_json([1, 2])
        self.assertIn("list of objects", self.run_cli("in.json", "out.csv"))
        self.assertFalse(os.path.exists("out.csv"))


if __name__ == "__main__":
    unittest.main()
