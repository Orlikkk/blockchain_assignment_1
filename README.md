# Assignment 1: Bitcoin-style mining

Warning: Learning project only. Not audited. Never use for real data or real money.
Machine-generated files: none.

## Structure
- sha256_manual/sha256.py: manual SHA-256 implementation without crypto libraries.
- blockchain_app/merkle.py: Merkle tree and proof.
- blockchain_app/block_store.py: block structure, genesis block, shared chain.json read/write.
- blockchain_app/miner.py: Proof of Work (leading 00).
- blockchain_app/verifier.py: chain verification from genesis.
- blockchain_app/cli.py: console client for multiple miners.
- tests/test_blockchain.py: unit tests.

## Run
python -m blockchain_app.cli Miner1 chain.json