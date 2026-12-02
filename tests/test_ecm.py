import unittest
from core.ecm import is_probable_prime, primes_up_to, factor_integer
from core.rsa_tools import generate_weak_rsa_key, parse_integer


class ECMTests(unittest.TestCase):
    def test_primes_up_to(self):
        self.assertEqual(primes_up_to(12), [2, 3, 5, 7, 11])

    def test_probable_primes(self):
        self.assertTrue(is_probable_prime(101))
        self.assertFalse(is_probable_prime(221))

    def test_small_factor(self):
        result = factor_integer(101 * 103, b1=500, max_curves=20)
        self.assertIn(result["factor"], (101, 103))

    def test_parse_hex(self):
        self.assertEqual(parse_integer("0xFF"), 255)

    def test_generated_key(self):
        n, e, p, q = generate_weak_rsa_key(12, 14)
        self.assertEqual(n, p * q)
        self.assertEqual(e, 65537)


if __name__ == "__main__":
    unittest.main()
