# LightRAG 实践项目

在你的数据上跑通 LightRAG，对比 naive / local / global / hybrid / mix 五种查询模式的效果。

**框架**: LightRAG (EMNLP 2025)
**LLM**: DeepSeek（云端 API）
**嵌入**: BGE-M3（本地 Ollama）

---

## 🚀 快速开始（Docker 部署）

### 前置要求
- Docker & Docker Compose（Windows/Mac/Linux 均可）
- DeepSeek API Key（[点此获取](https://platform.deepseek.com/api_keys)）

### 1. 拉取并启动

```bash
# 克隆仓库
git clone https://github.com/你的用户名/lightrag-practice.git
cd lightrag-practice

# 可选：配置 API Key
echo "DEEPSEEK_API_KEY=sk-your-key-here" > .env

# 启动服务
docker compose up -d
```

首次启动会自动：
1. 拉取 Ollama 镜像
2. 构建 LightRAG 服务器镜像
3. 拉取 bge-m3 嵌入模型（~1.2GB）
4. 启动 WebUI 服务

### 2. 访问

| 地址 | 用途 |
|------|------|
| http://localhost:9621 | WebUI 界面（上传文档、查询） |
| http://localhost:9621/docs | API 文档（Swagger） |

### 3. 上传文档并查询

```bash
# 把文档放入 inputs 目录
cp your_document.txt inputs/

# 或在 WebUI 中点 Upload 上传
```

### 4. 停止

```bash
docker compose down
```

---

## 🖥️ 本地运行（无需 Docker）

### 安装

```bash
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入你的 DeepSeek API Key
```

### 确保 Ollama 已启动

```bash
ollama serve        # 启动 Ollama 服务
ollama pull bge-m3  # 拉取嵌入模型
```

### 运行方式

**方式 A：命令行快速测试**
```bash
python lightrag_demo.py
```

**方式 B：服务器模式（WebUI）**
```bash
echo yes | python start_server.py
# 访问 http://localhost:9621
```

---

## 📖 五种查询模式

| 模式 | 说明 | 速度 | 适合场景 |
|------|------|------|---------|
| naive | 传统块级向量搜索 | 最快 | 简单事实问答 |
| local | 匹配局部实体+属性 | 快 | "XX的创始人是谁" |
| global | 跨文档主题推理 | 中 | "整体趋势是什么" |
| hybrid | local + global | 中 | 综合问题 |
| mix | 全部合并 | 最慢 | 最全面回答 |

---

## 🏗️ 项目架构

```
lightrag-practice/
├── Dockerfile              # Docker 构建文件
├── docker-compose.yml      # Docker Compose 编排
├── start_server.py         # 服务器模式（WebUI + API）
├── lightrag_demo.py        # 命令行模式（5种模式对比）
├── convert_epub.py         # EPUB → TXT 转换
├── convert_pdfs.py         # PDF → TXT 批量转换
├── .env.example            # 配置模板
├── .env                    # 你的 API Key（不提交）
├── requirements.txt        # Python 依赖
├── inputs/                 # 上传文档目录
└── rag_storage/            # 知识图谱数据（自动生成）
```

### 双引擎架构

```
LLM 引擎：DeepSeek API（云端，实体抽取 + 问答推理）
Embedding 引擎：Ollama bge-m3（本地，1024维向量化）
```

---

## 📝 注意事项

1. **`.env` 文件不要提交到 Git**（已在 `.gitignore` 中排除）
2. **EPUB 格式不支持**，需先用 `convert_epub.py` 转成 TXT
3. **查询至少输入 3 个字符**
4. **删除文档时确认框需输入 `yes`**（英文小写）
5. **Rerank 默认关闭**（需要额外配置 rerank 模型）
