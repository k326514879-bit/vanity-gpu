# 靓号生成 · RunPod Serverless 程序

机器人把"公钥 + 想要的尾号"发给这里，这里找到匹配的偏移量返回。
**全程只接触公钥，拿不到私钥**（私钥由机器人服务器用分离密钥合成并验证）。

## 文件
- `handler.py`  RunPod 入口
- `search.py`   搜索引擎（第一步 CPU 版，正确优先；第二步换 GPU）
- `tron_addr.py` TRON 地址推导
- `requirements.txt` / `Dockerfile`

## 部署（GitHub → RunPod）
1. 把这个文件夹里的 **4 个 .py + requirements.txt + Dockerfile** 传到一个 GitHub 仓库。
2. RunPod → Serverless → New Endpoint → Import from GitHub，选这个仓库。
3. 创建后拿到 **Endpoint ID**，和 API Key 一起填进机器人后台。

## 测试（部署后）
在 RunPod 的 endpoint 页面点 Test / Run，输入：
```json
{"input":{"pubkey":"<130位公钥hex>","kind":"suf","value":"888","max_seconds":20}}
```
返回 `{"found":true,"k":...,"address":"T...888","tries":...}` 即成功。
