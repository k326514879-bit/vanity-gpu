"""靓号搜索引擎（第一步：多核 CPU，正确优先）。
接口：给公钥 A，找偏移量 k，使地址(A + k·G)匹配。永远接触不到私钥。
多进程把 k 空间按 步长=进程数 划分，互不重叠、覆盖完整；谁先找到就停全部。
第二步会把单核内循环换成 GPU，接口不变。"""
import os
import time
from multiprocessing import Event, Process, Queue

from coincurve import PrivateKey, PublicKey

from tron_addr import matches, pub_to_tron

_G = PrivateKey(b"\x00" * 31 + b"\x01").public_key


def _one(pub_hex, kind, value, start_k, stride, deadline, found, q):
    """一个进程：从 start_k 开始，每次 +stride，直到找到或超时或别人先找到"""
    A = PublicKey(bytes.fromhex(pub_hex))
    step = PrivateKey(stride.to_bytes(32, "big")).public_key      # stride·G
    k = start_k
    P = A.combine([PrivateKey((k % (2**256 - 1) or 1).to_bytes(32, "big")).public_key])  # A + k·G
    tries = 0
    while not found.is_set():
        if matches(pub_to_tron(P.format(compressed=False)), kind, value):
            found.set()
            q.put({"found": True, "k": k, "address": pub_to_tron(P.format(compressed=False)), "tries": tries})
            return
        P = P.combine([step])            # P += stride·G  -> k += stride
        k += stride
        tries += 1
        if tries % 2048 == 0 and time.time() >= deadline:
            break
    q.put({"found": False, "tries": tries})


def search(pub_hex, kind, value, max_seconds=25, workers=None):
    n = workers or max(1, os.cpu_count() or 1)
    base = int.from_bytes(os.urandom(6), "big") + 1
    found, q = Event(), Queue()
    deadline = time.time() + max_seconds
    procs = [Process(target=_one, args=(pub_hex, kind, value, base + i, n, deadline, found, q), daemon=True)
             for i in range(n)]
    for p in procs:
        p.start()
    hit, total, got = None, 0, 0
    while got < n:
        r = q.get()
        got += 1
        total += r.get("tries", 0)
        if r.get("found") and not hit:
            hit = r
    for p in procs:
        p.join(timeout=2)
        if p.is_alive():
            p.terminate()
    if hit:
        hit["tries"] = total
        return hit
    return {"found": False, "tries": total}
