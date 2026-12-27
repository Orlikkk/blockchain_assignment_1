import time

from sha256_manual.sha256 import sha256_hex
from blockchain_app.signatures import sign, verify


def tx_payload(tx):
    inputs_data = []
    for inp in tx["inputs"]:
        inputs_data.append([inp["tx_id"], inp["output_index"]])

    outputs_data = []
    for out in tx["outputs"]:
        outputs_data.append([out["address"], out["amount"], bool(out.get("locked", False))])

    return (
        str(tx["type"])
        + "|"
        + str(inputs_data)
        + "|"
        + str(outputs_data)
        + "|"
        + str(tx.get("note", ""))
        + "|"
        + str(tx["timestamp"])
    )


def get_tx_id(tx):
    return sha256_hex(tx_payload(tx))


def make_special_tx(tx_type, address, amount, locked=False, note=""):
    tx = {
        "type": tx_type,
        "inputs": [],
        "outputs": [{"address": address, "amount": amount, "locked": locked}],
        "note": note,
        "timestamp": time.time(),
    }
    tx["id"] = get_tx_id(tx)
    return tx


def build_utxo(chain):
    utxo = {}
    for blk in chain:
        for tx in blk["transactions"]:
            for inp in tx["inputs"]:
                key = (inp["tx_id"], inp["output_index"])
                if key in utxo:
                    del utxo[key]
            for idx, out in enumerate(tx["outputs"]):
                utxo[(tx["id"], idx)] = {
                    "address": out["address"],
                    "amount": out["amount"],
                    "locked": bool(out.get("locked", False)),
                }
    return utxo


def get_balances(utxo, address):
    avail = 0
    locked = 0
    for out in utxo.values():
        if out["address"] == address:
            if out["locked"]:
                locked += out["amount"]
            else:
                avail += out["amount"]
    return avail, locked


def count_locked(utxo):
    total = 0
    for out in utxo.values():
        if out["locked"]:
            total += out["amount"]
    return total


def validate_tx(tx, utxo, pending_txs, sender_acc=None):
    tx_type = tx["type"]

    # 5. сумма должна быть целым положительным числом
    for out in tx["outputs"]:
        amt = out["amount"]
        if type(amt) is not int or amt <= 0:
            return False, "Amount must be a positive integer"

    if tx_type in ("genesis", "faucet", "reward"):
        return True, "OK"

    if len(tx["inputs"]) == 0:
        return False, "Missing inputs"

    used_now = set()
    used_pending = set()
    for ptx in pending_txs:
        for pinp in ptx["inputs"]:
            used_pending.add((pinp["tx_id"], pinp["output_index"]))

    in_sum = 0
    sender_addr = sender_acc["address"] if sender_acc else None
    pub = tuple(sender_acc["public_key"]) if sender_acc else None

    for inp in tx["inputs"]:
        ref = (inp["tx_id"], inp["output_index"])
        # 1. выход не найден или уже потрачен
        if ref not in utxo:
            return False, "Input does not exist or already spent"
        # 2. двойная трата
        if ref in used_now or ref in used_pending:
            return False, "Double spend"
        used_now.add(ref)

        prev_out = utxo[ref]
        # 3. чужой выход
        if sender_addr and prev_out["address"] != sender_addr:
            return False, "Input does not belong to sender"
        # 7. залоченные монеты нельзя тратить в transfer / stake
        if tx_type in ("transfer", "stake") and prev_out["locked"]:
            return False, "Locked output cannot be spent"

        in_sum += prev_out["amount"]

        # 4. подпись
        sig = inp.get("signature")
        if pub is None or sig is None or not verify(tx_payload(tx), sig, pub):
            return False, "Wrong signature"

    out_sum = 0
    for out in tx["outputs"]:
        out_sum += out["amount"]

    # 6. баланс входов и выходов
    if in_sum != out_sum:
        return False, "Inputs sum does not match outputs sum"

    # 8. после unstake в системе должны остаться залоченные монеты
    if tx_type == "unstake":
        spent_locked = 0
        for inp in tx["inputs"]:
            ref = (inp["tx_id"], inp["output_index"])
            if utxo[ref]["locked"]:
                spent_locked += utxo[ref]["amount"]

        new_locked = 0
        for out in tx["outputs"]:
            if out.get("locked"):
                new_locked += out["amount"]

        if count_locked(utxo) - spent_locked + new_locked <= 0:
            return False, "Unstake would leave no locked coins"

    return True, "OK"


def build_signed_tx(tx_type, sender_acc, targets, utxo, note=""):
    need = 0
    for t in targets:
        need += t[1]

    inputs = []
    have = 0
    for ref in sorted(utxo.keys()):
        out = utxo[ref]
        if out["address"] == sender_acc["address"] and not out["locked"]:
            inputs.append({"tx_id": ref[0], "output_index": ref[1], "signature": None})
            have += out["amount"]
            if have >= need:
                break

    if have < need:
        return False, "Insufficient available balance"

    outputs = []
    for addr, amt, locked in targets:
        outputs.append({"address": addr, "amount": amt, "locked": locked})

    if have > need:
        outputs.append({"address": sender_acc["address"], "amount": have - need, "locked": False})

    tx = {
        "type": tx_type,
        "inputs": inputs,
        "outputs": outputs,
        "note": note,
        "timestamp": time.time(),
    }
    tx["id"] = get_tx_id(tx)
    sig = sign(tx_payload(tx), tuple(sender_acc["private_key"]))
    for inp in tx["inputs"]:
        inp["signature"] = sig
    return True, tx