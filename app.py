import base64
from flask import Flask, request, jsonify, g
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_migrate import Migrate


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///clients.db'  # Usando SQLite para teste, pode ser migrado para PostgreSQL
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Modelo da tabela de clientes
class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.String(80), unique=True, nullable=False)
    public_key_pem = db.Column(db.Text, nullable=False)
    expiration_date = db.Column(db.DateTime, nullable=False)  # Novo campo para expiração da chave

    def __repr__(self):
        return f'<Client {self.client_id}>'

# Criação do banco de dados com contexto de aplicativo
def create_tables():
    with app.app_context():  # Garantir que o contexto do app esteja disponível
        db.create_all()

# Registro de chave pública
@app.route('/clients/<client_id>/keys', methods=['POST'])
def register_key(client_id):
    data = request.get_json()
    public_key = data.get("public_key")
    expiration_date = data.get("expiration_date")  # Data de expiração passada no JSON

    if not public_key or not expiration_date:
        return jsonify({"message": "Public key and expiration date are required."}), 400

    # Converter a data de expiração para formato datetime
    expiration_date = datetime.strptime(expiration_date, "%Y-%m-%d %H:%M:%S")

    # Verificar se a chave já existe para o cliente ou adicionar nova
    client = Client.query.filter_by(client_id=client_id).first()
    if client:
        client.public_key_pem = public_key
        client.expiration_date = expiration_date
    else:
        client = Client(client_id=client_id, public_key_pem=public_key, expiration_date=expiration_date)
        db.session.add(client)

    db.session.commit()
    return jsonify({"message": f"Public key for client {client_id} registered."}), 201

# Verificação de assinatura e validação da chave pública
@app.before_request
def validate_signature():
    # Ignorar a verificação de assinatura para o endpoint de registro de chave
    if request.endpoint == 'register_key':
        return

    client_id = request.headers.get("X-Client-Id")
    signature = request.headers.get("X-Signature")

    if not client_id or not signature:
        return jsonify({"message": "Missing client ID or signature header."}), 400

    # Verificar se o cliente existe e se a chave pública está válida
    client = Client.query.filter_by(client_id=client_id).first()
    if not client or client.expiration_date < datetime.now():
        return jsonify({"message": "Invalid or expired client public key."}), 401

    # Recuperar a chave pública
    public_key = serialization.load_pem_public_key(client.public_key_pem.encode())

    # Recalcular o hash do payload
    payload_json = request.get_data()
    g.payload_json = payload_json  # Salva o corpo para uso posterior
    print(f"Payload recebido: {payload_json.decode('utf-8')}")  # Verifique o payload no servidor

    sha256_hash = hashes.Hash(hashes.SHA256())
    sha256_hash.update(payload_json)
    payload_hash = sha256_hash.finalize()

    # Verificar a assinatura
    try:
        public_key.verify(
            base64.b64decode(signature),  # Assinatura em Base64 (decodificada)
            payload_hash,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
    except Exception as e:
        print(f"Erro de verificação de assinatura: {str(e)}")  # Log para erro
        return jsonify({"message": f"Invalid signature: {str(e)}"}), 401


# Endpoint de exemplo para realizar operações sensíveis (e.g., pedidos)
@app.route('/orders', methods=['POST'])
def create_order():
    import json
    # Usar o corpo salvo em g.payload_json
    try:
        order_data = json.loads(g.payload_json.decode('utf-8'))
    except Exception:
        order_data = None
    return jsonify({"message": "Order received", "order": order_data}), 200

# Iniciar o servidor e criar as tabelas antes de rodar
import traceback

# Handler global para logar exceções e retornar erro 500 detalhado
@app.errorhandler(Exception)
def handle_exception(e):
    print('--- EXCEPTION TRACEBACK ---')
    traceback.print_exc()
    print('---------------------------')
    return jsonify({"message": "Internal server error", "error": str(e)}), 500

if __name__ == '__main__':
    create_tables()  # Criação das tabelas
    app.run(debug=True)

