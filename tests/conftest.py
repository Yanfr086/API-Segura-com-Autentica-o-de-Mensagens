import pytest
from app import app, db

@pytest.fixture(scope='module')
def new_client():
    with app.test_client() as client:
        yield client

@pytest.fixture(scope='module')
def init_db():
    # Cria o banco de dados
    db.create_all()
    yield db
    db.drop_all()

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # Banco de dados em memória para testes
    with app.app_context():
        db.create_all()  # Cria as tabelas no banco de dados em memória
        yield app.test_client()  # Retorna o cliente de teste para interação com a API
        db.drop_all()  # Após o teste, limpa o banco de dados
