# LightRAG 实战项目 — TEMPLATE.md

## 参考项目
lightrag 仓库：https://github.com/HKUDS/LightRAG
参考文件：examples/lightrag_openai_compatible_demo.py

## 目标
用 LightRAG 把你的知识库（CSDN 179个方案 / 你的Khoj数据）建成知识图谱RAG
对比传统向量检索 vs LightRAG 的效果差异

## 项目结构（保持单文件模式）
```
lightrag_practice/
├── lightrag_demo.py       # 主程序
├── .env                   # API Key 配置
├── requirements.txt       # 依赖
├── book.txt               # 你的测试数据（任意文本）
└── README.md              # 说明文档
```

## 核心代码结构（必须保持的骨架）

```python
import os
import asyncio
from lightrag import LightRAG, QueryParam

# ========== 1. LLM 配置（只改这里） ==========
# DeepSeek / OpenAI 二选一
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")

# ========== 2. 初始化 LightRAG ==========
async def init_rag():
    rag = LightRAG(
        working_dir="./rag_storage",
        llm_model_func=...,        # OpenAI/DeepSeek 调用函数
        embedding_func=...,         # BGE-M3 嵌入函数
    )
    await rag.initialize_storages()
    return rag

# ========== 3. 插入文档 ==========
async def insert_docs(rag, file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        await rag.ainsert(f.read())

# ========== 4. 查询（5种模式对比） ==========
async def query_all_modes(rag, question):
    modes = ["naive", "local", "global", "hybrid", "mix"]
    for mode in modes:
        result = await rag.aquery(question, param=QueryParam(mode=mode))
        print(f"\n=== {mode.upper()} 模式 ===")
        print(result)

# ========== 5. 主入口 ==========
async def main():
    rag = await init_rag()
    await insert_docs(rag, "./book.txt")
    await query_all_modes(rag, "你的测试问题")
    await rag.finalize_storages()

if __name__ == "__main__":
    asyncio.run(main())
```

## 你要改的地方（和01-web-research-agent一样，只改3处）

| 模板内容 | 你要改的 |
|---------|---------|
| LLM配置（你的DeepSeek Key） | 改 .env 文件 |
| 测试数据 book.txt | 替换成你的内容（CSDN数据 / Khoj数据） |
| 测试问题 | 改成你想问的问题 |

## 运行验证

```bash
# 1. 安装
pip install lightrag-hku
# 或 uv pip install lightrag-hku

# 2. 配置
cp .env.example .env
# 填入 DEEPSEEK_API_KEY

# 3. 准备数据
echo "你的测试文本" > book.txt

# 4. 运行
python lightrag_demo.py

# 输出：
# === NAIVE 模式 === （传统向量检索，基准线）
# === LOCAL 模式 === （局部实体匹配）
# === GLOBAL 模式 === （跨文档推理）
# === HYBRID 模式 === （local+global合并）
# === MIX 模式 === （全部合并，最全面）
```

## 对比方法：看看 LightRAG 到底好在哪

准备 **同一个问题**，跑5种模式，对比回答质量：

| 模式 | 原理 | 适合场景 | 预期效果 |
|------|------|---------|---------|
| naive | 传统块级向量搜索 | 简单事实问答 | 基准线 |
| local | 匹配局部实体+属性 | "XX的创始人是谁" | 比naive准 |
| global | 跨文档主题推理 | "这个领域整体趋势是什么" | 最能体现GraphRAG价值 |
| hybrid | local+global | 综合问题 | 覆盖最全 |
| mix | local+global+naive | 最全面回答 | 最慢但最好 |

## Claude Code 一句话指令

```
读 lightrag 仓库 examples/lightrag_openai_compatible_demo.py。

在 lightrag_practice/ 目录下创建 lightrag_demo.py：
- 保持单文件模式
- 用 DeepSeek API 替代 OpenAI
- 用 BGE-M3 做嵌入
- 实现5种查询模式的对比输出
- 支持从 book.txt 读取测试数据
- 跑完打印每种模式的回答和耗时对比

写完后 python lightrag_demo.py 能直接跑。
```
