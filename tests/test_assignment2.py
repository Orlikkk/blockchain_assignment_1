import unittest

from blockchain_app.pos import run_experiment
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
        self.assertTrue(verify("tx:100", sig, pub1))
        self.assertFalse(verify("tx:200", sig, pub1))
        self.assertFalse(verify("tx:100", sig, pub2))

    def test_experiment(self):
        res = run_experiment(100)
        self.assertEqual(len(res), 3)


if __name__ == "__main__":
    unittest.main()