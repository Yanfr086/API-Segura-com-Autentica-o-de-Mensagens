# API RESTful Segura com Autenticação de Mensagens

Protótipo funcional contendo:
- `app.py`: servidor Flask com registro de chaves e verificação de assinatura.
- `generate_keys.py`: script para geração de par de chaves RSA.
- `client.py`: exemplo de cliente que registra chave pública e envia requisições assinadas.
- `tests/`: testes pytest para fluxo de registro, assinatura e verificação.
- `requirements.txt`: dependências.

## Como usar

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Gerar chaves
python generate_keys.py

# 3. Iniciar servidor (app.py)
python app.py

# 4. Em outro terminal, executar cliente
python client.py

# 5. Testes automatizados
pytest -q
```
