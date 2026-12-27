import random


def mod_pow(base, exp, mod):
    result = 1
    base = base % mod
    while exp > 0:
        if exp % 2 == 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp //= 2
    return result


def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def mod_inv(a, mod):
    g, x, _ = egcd(a % mod, mod)
    if g != 1:
        raise ValueError("No modular inverse")
    return x % mod


def is_prime(n, rounds=12):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n == p:
            return True
        if n % p == 0:
            return False

    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(rounds):
        a = random.randrange(2, n - 1)
        x = mod_pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        ok = False
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                ok = True
                break
        if not ok:
            return False
    return True


def gen_prime(bits):
    while True:
        cand = random.getrandbits(bits) | (1 << (bits - 1)) | 1
        if is_prime(cand):
            return cand


def generate_keys(bits=512):
    half = bits // 2
    while True:
        p = gen_prime(half)
        q = gen_prime(half)
        if p == q:
            continue
        n = p * q
        if n.bit_length() < bits:
            continue
        phi = (p - 1) * (q - 1)
        e = 65537
        g, _, _ = egcd(e, phi)
        if g == 1:
            d = mod_inv(e, phi)
            return (e, n), (d, n)


def encrypt_int(m, pub_key):
    e, n = pub_key
    if m < 0 or m >= n:
        raise ValueError("Message out of range")
    return mod_pow(m, e, n)


def decrypt_int(c, priv_key):
    d, n = priv_key
    return mod_pow(c, d, n)


def encrypt(message, pub_key):
    e, n = pub_key
    raw = message.encode("utf-8")
    step = max(1, (n.bit_length() - 1) // 8 - 1)
    parts = []
    for i in range(0, len(raw), step):
        m = int.from_bytes(raw[i:i + step], "big")
        parts.append(mod_pow(m, e, n))
    return parts


def decrypt(ciphertext, priv_key):
    d, n = priv_key
    out = bytearray()
    for c in ciphertext:
        m = mod_pow(c, d, n)
        size = max(1, (m.bit_length() + 7) // 8)
        out.extend(m.to_bytes(size, "big"))
    return out.decode("utf-8", errors="replace")