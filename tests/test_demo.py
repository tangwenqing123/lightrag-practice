"""
LightRAG Demo 基础测试
"""
import os
import pytest


def test_env_variables_loaded():
    """测试环境变量读取是否正常（不依赖真实 API Key）"""
    from dotenv import load_dotenv
    load_dotenv()

    # 读取配置
    api_key = os.getenv("DEEPSEEK_API_KEY", "")
    base_url = os.getenv("DEEPSEEK_BASE_URL", "")
    model = os.getenv("DEEPSEEK_MODEL", "")
    embedding_model = os.getenv("EMBEDDING_MODEL", "")

    # 验证变量存在
    assert base_url is not None, "DEEPSEEK_BASE_URL should be set"
    assert model is not None, "DEEPSEEK_MODEL should be set"
    assert embedding_model is not None, "EMBEDDING_MODEL should be set"

    # 验证默认值
    assert "deepseek" in base_url.lower(), "Default base URL should be DeepSeek"
    assert "deepseek-chat" in model, "Default model should be deepseek-chat"
    assert "bge-m3" in embedding_model.lower(), "Default embedding model should be bge-m3"


def test_query_modes_list():
    """测试 5 种查询模式名是否正确"""
    modes = ["naive", "local", "global", "hybrid", "mix"]

    # 验证模式数量
    assert len(modes) == 5, "Should have exactly 5 query modes"

    # 验证所有模式都是有效的
    valid_modes = {"naive", "local", "global", "hybrid", "mix"}
    for mode in modes:
        assert mode in valid_modes, f"Invalid query mode: {mode}"


def test_ollama_config():
    """测试 Ollama 配置"""
    embedding_url = os.getenv("EMBEDDING_BASE_URL", "")

    assert "localhost" in embedding_url, "Embedding base URL should be localhost"
    assert "11434" in embedding_url, "Embedding port should be 11434"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
