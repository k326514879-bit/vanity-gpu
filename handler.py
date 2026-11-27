"""RunPod Serverless 入口。只做"给公钥找偏移量 k"的搜索，永远接触不到私钥。
输入  {"pubkey":"<未压缩公钥hex>", "kind":"rep|suf", "value": 6 或 "888", "max_seconds": 25}
输出  {"found":true,"k":<int>,"address":"T...","tries":N}  或  {"found":false,"tries":N}
"""
from search import search


def handler(job):
    i = job.get("input") or {}
    pub = i.get("pubkey", "")
    kind = i.get("kind", "suf")
    value = i.get("value", "")
    secs = min(int(i.get("max_seconds", 25) or 25), 120)
    if kind not in ("rep", "suf") or len(pub) != 130:   # 65 字节未压缩公钥 = 130 hex
        return {"error": "bad input"}
    try:
        return search(pub, kind, value, max_seconds=secs)
    except Exception as e:
        return {"error": str(e)[:200]}


if __name__ == "__main__":
    try:
        import runpod
        runpod.serverless.start({"handler": handler})
    except ImportError:
        print("runpod 库未安装（本地测试时正常）")
