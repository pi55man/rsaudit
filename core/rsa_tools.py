from math import gcd
from secrets import randbits
from .ecm import is_probable_prime


def parse_integer(value):
    value = value.strip().replace("_", "")
    if not value:
        raise ValueError("Enter an RSA modulus.")
    try:
        if value.lower().startswith("0x"):
            return int(value, 16)
        return int(value, 10)
    except ValueError as exc:
        raise ValueError("Use a decimal integer or a 0x-prefixed hexadecimal integer.") from exc


def validate_rsa_public_parameters(n, e):
    if n <= 3:
        return {"valid": False, "message": "The modulus must be greater than 3."}
    if n % 2 == 0:
        return {"valid": True, "message": "Even modulus supplied; it has an immediate factor of 2."}
    if e < 3 or e % 2 == 0:
        return {"valid": False, "message": "The public exponent must be an odd integer of at least 3."}
    if e >= n:
        return {"valid": False, "message": "The public exponent must be smaller than the modulus."}
    return {"valid": True, "message": "RSA public parameters accepted."}


def random_prime(bits):
    if bits < 2:
        raise ValueError("Prime size must be at least 2 bits.")
    while True:
        candidate = randbits(bits) | (1 << (bits - 1)) | 1
        if is_probable_prime(candidate):
            return candidate


def generate_weak_rsa_key(p_bits=24, q_bits=32, e=65537):
    """Generate deliberately small synthetic RSA factors for ECM experiments."""
    while True:
        p = random_prime(p_bits)
        q = random_prime(q_bits)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if gcd(e, phi) == 1:
            return p * q, e, p, q
