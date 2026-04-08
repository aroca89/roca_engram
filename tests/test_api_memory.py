from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from fastapi.testclient import TestClient
except Exception:  # pragma: no cover
    TestClient = None

try:
    from internal.api import server  # noqa: E402
    from internal.search.fulltext import FullTextSearch  # noqa: E402
    from internal.store.sqlite import EngramStore  # noqa: E402
except Exception:  # pragma: no cover
    server = None
    FullTextSearch = None
    EngramStore = None


@unittest.skipIf(
    TestClient is None or server is None,
    "fastapi runtime/test dependencies not available",
)
class TestMemoryAPI(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        store = EngramStore(db_path=Path(self.tmpdir.name) / "engram-api-test.db")
        server.store = store
        server.search_engine = FullTextSearch(store)
        self.client = TestClient(server.app)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_create_valid_memory(self):
        response = self.client.post(
            "/memory",
            json={"type": "decision", "content": "usar dispatcher", "tags": ["rpa"]},
        )
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertIn("id", body)

    def test_create_invalid_payload(self):
        response = self.client.post("/memory", json={"type": "decision"})
        self.assertEqual(response.status_code, 422)

    def test_search_no_results_returns_empty_list(self):
        response = self.client.get("/memory/search", params={"q": "sin-match"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_get_and_delete_not_found(self):
        unknown = "00000000-0000-0000-0000-000000000000"

        get_response = self.client.get(f"/memory/{unknown}")
        self.assertEqual(get_response.status_code, 404)

        delete_response = self.client.delete(f"/memory/{unknown}")
        self.assertEqual(delete_response.status_code, 404)

    def test_search_by_query_text(self):
        self.client.post(
            "/memory",
            json={
                "type": "decision",
                "content": "usar colas transaccionales",
                "tags": [],
            },
        )
        response = self.client.get("/memory/search", params={"q": "colas"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

    def test_get_and_delete_existing_memory(self):
        create_response = self.client.post(
            "/memory",
            json={"type": "reference", "content": "repo principal", "tags": []},
        )
        memory_id = create_response.json()["id"]

        get_response = self.client.get(f"/memory/{memory_id}")
        self.assertEqual(get_response.status_code, 200)

        delete_response = self.client.delete(f"/memory/{memory_id}")
        self.assertEqual(delete_response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
