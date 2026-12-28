import unittest

from server import app, PAIR_CODE


class ServerApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_pairing_and_remote_write_boundary(self):
        remote = {"REMOTE_ADDR": "192.0.2.1"}
        for path in ["/get", "/history", "/static/uploads/item.png"]:
            self.assertEqual(self.client.get(path).status_code, 403)
        self.assertEqual(self.client.post("/pair", data={"code": "wrong"}).status_code, 403)
        self.assertEqual(self.client.post("/pair", data={"code": PAIR_CODE}).status_code, 302)
        self.assertEqual(self.client.get("/get").headers["Cache-Control"], "no-store")
        self.assertEqual(self.client.post("/save", json={"text": "x"}, environ_overrides=remote).status_code, 403)

    def test_reject_non_text(self):
        self.assertEqual(self.client.post("/save", json={"text": []}).status_code, 400)

    def test_save_and_get(self):
        response = self.client.post("/save", json={"text": "production test"})
        self.assertEqual(response.status_code, 200)
        self.client.post("/pair", data={"code": PAIR_CODE})
        payload = self.client.get("/get").get_json()
        self.assertEqual(payload["text"], "production test")

    def test_rejects_invalid_json(self):
        response = self.client.post(
            "/save",
            data="not-json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_rejects_oversized_text(self):
        response = self.client.post("/save", json={"text": "x" * 10001})
        self.assertEqual(response.status_code, 413)


if __name__ == "__main__":
    unittest.main()
