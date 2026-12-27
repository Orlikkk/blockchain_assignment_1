from sha256_manual.sha256 import sha256_hex
from crypto_manual.rsa_manual import encrypt_int, decrypt_int


def _msg_to_num(message, modulus):
    h = int(sha256_hex(message), 16)
    return h % modulus


def sign(message, private_key):
    _, n = private_key
    m = _msg_to_num(message, n)
    return decrypt_int(m, private_key)


def verify(message, signature, public_key):
    _, n = public_key
    if type(signature) is not int or signature < 0 or signature >= n:
        return False
    m = _msg_to_num(message, n)
    try:
        return encrypt_int(signature, public_key) == m
    except ValueError:
        return False