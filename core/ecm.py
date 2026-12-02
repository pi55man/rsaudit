"""Lenstra ECM Stage 1 using Montgomery x/z coordinates.

This is an educational/research implementation. ECM is probabilistic. A failed
run does not establish that an RSA modulus is secure or unfactorable.
"""
from math import gcd
from secrets import randbelow
from time import perf_counter


SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def primes_up_to(limit):
    if limit < 2:
        return []
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    p = 2
    while p * p <= limit:
        if sieve[p]:
            start = p * p
            sieve[start:limit + 1:p] = b"\x00" * (((limit - start) // p) + 1)
        p += 1
    return [i for i, flag in enumerate(sieve) if flag]


def is_probable_prime(n, rounds=16):
    """Miller-Rabin probable-prime test; suitable for screening, not proof."""
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    bases = list(SMALL_PRIMES)
    for _ in range(max(0, rounds - len(bases))):
        bases.append(2 + randbelow(n - 3))
    for a in bases[:rounds]:
        a %= n
        if a in (0, 1):
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def point_double(x, z, a24, n):
    plus = (x + z) % n
    minus = (x - z) % n
    aa = plus * plus % n
    bb = minus * minus % n
    delta = (aa - bb) % n
    x2 = aa * bb % n
    z2 = delta * (bb + a24 * delta) % n
    return x2, z2


def point_add(x1, z1, x2, z2, xd, zd, n):
    a = (x1 - z1) * (x2 + z2) % n
    b = (x1 + z1) * (x2 - z2) % n
    c = (a + b) % n
    d = (a - b) % n
    return zd * c * c % n, xd * d * d % n


def ladder(k, x, z, a24, n):
    """Montgomery differential-addition ladder, returning [k]P."""
    if k < 1:
        raise ValueError("Scalar must be positive.")
    if k == 1:
        return x, z
    x0, z0 = x, z
    x1, z1 = point_double(x, z, a24, n)
    for bit in bin(k)[3:]:
        if bit == "1":
            x0, z0 = point_add(x0, z0, x1, z1, x, z, n)
            x1, z1 = point_double(x1, z1, a24, n)
        else:
            x1, z1 = point_add(x0, z0, x1, z1, x, z, n)
            x0, z0 = point_double(x0, z0, a24, n)
    return x0, z0


def make_curve(n):
    """Suyama parametrisation. Returns (a24, x, z), or a discovered factor."""
    sigma = 6 + randbelow(max(1, n - 6))
    u = (sigma * sigma - 5) % n
    v = (4 * sigma) % n
    x = pow(u, 3, n)
    z = pow(v, 3, n)
    top = pow(v - u, 3, n) * (3 * u + v) % n
    bottom = 16 * x * v % n
    g = gcd(bottom, n)
    if 1 < g < n:
        return g
    if g != 1:
        return None
    try:
        a24 = top * pow(bottom, -1, n) % n
    except ValueError:
        return None
    return a24, x, z


def ecm_stage1(n, b1, primes=None):
    """Try one random curve with stage-1 smoothness bound B1."""
    curve = make_curve(n)
    if isinstance(curve, int):
        return curve
    if curve is None:
        return None
    a24, x, z = curve
    if primes is None:
        primes = primes_up_to(b1)
    for prime in primes:
        if prime > b1:
            break
        power = prime
        while power * prime <= b1:
            power *= prime
        x, z = ladder(power, x, z, a24, n)
    factor = gcd(z, n)
    return factor if 1 < factor < n else None


def factor_integer(n, b1=2000, max_curves=30):
    """Small-factor trial division followed by ECM Stage 1.

    Returns a result dictionary. None means no factor was found within the
    supplied work limits, not that n is prime.
    """
    started = perf_counter()
    if n < 2:
        raise ValueError("Modulus must be an integer greater than 1.")
    if n % 2 == 0:
        return _result(2, 0, started, "trial division")
    if is_probable_prime(n):
        return _result(None, 0, started, "probable prime screening")

    for p in primes_up_to(1000):
        if p * p > n:
            return _result(None, 0, started, "trial division")
        if n % p == 0:
            return _result(p, 0, started, "trial division")

    primes = primes_up_to(b1)
    for curve_no in range(1, max_curves + 1):
        factor = ecm_stage1(n, b1, primes)
        if factor is not None and 1 < factor < n:
            return _result(factor, curve_no, started, "ECM Stage 1")
    return _result(None, max_curves, started, "ECM Stage 1")


def _result(factor, curves, started, method):
    return {
        "factor": factor,
        "curves": curves,
        "elapsed_seconds": perf_counter() - started,
        "method": method,
    }
