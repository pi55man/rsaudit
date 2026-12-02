from datetime import datetime, timezone
from .ecm import is_probable_prime


def build_report(n, e, result, b1, max_curves):
    factor = result["factor"]
    bits = n.bit_length()
    findings = []
    if bits < 2048:
        findings.append({
            "level": "high",
            "title": "RSA modulus below 2048 bits",
            "detail": "The modulus is smaller than the commonly recommended minimum for general-purpose RSA."
        })
    else:
        findings.append({
            "level": "info",
            "title": "Modulus length",
            "detail": f"The modulus is {bits} bits. Length alone does not establish key security."
        })
    if e != 65537:
        findings.append({
            "level": "review",
            "title": "Non-standard public exponent",
            "detail": f"The public exponent is {e}. Confirm that this is intentional and supported by the system."
        })
    if factor:
        q = n // factor
        findings.append({
            "level": "critical",
            "title": "Non-trivial factor found",
            "detail": "The modulus was factored within the configured work budget. Treat the corresponding private key as compromised and rotate it."
        })
        factor_bits = [factor.bit_length(), q.bit_length()]
    else:
        factor_bits = None
        findings.append({
            "level": "review",
            "title": "No factor found",
            "detail": "This ECM Stage 1 run did not find a factor. This is not proof that the modulus is secure."
        })

    return {
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "modulus": str(n),
        "exponent": str(e),
        "bits": bits,
        "factor": str(factor) if factor else None,
        "cofactor": str(n // factor) if factor else None,
        "factor_bits": factor_bits,
        "curves": result["curves"],
        "elapsed": round(result["elapsed_seconds"], 4),
        "method": result["method"],
        "b1": b1,
        "max_curves": max_curves,
        "findings": findings,
    }
