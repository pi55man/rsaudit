import unittest
from app import app


class FlaskTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"RSAudit", response.data)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

    def test_invalid_modulus(self):
        response = self.client.post("/audit", data={"modulus": "not-a-number", "exponent": "65537"})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
