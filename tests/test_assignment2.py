import unittest

from blockchain_app.pos import run_experiment, select_validator
from blockchain_app.signatures import sign, verify
from crypto_manual.rsa_manual import decrypt, encrypt, generate_keys


class TestAssignment2(unittest.TestCase):
    def test_rsa(self):
        pub, priv = generate_keys(512)
        msg = "test message"
        ct = encrypt(msg, pub)
        self.assertEqual(decrypt(ct, priv), msg)

    def test_signatures(self):
        pub1, priv1 = generate_keys(512)
        pub2, _ = generate_keys(512)
        sig = sign("tx:100", priv1)
        self.assertIsInstance(sig, int)
        self.assertTrue(verify("tx:100", sig, pub1))
        self.assertFalse(verify("tx:200", sig, pub1))
        self.assertFalse(verify("tx:100", sig, pub2))

    def test_experiment(self):
        res = run_experiment(100)
        self.assertEqual(set(res.keys()), {"Victor", "Alice", "Bob"})
        total_blocks = sum(v[2] for v in res.values())
        self.assertEqual(total_blocks, 100)

    def test_select_validator_uses_locked_stake(self):
        utxo = {
            ("t1", 0): {"address": "Victor", "amount": 50, "locked": True},
            ("t2", 0): {"address": "Alice", "amount": 1000, "locked": False},
        }
        chosen = select_validator("prev", 1, utxo)
        self.assertEqual(chosen, "Victor")


if __name__ == "__main__":
    unittest.main()ы