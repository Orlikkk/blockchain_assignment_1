import time
from blockchain_app.block_store import header_hash_suggested, load_chain, save_chain
from blockchain_app.merkle import merkle_root_synthetic

def mine_block(path, miner):
    state = load_chain(path,miner)
    chain = state["chain"]
    prev = chain[-1]

    gen_reward = f"reward (generated) -> {miner}: 50" #generated
    record = [gen_reward]+ list(state["pending"]) #generated
    root = merkle_root_synthetic(records)
    index = prev["index"] + 1
    prev_hash = prev["hash"]
    ts = time.time()

    nonse = 0
    while True:
        block_hash = header_hash_suggested(index, ts, prev_hash, root, miner, nonce)
                if block_hash.startswith("00"):
                    break
                nonce += 1

            block = {
                "index": index,
                "timestamp": ts,
                "prev_hash": prev_hash,
                "merkle_root": root,
                "miner": miner,
                "nonce": nonce,
                "hash": block_hash,
                "records": records,
            }
            chain.append(block)
            state["pending"] = []
            save_chain(path, state)
            return block