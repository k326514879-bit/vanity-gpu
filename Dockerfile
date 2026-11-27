# 第一步：CPU 版（正确优先，用于跑通整条链路）。第二步换 GPU 基础镜像 + 显卡程序。
FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libgmp-dev pkg-config && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY tron_addr.py search.py handler.py ./
CMD ["python", "-u", "handler.py"]
