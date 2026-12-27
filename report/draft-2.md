# Assignment 2 Report — Proof of Stake, Manual RSA & UTXO

## 1. Overview
Branch `assignment-2` extends Assignment 1 (`sha256_manual/sha256.py`, `blockchain_app/merkle.py`) with a Proof-of-Stake prototype using `chain_pos.json` and `wallet.json`:
- `crypto_manual/rsa_manual.py` — manual RSA key generation, encryption, and decryption.
- `blockchain_app/signatures.py` — SHA-256 + RSA signing and verification with modulus-range validation.
- `blockchain_app/wallet.py` — account creation and key management.
- `blockchain_app/tx_utxo.py` — UTXO construction, balances, locked coins, transaction IDs, and validation.
- `blockchain_app/pos.py` — chain initialization, stake-weighted validator selection, block creation, and experiments.
- `blockchain_app/verifier_pos.py` — chain verification and attack checks.
- `blockchain_app/cli_pos.py` — CLI for two-window demonstrations.

## 2. Unit Tests & Compatibility Fixes
- `python -m unittest discover -s tests -v`: 8 tests passed, 1 legacy PoW test (`test_mining_and_verification`) skipped because `verifier.py` in `assignment-2` no longer exposes `verify_chain`.
- Updated `signatures.py` so out-of-range or cross-key signatures return `False` instead of raising `ValueError`.
- Aligned `cli_pos.py` with `get_tx_id` and local address formatting.

## 3. Two-Window CLI Demo Results
- Initialized `Victor` (`locked=50`), created `Alice` (`faucet=100`, block `#1`) and `Bob` (`faucet=100`), transferred `30` from `Alice` to `Bob` (`demo`, block `#2`).
- Final balances: `Victor` (`Available: 20, Locked: 50`), `Alice` (`Available: 70, Locked: 0`), `Bob` (`Available: 130, Locked: 0`).
- Pending double-spend check: `stake 40` from `Alice` while `transfer 30` was pending returned `Rejected: Double spend`.
- Verification (`10`): `(True, 'Blockchain is valid')`; all 4 attacks rejected (`changed_amount` -> `wrong Merkle root`, `double_spend` -> `wrong Merkle root`, `forged_signature` -> `wrong signature`, `wrong_validator` -> `wrong block hash`).
- 100-block stake experiment (`11`):
  - `Victor`: `stake_share=0.5`, `block_share=0.45`, `blocks=45`
  - `Alice`: `stake_share=0.3`, `block_share=0.31`, `blocks=31`
  - `Bob`: `stake_share=0.2`, `block_share=0.24`, `blocks=24`

## 4. AI Usage Note
The project was implemented manually; AI was used only occasionally for quick checks on minor edge cases and formatting, while all modules, commits, tests, and CLI runs were written, reviewed, and verified independently on `assignment-2`.
