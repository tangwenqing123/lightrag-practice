# -*- coding: utf-8 -*-
"""
LightRAG 实战演示 - 使用 DeepSeek API + BGE-M3 Embedding
=========================================================
参考: TEMPLATE.md
"""
# 设置 UTF-8 编码
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import os
import asyncio
import time
import json
import requests
from dotenv import load_dotenv

load_dotenv()

from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import openai_complete, openai_embed
from lightrag.utils import wrap_embedding_func_with_attrs
import numpy as np


# ========== 1. 配置部分（从环境变量读取） ==========
# DeepSeek LLM 配置
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

# BGE-M3 Embedding 配置 (通过 Ollama)
EMBEDDING_BASE_URL = os.getenv("EMBEDDING_BASE_URL", "http://localhost:11434/v1")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "bge-m3")
EMBEDDING_API_KEY = os.getenv("EMBEDDING_API_KEY", "ollama")

WORKING_DIR = "./rag_storage"


# ========== 2. 环境检测函数 ==========
def check_ollama_status():
    """检测 Ollama 服务状态和模型"""
    # 去掉 /v1 后缀来检查 Ollama API
    base_url = EMBEDDING_BASE_URL.replace("/v1", "")
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            # 检查 bge-m3 模型是否存在
            has_bge_m3 = any("bge-m3" in name.lower() for name in model_names)
            return True, model_names, has_bge_m3
        return False, [], False
    except Exception as e:
        return False, [], False


# ========== 3. LLM 函数（DeepSeek OpenAI 兼容接口） ==========
async def llm_model_func(
    prompt, system_prompt=None, history_messages=[], keyword_extraction=False, **kwargs
) -> str:
    """使用 DeepSeek API 进行 LLM调用"""
    # 修复1：显式设置环境变量，确保请求发到正确的 API
    os.environ['OPENAI_BASE_URL'] = DEEPSEEK_BASE_URL
    os.environ['OPENAI_API_KEY'] = DEEPSEEK_API_KEY
    os.environ['OPENAI_MODEL'] = DEEPSEEK_MODEL

    return await openai_complete(
        prompt,
        system_prompt=system_prompt,
        history_messages=history_messages,
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL,
        keyword_extraction=keyword_extraction,
        **kwargs
    )


# ========== 4. Embedding 函数（BGE-M3 通过 OpenAI 兼容接口） ==========
@wrap_embedding_func_with_attrs(
    embedding_dim=1024,
    max_token_size=8192,
    model_name=EMBEDDING_MODEL,
    send_dimensions=False  # Ollama 不支持 dimensions 参数
)
async def embedding_func(texts: list[str], **kwargs) -> np.ndarray:
    """使用 BGE-M3 模型进行 Embedding（通过 Ollama OpenAI 兼容接口）
    
    注意：直接调用 openai_embed.func（底层函数）而非 openai_embed（预包装的实例），
    因为 openai_embed 内部硬编码了 embedding_dim=1536（OpenAI text-embedding-3-small 默认），
    而 BGE-M3 输出 1024 维，会导致维度校验失败。
    """
    return await openai_embed.func(
        texts,
        api_key=EMBEDDING_API_KEY,
        base_url=EMBEDDING_BASE_URL,
        model=EMBEDDING_MODEL,
    )


# ========== 5. 初始化 LightRAG ==========
async def init_rag():
    """初始化 LightRAG 实例"""
    os.makedirs(WORKING_DIR, exist_ok=True)

    rag = LightRAG(
        working_dir=WORKING_DIR,
        llm_model_func=llm_model_func,
        embedding_func=embedding_func,
        llm_model_name=DEEPSEEK_MODEL,
        addon_params={
            "language": "Chinese",
            "chunker": {
                "chunk_token_size": 500,
                "recursive_character": {
                    "separators": ["\n\n", "\n", "。", "！", "？", " "]
                }
            }
        },
    )

    await rag.initialize_storages()
    return rag


# ========== 6. 插入文档 ==========
async def insert_docs(rag, file_path):
    """从文件读取并插入文档"""
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    print(f"Inserting document: {file_path}")
    print(f"   Document length: {len(content)} characters")

    await rag.ainsert(content)
    print("Document inserted successfully")


# ========== 7. 查询（5种模式对比） ==========
async def query_all_modes(rag, question):
    """使用 5 种模式查询并对比结果"""
    modes = ["naive", "local", "global", "hybrid", "mix"]

    print("\n" + "=" * 60)
    print(f"Query: {question}")
    print("=" * 60)

    results = {}

    for mode in modes:
        print(f"\nQuerying mode: {mode.upper()}...")

        start_time = time.time()

        result = await rag.aquery(
            question,
            param=QueryParam(mode=mode)
        )

        elapsed_time = time.time() - start_time
        results[mode] = {
            "answer": result,
            "time": elapsed_time
        }

        print(f"\n{'=' * 40}")
        print(f"Mode: {mode.upper()}")
        print(f"Time: {elapsed_time:.2f} seconds")
        print(f"{'=' * 40}")
        print(result)

    # 打印汇总表
    print("\n" + "=" * 60)
    print("Query Mode Time Summary")
    print("=" * 60)
    print(f"{'Mode':<10} {'Time(sec)':<15}")
    print("-" * 30)
    for mode, data in results.items():
        print(f"{mode:<10} {data['time']:<15.2f}")
    print("=" * 60)

    return results


# ========== 8. 主入口 ==========
async def main():
    """主函数"""
    # 检查 API Key
    if not DEEPSEEK_API_KEY or DEEPSEEK_API_KEY == "sk-your-api-key-here":
        print("Please configure DEEPSEEK_API_KEY in .env file")
        print("   Copy .env.example to .env and add your API Key")
        return

    # 检查 Ollama 状态
    print("\n=== Checking Ollama status ===")
    ollama_running, model_list, has_bge_m3 = check_ollama_status()

    if not ollama_running:
        print("ERROR: Ollama is not running!")
        print("Please start Ollama: ollama serve")
        return

    print(f"Ollama is running")
    print(f"Available models: {', '.join(model_list)}")

    if not has_bge_m3:
        print("ERROR: bge-m3 model not found!")
        print("Please pull it: ollama pull bge-m3")
        return
    print("bge-m3 model is available")
    print("=" * 40 + "\n")

    print("=== LightRAG Demo Program Start ===")
    print(f"   LLM: {DEEPSEEK_MODEL} @ {DEEPSEEK_BASE_URL}")
    print(f"   Embedding: {EMBEDDING_MODEL} @ {EMBEDDING_BASE_URL}")
    print(f"   Embedding dimension: {embedding_func.embedding_dim}")
    print("-" * 50)

    # 初始化
    rag = await init_rag()
    print("LightRAG initialized successfully\n")

    # 插入数据
    await insert_docs(rag, "./book.txt")

    # 查询测试
    test_question = "什么是 LightRAG？它有哪些查询模式？"
    await query_all_modes(rag, test_question)

    # 清理
    await rag.finalize_storages()
    print("\nProgram completed successfully")


if __name__ == "__main__":
    asyncio.run(main())
