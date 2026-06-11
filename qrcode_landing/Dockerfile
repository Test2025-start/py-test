# QRCode 营销网站 — Docker 部署
FROM python:3.11-slim

LABEL maintainer="QRCode Team"
LABEL description="QRCode Landing Page Admin & Generator"

WORKDIR /app

# 安装系统依赖（Pillow 需要）
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    git \
    && rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
COPY qrcode_landing/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY qrcode_landing/ ./qrcode_landing/

# 创建工作数据目录
RUN mkdir -p /app/qrcode_landing/admin/_data && \
    mkdir -p /app/qrcode_landing/output

EXPOSE 5000

# 环境变量
ENV PYTHONUNBUFFERED=1
ENV SECRET_KEY=""

# 启动管理后台 (生产模式)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "120", "qrcode_landing.admin.app:app"]
