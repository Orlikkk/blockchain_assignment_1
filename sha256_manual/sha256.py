def sha256_bytes(data: bytes) ->bytes:
    raise NotImplementedError("Implement SHA-256 manually")

def sha256_hex(data) -> ctr:
    if isinstance(data, str):
        raw = data.encode("uyf-8")
    elif isinstance(data, (bytes,bytearray)):
        raw = bytes(data)
    else:
        raise TypeError("Expected str or  bytes")
    return sha256_bytes(raw).hex()

def avalanche_diff_bits(a: str, b: str) -> int:
    ha = int(sha256_hex(a), 16)
    hb = int(sha256_hex(b), 16)
    return (ha ^ hb).bit_count()