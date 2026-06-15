"""
启动 LightRAG API 服务器的脚本
架构：DeepSeek API（LLM）+ Ollama bge-m3（Embedding）
从 .env 文件读取配置
"""
import os
import sys
import io
import socket

# 设置编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
os.environ['PYTHONIOENCODING'] = 'utf-8'

# Windows 事件循环
if sys.platform == 'win32':
    import asyncio
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# 从 .env 加载配置
from dotenv import load_dotenv
load_dotenv()


def find_available_port(start_port=9621, max_attempts=10):
    """查找可用端口"""
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('0.0.0.0', port))
                return port
        except OSError:
            continue
    return start_port


# ============================================================
# LLM 配置：DeepSeek API（OpenAI 兼容接口）
# ============================================================

# 从 .env 读取 DeepSeek 配置
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', '')
DEEPSEEK_BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
DEEPSEEK_MODEL = os.getenv('DEEPSEEK_MODEL', 'deepseek-chat')

# 设置全局 LLM binding = openai（指向 DeepSeek）
os.environ['LLM_BINDING'] = 'openai'
os.environ['LLM_MODEL'] = DEEPSEEK_MODEL
os.environ['LLM_BINDING_API_KEY'] = DEEPSEEK_API_KEY
os.environ['LLM_BINDING_HOST'] = DEEPSEEK_BASE_URL

# ⚠️ 重要：LightRAG 1.5.x 每个 role 独立解析 LLM binding
# 必须显式设置每个 role 的 binding，否则可能退回到 ollama
os.environ['EXTRACT_LLM_BINDING'] = 'openai'
os.environ['KEYWORD_LLM_BINDING'] = 'openai'
os.environ['QUERY_LLM_BINDING'] = 'openai'
os.environ['VLM_LLM_BINDING'] = 'openai'

# 同步设置 OpenAI 环境变量（openai Python SDK 优先读这个）
os.environ['OPENAI_API_KEY'] = DEEPSEEK_API_KEY
os.environ['OPENAI_BASE_URL'] = DEEPSEEK_BASE_URL
os.environ['OPENAI_MODEL'] = DEEPSEEK_MODEL

# ============================================================
# Embedding 配置：Ollama bge-m3（本地）
# ============================================================
# ⚠️ 重要：必须显式设置 EMBEDDING_BINDING_HOST，否则 LightRAG 的
# get_default_host("ollama") 会读取 LLM_BINDING_HOST（DeepSeek 地址），
# 导致 embedding 请求发到 DeepSeek 服务器 → 401
embedding_host = os.getenv('EMBEDDING_BINDING_HOST', 'http://localhost:11434')
os.environ['EMBEDDING_BINDING_HOST'] = embedding_host
os.environ['EMBEDDING_BINDING'] = 'ollama'
os.environ['EMBEDDING_MODEL'] = os.getenv('EMBEDDING_MODEL', 'bge-m3')

# ============================================================
# 端口配置
# ============================================================
SERVER_PORT = int(os.getenv('SERVER_PORT', '9621'))


# 启动服务器
if __name__ == "__main__":
    # 检查端口是否可用
    actual_port = find_available_port(SERVER_PORT)
    if actual_port != SERVER_PORT:
        print(f"Warning: Port {SERVER_PORT} is in use, using port {actual_port} instead")
    os.environ['PORT'] = str(actual_port)

    from lightrag.api.lightrag_server import main
    main()
