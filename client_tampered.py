import json
import base64
import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

# 1) Carrega chave privada
with open("private_key.pem", "rb") as f:
    private_key = serialization.load_pem_private_key(f.read(), password=None)

CLIENT_ID = "client123"
URL = "http://localhost:5000/orders"

# 2) Define payload original e tampered
original = {"item": "book", "quantity": 1}
tampered = {"item": "book", "quantity": 2}

# 3) Serializa e assina APENAS o original
orig_bytes = json.dumps(original, separators=(",", ":")).encode("utf-8")
signature = private_key.sign(
    orig_bytes,
    padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
    hashes.SHA256()
)
b64_sig = base64.b64encode(signature).decode()

# 4) Envia o tampered com assinatura do original
resp = requests.post(
    URL,
    json=tampered,  # <-- payload adulterado
    headers={
        "X-Client-Id": CLIENT_ID,
        "X-Signature": b64_sig
    }
)

print("Status:", resp.status_code)
print("Body:  ", resp.text)
