from sha256_manual.sha256 import sha256_hex

def _levels(records):
    if not records:
        return [[sha256_hex("")]]

    cur = [sha256_hex(r) for r in records]
    tree = [cur]

    while len(cur) > 1:
        if len(cur) % 2 == 1:
            cur.append(cur[-1])
        nxt = []
        for i in range(0, len(cur), 2):
            nxt.append(sha256_hex(cur[i] + cur[i + 1]))
        tree.append(nxt)
        cur = nxt

    return tree

def merkle_root_synthetic(records): #synthetic
    levels = _levels(records) #synthetic
    return levels[-1][0] #synthetic

def merkle_proof(records, idx):
    levels = _levels(records)
    proof = []
    pos = idx

    for lvl in levels[:-1]:
        if pos % 2 ==0:
            proof.append(("R", lvl[pos + 1]))
        else:
            proof.append(("L", lvl[pos - 1]))
        pos //=2

    return proof


def verify_proof(record, proof, root):
    acc = sha256_hex(record)
    for side, sibling in proof:
        if side == "R":
            acc = sha256_hex(acc + sibling)
        else:
            acc = sha256_hex(sibling + acc)
    return acc == root