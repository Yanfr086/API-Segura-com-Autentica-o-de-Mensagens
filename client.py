import hashlib
import base64
import json
import requests
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

CLIENT_ID = "client123"
URL = f"http://localhost:5000/orders"

# Carregar chave privada
with open("private_key.pem", "rb") as f:
    private_key = serialization.load_pem_private_key(f.read(), password=None)

# Criar o payload (exemplo de pedido)
order_payload = {
    "item": "book",
    "quantity": 1
}

# Converter o payload para string JSON
payload_json = json.dumps(order_payload, separators=(',', ':'))  # Garantir que não há espaços extras

# Gerar o hash SHA-256 do payload
sha256_hash = hashlib.sha256(payload_json.encode('utf-8')).digest()

# Assinar o hash do payload
signature = private_key.sign(
    sha256_hash,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

# Codificar a assinatura em Base64
signature_base64 = base64.b64encode(signature).decode('utf-8')

# Log para depuração
print(f"Payload JSON: {payload_json}")
print(f"Assinatura em Base64: {signature_base64}")

# Enviar o payload com a assinatura
response = requests.post(
    URL,
    json=order_payload,
    headers={
        "X-Client-Id": CLIENT_ID,
        "X-Signature": signature_base64
    }
)

print(response.status_code, response.json())

