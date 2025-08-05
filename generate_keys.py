from cryptography.hazmat.primitives.asymmetric import rsa, serialization

def generate_rsa_keypair():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    pem_private = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption()
    )
    public_key = private_key.public_key()
    pem_public = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return pem_private, pem_public

if __name__ == '__main__':
    priv, pub = generate_rsa_keypair()
    with open('private_key.pem', 'wb') as f:
        f.write(priv)
    with open('public_key.pem', 'wb') as f:
        f.write(pub)
    print("Keys generated: private_key.pem, public_key.pem")
