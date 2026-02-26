# 使用Python 3.9作为基础镜像
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    libwebp-dev \
    libopenjp2-7-dev \
    libz-dev \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    wget \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# 复制requirements文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建必要的目录
RUN mkdir -p /app/data/uploads /app/data/exports /app/data/temp /app/logs /app/models

# 设置权限
RUN chmod +x /app/deploy/*.sh

# 安装PaddleOCR（需要特殊处理）
RUN pip install paddlepaddle==2.5.0 -i https://pypi.tuna.tsinghua.edu.cn/simple && \
    pip install "paddleocr>=2.7.0" -i https://pypi.tuna.tsinghua.edu.cn/simple

# 下载模型文件（如果需要）
RUN mkdir -p /app/models/ocr && \
    if [ ! -d "/app/models/ocr/det" ]; then \
        wget -O /tmp/ocr_models.tar.gz https://paddleocr.bj.bcebos.com/PP-OCRv4/chinese/ch_PP-OCRv4_det_infer.tar.gz && \
        tar -xzf /tmp/ocr_models.tar.gz -C /app/models/ocr/ && \
        mv /app/models/ocr/ch_PP-OCRv4_det_infer /app/models/ocr/det; \
    fi && \
    if [ ! -d "/app/models/ocr/rec" ]; then \
        wget -O /tmp/ocr_rec.tar.gz https://paddleocr.bj.bcebos.com/PP-OCRv4/chinese/ch_PP-OCRv4_rec_infer.tar.gz && \
        tar -xzf /tmp/ocr_rec.tar.gz -C /app/models/ocr/ && \
        mv /app/models/ocr/ch_PP-OCRv4_rec_infer /app/models/ocr/rec; \
    fi && \
    rm -f /tmp/*.tar.gz

# 暴露端口
EXPOSE 8501

# 健康检查
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# 启动命令
CMD ["streamlit", "run", "frontend/main.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
