import json
import os
import time

from sha256_manual.sha256 import sha256_hex
from blockchain_app.merkle import merkle_root_synthetic

def header_hash_suggested(index, ts, prev_hash, root, miner, nonce): #suggested
    payload = f"{index}|{ts}|{prev_hash}|{root}|{miner}|{nonce}" #suggested
    return sha256_hex(payload) #suggested

def make_genesis_block(miner, text="Genesis block"):
    ts = time.time()
    records = [text]
    root = merkle_root_synthetic(records)
    block_hash = header_hash_suggested(0, ts, "", root, miner, 0)
    return {
        "index": 0,
        "timestamp": ts,
        "prev_hash": "",
        "merkle_root": root,
        "miner": miner,
        "nonce": 0,
        "hash": block_hash,
        "records": records,
    }

def save_chain(path, state):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
def load_chain(path, miner):
    if not os.path.exists(path):
        state = {"chain": [make_genesis_block(miner)], "pending": []}
        save_chain(path, state)
        return state
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)