# RSAudit

RSAudit is a local Flask research application for RSA modulus assessment using small-prime trial division and Lenstra's Elliptic Curve Method (ECM), Stage 1.

## Features

- Accepts an RSA modulus `n` and public exponent `e` in decimal or `0x` hexadecimal form.
- Runs small-prime trial division followed by ECM Stage 1.
- Uses Montgomery x/z point arithmetic and Suyama curve parametrization.
- Generates deliberately weak synthetic RSA keys for experiments.
- Reports modulus size, exponent, factorization result, curve count and elapsed time.
- Exports a JSON audit report.
- Runs locally and makes no outbound network requests.

## Requirements

- Python 3.10 or newer
- Flask 3.x

## Install

```bash
cd RSAudit
python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Use

1. Enter the RSA modulus `n` and public exponent `e`.
2. Set the ECM Stage 1 bound `B1` and maximum number of curves.
3. Select **Run audit**.
4. Read the findings or download the JSON report.
5. For a known-answer experiment, generate a synthetic key and submit its modulus to the audit form.

The synthetic generator is deliberately limited to small prime sizes. It is for algorithm experiments only and must not be used to create production RSA keys.

## ECM implementation notes

For each curve, the implementation:

1. Constructs a Montgomery curve using Suyama parametrization.
2. Represents points in projective x/z coordinates.
3. Applies the prime-power scalar for each prime `l <= B1`.
4. Computes `gcd(Z, n)` to test for a non-trivial factor.

The implementation currently includes **ECM Stage 1 only**. Stage 2 is not implemented. Therefore, a run that finds no factor is inconclusive. It does not prove the modulus is secure, nor does it prove that the input is prime.

The Miller-Rabin routine is a probable-prime screen, not a primality certificate.

## Important deployment note

This application is intended for offline research and authorized cryptographic assessment. Do not expose the Flask development server to a network. Do not treat a failed ECM run as a security certification. For production key-management audits, retain authorization records and follow the applicable operational change-control process.

## Tests

```bash
python -m unittest discover -s tests -v
```
