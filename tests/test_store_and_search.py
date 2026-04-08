from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from internal.store.sqlite import EngramStore  # noqa: E402


class TestStoreAndSearch(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        db_path = Path(self.tmpdir.name) / "engram-test.db"
        self.store = EngramStore(db_path=db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_save_and_get_memory(self):
        saved = self.store.save_memory(
            "decision", "usar REFramework", ["uipath"], "proj-a"
        )
        fetched = self.store.get_memory(saved["id"])

        self.assertIsNotNone(fetched)
        self.assertEqual(fetched["content"], "usar REFramework")
        self.assertEqual(fetched["type"], "decision")
        self.assertEqual(fetched["project"], "proj-a")

    def test_search_with_filters(self):
        self.store.save_memory(
            "decision", "usar queue transaccional", ["queue"], "proj-a"
        )
        self.store.save_memory("convention", "naming camelCase", ["style"], "proj-b")

        by_query = self.store.search_memory("queue")
        self.assertEqual(len(by_query), 1)

        by_type = self.store.search_memory("", memory_type="convention")
        self.assertEqual(len(by_type), 1)
        self.assertEqual(by_type[0]["project"], "proj-b")

    def test_delete_memory(self):
        saved = self.store.save_memory("reference", "repo SAP", [], None)
        deleted = self.store.delete_memory(saved["id"])
        missing = self.store.get_memory(saved["id"])

        self.assertTrue(deleted)
        self.assertIsNone(missing)


if __name__ == "__main__":
    unittest.main()
