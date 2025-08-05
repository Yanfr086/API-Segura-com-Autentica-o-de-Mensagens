import requests

CLIENT_ID = "client123"
URL = f"http://localhost:5000/clients/{CLIENT_ID}/keys"
with open("public_key.pem", "r") as f:
    pem = f.read()

# Enviar a chave pública com a data de expiração
response = requests.post(
    URL,
    json={
        "public_key": pem,
        "expiration_date": "2025-12-31 23:59:59"
    }
)

# Exibir o status code e conteúdo bruto da resposta para depuração
print("Status Code:", response.status_code)
print("Response Text:", response.text)

