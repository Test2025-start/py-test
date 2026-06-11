# QRCode 管理后台 — CloudBase CloudRun 部署
FROM python:3.11-slim

LABEL maintainer="QRCode Team"
LABEL description="QRCode Landing Page Admin"

WORKDIR /app

# 安装系统依赖（Pillow / git 部署需要）
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    git \
    && rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建工作数据目录
RUN mkdir -p /app/admin/_data && \
    mkdir -p /app/output

# 环境变量
ENV PYTHONUNBUFFERED=1
ENV SECRET_KEY=""

EXPOSE 5000

# 使用 CloudBase 注入的 PORT 环境变量启动
CMD gunicorn --bind 0.0.0.0:${PORT:-5000} --workers 2 --timeout 120 admin.app:app
