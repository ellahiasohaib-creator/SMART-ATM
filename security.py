import hashlib
import hmac
import os

ITERATIONS = 100_000


def hacher(secret):
    sel = os.urandom(16)
    empreinte = hashlib.pbkdf2_hmac(
        "sha256", secret.encode("utf-8"), sel, ITERATIONS
    )
    return sel.hex() + "$" + empreinte.hex()


def verifier(secret, stocke):
    try:
        sel_hex, empreinte_hex = stocke.split("$")
        sel = bytes.fromhex(sel_hex)
        attendue = bytes.fromhex(empreinte_hex)
    except ValueError:
        return False

    calculee = hashlib.pbkdf2_hmac(
        "sha256", secret.encode("utf-8"), sel, ITERATIONS
    )
    return hmac.compare_digest(calculee, attendue)