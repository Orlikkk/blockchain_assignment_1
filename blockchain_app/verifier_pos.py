import json

from blockchain_app.merkle import merkle_root_synthetic
from blockchain_app.pos import block_hash, select_validator
from blockchain_app.signatures import verify
from blockchain_app.tx_utxo import validate_tx


def clone_state(state):
    return json.loads(json.dumps(state))


def verify_chain(state, wallet):
    chain = state.get("chain", [])
    if len(chain) == 0:
        return False, "Block 0: empty chain"

    keys = {}
    for acc in wallet.get("accounts", {}).values():
        keys[acc["address"]] = tuple(acc["public_key"])

    utxo = {}
    faucets = set()
    after_genesis = 0

    for i, blk in enumerate(chain):
        if blk["index"] != i:
            return False, f"Block {i}: wrong index"
        if i > 0 and blk["prev_hash"] != chain[i - 1]["hash"]:
            return False, f"Block {i}: wrong previous hash"

        txs = blk["transactions"]
        tx_strings = [json.dumps(t, sort_keys=True) for t in txs]
        if merkle_root_synthetic(tx_strings) != blk["merkle_root"]:
            return False, f"Block {i}: wrong Merkle root"
        if block_hash(blk) != blk["hash"]:
            return False, f"Block {i}: wrong block hash"

        if i == 0:
            if len(txs) != 1 or txs[0]["type"] != "genesis":
                return False, "Block 0: bad genesis"
            out0 = txs[0]["outputs"][0]
            if out0["amount"] != 50 or not out0["locked"]:
                return False, "Block 0: genesis must lock 50"
            utxo[(txs[0]["id"], 0)] = {
                "address": out0["address"],
                "amount": 50,
                "locked": True,
            }
            continue

        after_genesis += 1
        exp_val = select_validator(chain[i - 1]["hash"], i, utxo)
        if blk["validator"] != exp_val:
            return False, f"Block {i}: wrong validator"

        v_pub = keys.get(blk["validator"])
        if v_pub is None or not verify(blk["hash"], blk.get("signature", -1), v_pub):
            return False, f"Block {i}: wrong signature"

        rewards = 0
        new_faucets = set()

        for tx in txs:
            tt = tx["type"]
            if tt == "reward":
                rewards += 1
                if len(tx["outputs"]) != 1 or tx["outputs"][0]["amount"] != 10:
                    return False, f"Block {i}: bad reward"
            elif tt == "faucet":
                addr = tx["outputs"][0]["address"]
                if addr == chain[0]["validator"] or addr in faucets or addr in new_faucets:
                    return False, f"Block {i}: bad faucet"
                if len(tx["outputs"]) != 1 or tx["outputs"][0]["amount"] != 100:
                    return False, f"Block {i}: bad faucet amount"
                new_faucets.add(addr)

            sender_acc = None
            if tt in ("transfer", "stake", "unstake"):
                ref0 = (tx["inputs"][0]["tx_id"], tx["inputs"][0]["output_index"])
                owner = utxo.get(ref0, {}).get("address")
                if owner in keys:
                    sender_acc = {"address": owner, "public_key": list(keys[owner])}

            ok, reason = validate_tx(tx, utxo, [], sender_acc)
            if not ok:
                return False, f"Block {i}: {reason}"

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

        if rewards != 1:
            return False, f"Block {i}: expected 1 reward"

        faucets.update(new_faucets)
        expected_total = 50 + 100 * len(faucets) + 10 * after_genesis
        actual_total = sum(o["amount"] for o in utxo.values())
        if actual_total != expected_total:
            return False, f"Block {i}: total coins mismatch"

    return True, "Blockchain is valid"


def run_attacks(state, wallet):
    results = {}

    s1 = clone_state(state)
    if len(s1["chain"]) > 1 and s1["chain"][1]["transactions"]:
        s1["chain"][1]["transactions"][0]["outputs"][0]["amount"] = 999
    results["changed_amount"] = verify_chain(s1, wallet)

    s2 = clone_state(state)
    if len(s2["chain"]) > 1 and s2["chain"][1]["transactions"]:
        dup = clone_state(s2["chain"][1]["transactions"][0])
        s2["chain"][1]["transactions"].append(dup)
    results["double_spend"] = verify_chain(s2, wallet)

    s3 = clone_state(state)
    if len(s3["chain"]) > 1:
        sig = s3["chain"][1].get("signature")
        s3["chain"][1]["signature"] = (sig if isinstance(sig, int) else 0) + 1
    results["forged_signature"] = verify_chain(s3, wallet)

    s4 = clone_state(state)
    if len(s4["chain"]) > 1:
        s4["chain"][1]["validator"] = "fake_validator"
    results["wrong_validator"] = verify_chain(s4, wallet)

    return results