import json
import os
import time

from sha256_manual.sha256 import sha256_hex
from blockchain_app.merkle import merkle_root_synthetic
from blockchain_app.signatures import sign
from blockchain_app.tx_utxo import build_utxo, make_special_tx


def header_text(blk):
    return (
        str(blk["index"])
        + "|"
        + str(blk["timestamp"])
        + "|"
        + str(blk["prev_hash"])
        + "|"
        + str(blk["merkle_root"])
        + "|"
        + str(blk["validator"])
    )


def block_hash(blk):
    return sha256_hex(header_text(blk))


def save_chain(path, state):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def load_chain(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def init_chain(path, validator_addr, stake=50):
    gen_tx = make_special_tx("genesis", validator_addr, stake, locked=True, note="genesis")
    root = merkle_root_synthetic([json.dumps(gen_tx, sort_keys=True)])
    blk = {
        "index": 0,
        "timestamp": time.time(),
        "prev_hash": "",
        "merkle_root": root,
        "validator": validator_addr,
        "signature": None,
        "transactions": [gen_tx],
        "hash": "",
    }
    blk["hash"] = block_hash(blk)
    state = {"chain": [blk], "pending": []}
    save_chain(path, state)
    return state


def select_validator(prev_hash, block_num, utxo):
    stakes = {}
    for out in utxo.values():
        if out["locked"] and out["amount"] > 0:
            addr = out["address"]
            if addr not in stakes:
                stakes[addr] = 0
            stakes[addr] += out["amount"]

    total = sum(stakes.values())
    if total <= 0:
        raise ValueError("No locked stake")

    seed = int(sha256_hex(str(prev_hash) + str(block_num)), 16)
    ticket = seed % total

    running = 0
    for addr in sorted(stakes.keys()):
        running += stakes[addr]
        if running > ticket:
            return addr
    return sorted(stakes.keys())[-1]


def create_block(path, wallet):
    state = load_chain(path)
    chain = state["chain"]
    prev = chain[-1]
    utxo = build_utxo(chain)

    idx = prev["index"] + 1
    chosen = select_validator(prev["hash"], idx, utxo)

    val_acc = None
    for acc in wallet["accounts"].values():
        if acc["address"] == chosen:
            val_acc = acc
            break

    if val_acc is None:
        return False, f"Turn of {chosen[:8]}..., key not in this wallet"

    reward_tx = make_special_tx("reward", chosen, 10, locked=False, note="reward")
    txs = [reward_tx] + list(state["pending"])
    tx_strings = [json.dumps(t, sort_keys=True) for t in txs]
    root = merkle_root_synthetic(tx_strings)

    blk = {
        "index": idx,
        "timestamp": time.time(),
        "prev_hash": prev["hash"],
        "merkle_root": root,
        "validator": chosen,
        "signature": None,
        "transactions": txs,
        "hash": "",
    }
    blk["hash"] = block_hash(blk)
    blk["signature"] = sign(blk["hash"], tuple(val_acc["private_key"]))

    chain.append(blk)
    state["pending"] = []
    save_chain(path, state)
    return True, blk


def run_experiment(blocks_count=100):
    stakes = {"Victor": 50, "Alice": 30, "Bob": 20}
    utxo = {}
    for name, amt in stakes.items():
        utxo[("exp_" + name, 0)] = {"address": name, "amount": amt, "locked": True}

    prev_hash = "genesis"
    wins = {"Victor": 0, "Alice": 0, "Bob": 0}
    for i in range(1, blocks_count + 1):
        winner = select_validator(prev_hash, i, utxo)
        wins[winner] += 1
        prev_hash = sha256_hex(f"{prev_hash}{i}{winner}")

    report = {}
    for name in stakes:
        report[name] = (stakes[name] / 100.0, wins[name] / blocks_count, wins[name])
    return report