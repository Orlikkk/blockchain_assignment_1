import sys

from blockchain_app.block_store import load_chain, save_chain
from blockchain_app.merkle import merkle_proof, verify_proof
from blockchain_app.miner import mine_block
from blockchain_app.verifier import check_chain_neural


def auto_print_menu(miner, author, filename, blocks_count):  # auto
    print("=== My Blockchain ===")  # auto
    print(f"Miner: {miner}")  # auto
    print("1. Add a record")  # auto
    print("2. Show waiting records")  # auto
    print("3. Mine")  # auto
    print("4. Verify")  # auto
    print(f"author: {author}")  # auto
    print(f"file: {filename}")  # auto
    print("5. Show blocks and block details")  # auto
    print("6. Check a record with a Merkle proof")  # auto
    print("0. Exit")  # auto
    print("interface: automatic")  # auto
    print(f"blocks: {blocks_count}")  # auto


def run_cli(miner, filename="chain.json", author="Arlan Zeinelkumar"):
    while True:
        data = load_chain(filename, miner)
        auto_print_menu(miner, author, filename, len(data["chain"]))
        cmd = input("> ").strip()

        if cmd == "1":
            rec = input("Record: ").strip()
            data = load_chain(filename, miner)
            data["pending"].append(rec)
            save_chain(filename, data)
        elif cmd == "2":
            data = load_chain(filename, miner)
            print("Waiting:", data["pending"])
        elif cmd == "3":
            blk = mine_block(filename, miner)
            print(
                f"Block #{blk['index']} | tx={len(blk['records'])} | "
                f"root={blk['merkle_root']} | nonce={blk['nonce']} | hash={blk['hash']}"
            )
        elif cmd == "4":
            data = load_chain(filename, miner)
            ok, msg = check_chain_neural(data)
            print(msg)
        elif cmd == "5":
            data = load_chain(filename, miner)
            for blk in data["chain"]:
                print(blk)
        elif cmd == "6":
            data = load_chain(filename, miner)
            b_num = int(input("Block index: "))
            r_num = int(input("Record index: "))
            blk = data["chain"][b_num]
            proof = merkle_proof(blk["records"], r_num)
            ok = verify_proof(blk["records"][r_num], proof, blk["merkle_root"])
            print("Proof:", proof, "Valid:", ok)
        elif cmd == "0":
            break


if __name__ == "__main__":
    miner_name = sys.argv[1] if len(sys.argv) > 1 else "Miner1"
    file_name = sys.argv[2] if len(sys.argv) > 2 else "chain.json"
    run_cli(miner_name, file_name)