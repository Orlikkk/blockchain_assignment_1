import json
import os
import time

from sha256_manual.sha256 import sha256_hex
from crypto_manual.rsa_manual import generate_keys


def load_wallet(path="wallet.json"):
    if not os.path.exists(path):
        return {"accounts": {}}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_wallet(wallet, path="wallet.json"):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(wallet, f, indent=2, ensure_ascii=False)


def make_addr(pub_key):
    e, n = pub_key
    return sha256_hex(f"{e}:{n}")


def short_addr(addr):
    if len(addr) <= 10:
        return addr
    return addr[:4] + "..." + addr[-4:]


def create_account(name, wallet_path="wallet.json", bits=512):
    wallet = load_wallet(wallet_path)
    if name in wallet["accounts"]:
        return wallet["accounts"][name]

    pub, priv = generate_keys(bits)
    addr = make_addr(pub)
    acc = {
        "name": name,
        "address": addr,
        "public_key": [pub[0], pub[1]],
        "private_key": [priv[0], priv[1]],
        "created_at": time.time(),
    }
    wallet["accounts"][name] = acc
    save_wallet(wallet, wallet_path)
    return acc