import os
import sys
import time

from blockchain_app.pos import create_block, init_chain, load_chain, run_experiment, save_chain
from blockchain_app.signatures import sign
from blockchain_app.tx_utxo import (
    build_signed_tx,
    build_utxo,
    get_balances,
    get_tx_id as tx_id,
    make_special_tx,
    tx_payload,
    validate_tx,
)
from blockchain_app.verifier_pos import run_attacks, verify_chain
from blockchain_app.wallet import create_account, load_wallet


def _short_address(addr):
    if not addr:
        return ""
    return f"{addr[:8]}...{addr[-6:]}" if len(addr) > 16 else addr


def print_menu(chain_file, wallet_file, count):
    print("\n=== Blockchain Explorer ===")
    print(f"File: {chain_file} | Wallet: {wallet_file} | Blocks: {count}")
    print("1. Init chain with Victor (50 locked)")
    print("2. Create account (+100 faucet)")
    print("3. Show accounts and balances")
    print("4. Show transactions of one account")
    print("5. Send coins")
    print("6. Stake / Unstake")
    print("7. Create block")
    print("8. Show block details")
    print("9. Search transaction by ID")
    print("10. Verify and test 4 attacks")
    print("11. Run 100-block stake experiment")
    print("0. Exit")
    print("View: own work")


