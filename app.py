from flask import Flask, render_template, request
from core.ecm import factor_integer, is_probable_prime
from core.rsa_tools import generate_weak_rsa_key, parse_integer, validate_rsa_public_parameters
from core.reports import build_report

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/audit")
def audit():
    raw_n = request.form.get("modulus", "").strip()
    raw_e = request.form.get("exponent", "65537").strip()
    try:
        n = parse_integer(raw_n)
        e = parse_integer(raw_e)
        validation = validate_rsa_public_parameters(n, e)
        if not validation["valid"]:
            return render_template("index.html", error=validation["message"], submitted_n=raw_n,
                                   submitted_e=raw_e), 400

        b1 = int(request.form.get("b1", "2000"))
        curves = int(request.form.get("curves", "30"))
        if not 100 <= b1 <= 100000:
            raise ValueError("B1 must be between 100 and 100000.")
        if not 1 <= curves <= 500:
            raise ValueError("Curves must be between 1 and 500.")

        result = factor_integer(n, b1=b1, max_curves=curves)
        report = build_report(n, e, result, b1, curves)
        return render_template("index.html", result=report, submitted_n=raw_n,
                               submitted_e=raw_e, submitted_b1=b1, submitted_curves=curves)
    except (ValueError, TypeError) as exc:
        return render_template("index.html", error=str(exc), submitted_n=raw_n,
                               submitted_e=raw_e), 400


@app.post("/demo")
def demo():
    try:
        p_bits = int(request.form.get("p_bits", "24"))
        q_bits = int(request.form.get("q_bits", "32"))
        if not 8 <= p_bits <= 64 or not 8 <= q_bits <= 64:
            raise ValueError("Demo prime sizes must be between 8 and 64 bits.")
        n, e, p, q = generate_weak_rsa_key(p_bits, q_bits)
        return render_template("index.html", demo={
            "n": n, "e": e, "p_bits": p.bit_length(), "q_bits": q.bit_length(),
            "bits": n.bit_length()
        }, submitted_p_bits=p_bits, submitted_q_bits=q_bits, show_generator=True)
    except ValueError as exc:
        return render_template("index.html", error=str(exc)), 400


@app.get("/health")
def health():
    return {"status": "ok", "application": "RSAudit"}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
