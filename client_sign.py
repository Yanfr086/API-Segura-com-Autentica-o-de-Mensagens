import requests
import base64
import json  # Usar json para garantir que a string esteja corretamente formatada
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes, serialization

# Carregar chave privada
with open("private_key.pem", "rb") as f:
    private_key = serialization.load_pem_private_key(f.read(), password=None)

# Criar o payload (exemplo de pedido)
payload = {"item": "book", "quantity": 1}

# Converter o payload para string JSON de forma consistente
payload_json = json.dumps(payload, separators=(',', ':'))

# Gerar o hash SHA-256 do payload
payload_hash = hashes.Hash(hashes.SHA256())
payload_hash.update(payload_json.encode('utf-8'))
payload_digest = payload_hash.finalize()

# Assinar o hash do payload (não o payload diretamente)
signature = private_key.sign(
    payload_digest,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

# Converter a assinatura para base64
signature_b64 = base64.b64encode(signature).decode()

# Exibir a assinatura em Base64
print("Signature (base64):", signature_b64)

# Cabeçalhos da requisição
headers = {
    "X-Client-Id": "client123",
    "X-Signature": signature_b64,
    "Content-Type": "application/json"
}

# Enviar a requisição
resp = requests.post("http://localhost:5000/orders", data=payload_json, headers=headers)

# Exibir resposta
print("Status Code:", resp.status_code)
print("Response Text:", resp.text)