def run_cli(chain_file="chain_pos.json", wallet_file="wallet.json"):
    while True:
        wallet = load_wallet(wallet_file)
        state = load_chain(chain_file) if os.path.exists(chain_file) else {"chain": [], "pending": []}
        print_menu(chain_file, wallet_file, len(state["chain"]))
        cmd = input("> ").strip()

        if cmd == "1":
            acc = create_account("Victor", wallet_file)
            init_chain(chain_file, acc["address"], 50)
            print(f"Initialized Victor ({_short_address(acc['address'])}) locked=50")
        elif cmd == "2":
            name = input("Name: ").strip()
            acc = create_account(name, wallet_file)
            state = load_chain(chain_file)
            state["pending"].append(make_special_tx("faucet", acc["address"], 100, False, "faucet"))
            save_chain(chain_file, state)
            print(f"Created {name} ({_short_address(acc['address'])})")
        elif cmd == "3":
            state = load_chain(chain_file)
            utxo = build_utxo(state["chain"])
            for name, acc in wallet["accounts"].items():
                av, lk = get_balances(utxo, acc["address"])
                print(f"Account: {name} ({_short_address(acc['address'])}) | Available: {av} | Locked: {lk}")
        elif cmd == "4":
            name = input("Account name: ").strip()
            acc = wallet["accounts"].get(name)
            if not acc:
                print("Account not found")
                continue
            addr = acc["address"]
            state = load_chain(chain_file)
            found = False
            for blk in state["chain"]:
                for tx in blk["transactions"]:
                    touches = any(o["address"] == addr for o in tx["outputs"])
                    if touches:
                        print(f"Block {blk['index']} | {tx['type']} | id={tx['id'][:12]}... | outputs={tx['outputs']}")
                        found = True
            for tx in state["pending"]:
                if any(o["address"] == addr for o in tx["outputs"]):
                    print(f"Pending | {tx['type']} | id={tx['id'][:12]}... | outputs={tx['outputs']}")
                    found = True
            if not found:
                print("No transactions for this account")
        elif cmd == "5":
            s_name = input("From: ").strip()
            r_name = input("To: ").strip()
            amt = int(input("Amount: ").strip())
            note = input("Note: ").strip()
            state = load_chain(chain_file)
            utxo = build_utxo(state["chain"])
            s_acc = wallet["accounts"].get(s_name)
            r_acc = wallet["accounts"].get(r_name)
            if not s_acc or not r_acc:
                print("Rejected: unknown account")
                continue
            ok, tx = build_signed_tx("transfer", s_acc, [(r_acc["address"], amt, False)], utxo, note)
            if not ok:
                print("Rejected:", tx)
                continue
            ok2, reason = validate_tx(tx, utxo, state["pending"], s_acc)
            if not ok2:
                print("Rejected:", reason)
                continue
            state["pending"].append(tx)
            save_chain(chain_file, state)
            print("Added to pending")
        elif cmd == "6":
            mode = input("stake or unstake: ").strip().lower()
            name = input("Account: ").strip()
            amt = int(input("Amount: ").strip())
            state = load_chain(chain_file)
            utxo = build_utxo(state["chain"])
            acc = wallet["accounts"].get(name)
            if not acc:
                print("Rejected: unknown account")
                continue
            if mode == "stake":
                ok, tx = build_signed_tx("stake", acc, [(acc["address"], amt, True)], utxo, "stake")
            else:
                inputs = []
                have = 0
                for ref in sorted(utxo.keys()):
                    out = utxo[ref]
                    if out["address"] == acc["address"] and out["locked"]:
                        inputs.append({"tx_id": ref[0], "output_index": ref[1], "signature": None})
                        have += out["amount"]
                        if have >= amt:
                            break
                if have < amt:
                    print("Rejected: not enough locked coins")
                    continue
                outputs = [{"address": acc["address"], "amount": amt, "locked": False}]
                if have > amt:
                    outputs.append({"address": acc["address"], "amount": have - amt, "locked": True})
                tx = {"type": "unstake", "inputs": inputs, "outputs": outputs, "note": "unstake", "timestamp": time.time()}
                tx["id"] = tx_id(tx)
                sig = sign(tx_payload(tx), tuple(acc["private_key"]))
                for inp in tx["inputs"]:
                    inp["signature"] = sig
                ok = True
            if not ok:
                print("Rejected:", tx)
                continue
            ok2, reason = validate_tx(tx, utxo, state["pending"], acc)
            if not ok2:
                print("Rejected:", reason)
                continue
            state["pending"].append(tx)
            save_chain(chain_file, state)
            print(f"{mode} added to pending")
        elif cmd == "7":
            ok, res = create_block(chain_file, wallet)
            if not ok:
                print(res)
            else:
                print(f"Block #{res['index']} by {_short_address(res['validator'])} | hash={res['hash'][:16]}...")
        elif cmd == "8":
            idx = int(input("Block index: ").strip())
            state = load_chain(chain_file)
            blk = state["chain"][idx]
            print(f"Index: {blk['index']} | Time: {blk['timestamp']} | Validator: {_short_address(blk['validator'])}")
            print(f"Hash: {blk['hash']} | Prev: {blk['prev_hash']} | Merkle: {blk['merkle_root']}")
            print(f"Transactions ({len(blk['transactions'])}): {blk['transactions']}")
        elif cmd == "9":
            tid = input("Tx ID: ").strip()
            state = load_chain(chain_file)
            found = False
            for blk in state["chain"]:
                for tx in blk["transactions"]:
                    if tx["id"] == tid:
                        print("Status: confirmed | Block:", blk["index"], "| inputs:", tx["inputs"], "| outputs:", tx["outputs"])
                        found = True
            for tx in state["pending"]:
                if tx["id"] == tid:
                    print("Status: waiting | inputs:", tx["inputs"], "| outputs:", tx["outputs"])
                    found = True
            if not found:
                print("Not found")
        elif cmd == "10":
            state = load_chain(chain_file)
            print("Verify:", verify_chain(state, wallet))
            for k, v in run_attacks(state, wallet).items():
                print(k, "->", v)
        elif cmd == "11":
            for k, v in run_experiment(100).items():
                print(k, "stake_share=", v[0], "block_share=", v[1], "blocks=", v[2])
        elif cmd == "0":
            break


if __name__ == "__main__":
    c_file = sys.argv[1] if len(sys.argv) > 1 else "chain_pos.json"
    w_file = sys.argv[2] if len(sys.argv) > 2 else "wallet.json"
    run_cli(c_file, w_file)