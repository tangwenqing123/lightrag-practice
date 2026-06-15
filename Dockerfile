FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖（pypdf 需要）
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY start_server.py .
COPY lightrag_demo.py .
COPY convert_epub.py .
COPY convert_pdfs.py .
COPY .env.example .

# 创建数据目录
RUN mkdir -p rag_storage inputs

# 暴露端口
EXPOSE 9621

# 默认启动服务器模式（Docker 中端口固定）
ENV PORT=9621

CMD ["python", "start_server.py"]
