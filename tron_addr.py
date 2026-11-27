"""TRON 地址推导 + 分离密钥工具。CPU 版（正确优先）；GPU 版复用同一套地址规则。"""
import hashlib

B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def pub_to_tron(pub_uncompressed):
    """未压缩公钥(65 字节, 0x04 开头) -> TRON 地址(T 开头 base58check)"""
    from Crypto.Hash import keccak
    h = keccak.new(digest_bits=256, data=pub_uncompressed[1:]).digest()
    raw = b"\x41" + h[-20:]
    chk = hashlib.sha256(hashlib.sha256(raw).digest()).digest()[:4]
    n = int.from_bytes(raw + chk, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return out


def valid_suffix(s):
    return 1 <= len(s) <= 6 and all(c in B58 for c in s)


def matches(addr, kind, value):
    if kind == "rep":
        n = int(value)
        return len(set(addr[-n:])) == 1
    return addr.endswith(str(value))
