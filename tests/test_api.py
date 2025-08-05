import pytest
import requests

BASE_URL = "http://localhost:5000"

def test_register_key():
    # Lê a chave pública real do arquivo
    with open("public_key.pem", "r") as f:
        public_key_pem = f.read()
    data = {
        "public_key": public_key_pem,
        "expiration_date": "2025-12-31 23:59:59"
    }
    response = requests.post(f"{BASE_URL}/clients/client123/keys", json=data)
    assert response.status_code == 201
    assert "Public key for client client123 registered." in response.json()['message']

def test_order_with_valid_signature():
    import base64
    import json
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding

    order_payload = {"item": "book", "quantity": 1}
    payload_json = json.dumps(order_payload, separators=(',', ':'))
    # Carregar chave privada
    with open("private_key.pem", "rb") as f:
        private_key = serialization.load_pem_private_key(f.read(), password=None)
    # Gerar hash SHA-256 do payload
    payload_hash = hashes.Hash(hashes.SHA256())
    payload_hash.update(payload_json.encode('utf-8'))
    payload_digest = payload_hash.finalize()
    # Assinar o hash do payload
    signature = private_key.sign(
        payload_digest,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    signature_base64 = base64.b64encode(signature).decode()
    headers = {
        "X-Client-Id": "client123",
        "X-Signature": signature_base64,
        "Content-Type": "application/json"
    }
    response = requests.post(f"{BASE_URL}/orders", data=payload_json, headers=headers)
    assert response.status_code == 200
    assert "Order received" in response.json()['message']

def test_invalid_signature():
    import json
    order_payload = {"item": "book", "quantity": 1}
    payload_json = json.dumps(order_payload, separators=(',', ':'))
    # Use uma assinatura inválida
    signature_base64 = "INVALID_SIGNATURE"
    headers = {
        "X-Client-Id": "client123",
        "X-Signature": signature_base64,
        "Content-Type": "application/json"
    }
    response = requests.post(f"{BASE_URL}/orders", data=payload_json, headers=headers)
    assert response.status_code == 401 or response.status_code == 400
    assert "Invalid signature" in response.text or "Missing client ID or signature header." in response.text

