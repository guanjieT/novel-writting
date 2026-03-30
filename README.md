# Novel Agent
## 这个项目旨在实现一个按照要求丰富世界观和完成完整内容编写的文章写作软件，输入参数应该包括要求，具体文章类型，字数范围等，输出应该是按阶段输出，首先生成文章所需的配套框架：包括世界观，各种所需体系，包括货币体系，角色框架，社会类型等等，然后根据要求输出文章大致框架，再一步步实现各部分的内容
一个面向**百万字长篇小说**的 Agent 框架骨架，升级版同时提供：

- 本地可运行的 **离线模式**（内存版 RAG + 示例 agent）
- 可切换到 **OpenAI Responses API** 的在线模式
- 可选接入 **OpenAI hosted file_search / vector stores**
- 一个最小 **FastAPI Web UI**
- `.agents/skills` 技能目录，便于继续扩展为 Codex Skills / repo skills

## 这版和上版的差别

这一版不只是把 demo 打包，而是补上了三条真实工程路径：

1. **Responses API**：用于在线规划 / 起草 / 审校
2. **Hosted file_search**：用于托管式知识库检索
3. **Web UI**：用于快速交互和演示

本地模式仍然保留，所以你在没有 API Key 的情况下也能先把工程跑起来。

## 目录结构

```text
novel-agent-openai/
  app/
    agents/
    rag/
    llm/
    prompts/
    tools/
    web/
  .agents/skills/
  examples/
  tests/
  main.py
  requirements.txt
  .env.example
```

## 安装

```bash
python -m venv .venv
source .venv/bin/activate   # Windows 用 .venv\Scripts\activate
pip install -r requirements.txt
```

## 本地模式

```bash
python main.py demo --mode local
python main.py million --mode local
python main.py run --mode local --task-type draft --goal "起草第一章，突出压迫感和试探感。"
```

## OpenAI 模式

先配置环境变量：

```bash
cp .env.example .env
# 然后填 OPENAI_API_KEY
```

常用命令：

```bash
python main.py demo --mode openai
python main.py run --mode openai --task-type plan --goal "规划第一章，给出场景卡和长期线索推进点。"
python main.py run --mode openai --task-type draft --goal "根据已有设定起草第一章，突出林墨与苏晚的张力。"
```

## Hosted file_search / vector stores

### 1）创建 vector store

```bash
python main.py create-vector-store --name novel_demo_knowledge
```

### 2）上传知识文件

```bash
python main.py ingest --vector-store-id <your_vector_store_id> examples/knowledge/world_bible.md examples/knowledge/characters.md
```

### 3）把 vector store id 写进环境变量

```bash
OPENAI_VECTOR_STORE_IDS=vs_xxx
```

### 4）在 openai 模式下运行

此时 `OpenAIWorkflowEngine` 会把 hosted `file_search` 和本地函数工具一起挂到 Responses API 请求里。

## Web UI

```bash
python main.py web
```

然后打开：

```text
http://127.0.0.1:8000
```

你可以在页面里切换：

- `local`：本地示例 agent
- `openai`：Responses API + 本地工具 + 可选 hosted file_search

## 关键模块说明

### 1. `app/llm/openai_responses.py`

提供官方 Python SDK 的薄封装，支持：

- 文本生成
- function calling 循环
- 把工具输出回填给模型
- 提取 `file_search` 结果

### 2. `app/llm/response_workflow.py`

把任务类型、skill 文件、上下文块、OpenAI 工具模式串起来，形成一个“在线写作工作流”。

### 3. `app/tools/openapi_schemas.py`

把本地工具注册成 OpenAI function schema，供 Responses API 调用。

### 4. `app/rag/openai_file_search.py`

封装：

- 创建 vector store
- 上传文件
- 绑定文件到 vector store
- 轮询 ready 状态
- 发起 hosted file_search 查询

### 5. `app/web/server.py`

最小可运行的 Web UI。

## 关于“向量数据库”

这份 starter 同时提供两种思路：

1. **本地离线版**：`LocalVectorStore`，基于哈希向量，便于你先跑通工程
2. **OpenAI 托管版**：`file_search + vector stores`

生产环境里你可以很容易把 `LocalVectorStore` 换成：

- Chroma
- pgvector
- Weaviate
- Milvus
- Elasticsearch / OpenSearch 向量检索

## 关于 Skills

保留了 `.agents/skills/` 目录。建议把这些能力继续拆细：

- `chapter-planner`
- `scene-drafter`
- `continuity-audit`
- `character-voice-polish`
- `foreshadow-manager`

在线模式下，当前 starter 会按任务类型自动读取对应 `SKILL.md`，作为按需补充流程，而不是把所有长流程都塞进系统提示词。

## 真实项目建议

1. 把“写完一章就写回摘要 / 时间线 / canon / thread / 角色快照”做成 pipeline
2. 用结构化数据库存元数据，用向量库存检索文本
3. 给每一卷加 eval：连续性、节奏、伏笔利用率、人物成长一致性
4. 把研究资料和 canon 分仓，避免 live research 污染已锁定事实
5. 当项目进入百章规模后，正文不要直接作为唯一记忆；摘要和状态快照才是检索主入口

## 已知说明

- 这是一套**工程 starter**，不是现成的一键生产系统
- `web_research` 目前仍是占位工具，方便你以后接自己的研究服务
- OpenAI 在线路径在当前环境下没有实测真实网络调用；代码已按官方 SDK / Responses / file_search 形态组织

## 近期调整记录

1) 角色状态检索按章节时间回溯，避免未来状态倒灌。
2) OpenAI 模式执行后写回记忆更新，保证摘要与时间线可持续累积。
3) save_memory 工具增加必填字段校验，避免工具调用缺参导致异常。
4) 连续性审校移除硬编码角色与章节判断，改为通用规则。
5) research 任务不再套用不匹配的 skill。
6) 新增测试覆盖角色回溯与 save_memory 校验。

## 许可

示例代码仅供你在自己的项目中继续开发和修改。
