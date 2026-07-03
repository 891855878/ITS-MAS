# ITS 多智能体协同系统 

## 一、项目概述

**ITS (Intelligent Transportation/Interaction System)** 是一个基于 **多智能体架构 (Multi-Agent System)** 的智能客服与知识管理平台。项目采用前后端分离架构，后端基于 Python FastAPI + OpenAI Agents SDK 构建多智能体协同系统，前端基于 Vue 3 + Element Plus 构建交互界面。

项目由以下核心模块组成：

| 模块 | 目录 | 技术栈 |
|------|------|--------|
| **主后端 (ITS App)** | `backend/app/` | FastAPI, OpenAI Agents SDK, MySQL, MCP |
| **知识库后端 (Knowledge)** | `backend/knowledge/` | FastAPI, ChromaDB, LangChain, Sentence-Transformers |
| **Agent 对话前端** | `front/agent_web_ui/` | Vue 3, Vite |
| **知识平台管理前端** | `front/knowlege_platform_ui/` | Vue 3, Vue Router, Element Plus |
| **OpenAI SDK 教程** | `backend/openai_agents_sdk_tutorial/` | Jupyter Notebook |

---

## 二、后端核心 — ITS App (`backend/app/`)

### 2.1 系统架构

```
app/
├── api/                    # API 路由层
│   ├── main.py            # FastAPI 应用入口（CORS、生命周期管理）
│   └── router.py          # 路由定义（/query SSE 流式接口、/user_sessions）
├── config/                 # 配置管理
│   └── settings.py         # pydantic-settings 配置（硅基流动/阿里百炼 API、MySQL、百度地图等）
├── infrastructure/         # 基础设施层
│   ├── ai/
│   │   ├── openai_client.py   # OpenAI 模型客户端（主模型 Qwen3-32B / 子模型 qwen3-max）
│   │   └── prompt_loader.py   # Prompt 文件加载器
│   ├── database/
│   │   └── database_pool.py   # MySQL 连接池（DBUtils PooledDB）
│   ├── logging/
│   │   └── logger.py          # 彩色日志系统（控制台 + 文件轮转）
│   └── tools/
│       ├── local/
│       │   ├── knowledge_base.py  # 知识库查询工具（function_tool，调用知识后端）
│       │   └── service_station.py # 服务站查询工具（IP定位、地理编码、Haversine最近查询）
│       └── mcp/
│           ├── mcp_service.py  # MCP 服务定义（通用搜索 HTTP + 百度地图 MCP）
│           └── mcp_manager.py  # MCP 连接生命周期管理
├── multi_agent/            # 多智能体核心
│   ├── agent_factory.py    # Agent 工厂（定义 function_tool，将子Agent封装为工具）
│   ├── orchestrator_agent.py  # 主调度 Agent（任务识别、工具分发、结果聚合）
│   ├── service_agent.py    # 全能业务 Agent（服务站查询 + 百度地图导航）
│   └── technical_agent.py  # 技术专家 Agent（知识库检索 + 联网搜索）
├── prompts/                # Prompt 指令文件
│   ├── orchestrator_v1.md      # 调度 Agent 系统提示词
│   ├── technical_agent.md      # 技术专家 Agent 提示词
│   └── comprehensive_service_agent.md  # 业务服务 Agent 提示词
├── repositories/           # 数据持久层
│   └── session_repository.py # 会话存储（JSON 文件 + Redis 未来扩展）
├── schemas/                # Pydantic 数据模型
│   ├── request.py          # 请求模型（ChatMessageRequest, UserSessionsRequest）
│   └── response.py         # 响应模型（SSE 流式数据包：THINKING/PROCESS/ANSWER）
├── services/               # 业务服务层
│   ├── agents_services.py         # 多智能体调度服务（历史加载 → Agent 运行 → 流式输出 → 保存）
│   ├── session_service.py         # 会话管理服务（历史裁剪、加载、保存）
│   └── stream_response_service.py # SSE 流式响应处理（文本/推理/工具调用/Agent 切换事件）
└── utils/                  # 工具函数
    ├── response_util.py    # 响应工厂模式
    └── text_util.py        # HTML 格式化工具
```

### 2.2 多智能体架构设计

系统采用 **"Agents as Tools"** 架构模式：

#### 调度层 — Orchestrator Agent
- **模型**: Qwen3-32B（硅基流动 API）
- **职责**: 分析用户意图、识别任务数量与类型、正确选择子 Agent、按序调用、聚合结果
- **约束**: 只处理用户当前消息中的明确任务，不推测不添加
- **工具**: `consult_technical_expert`、`query_service_station_and_navigate`

#### 执行层 — Technical Agent（技术专家）
- **模型**: qwen3-max（阿里百炼 API）
- **职责**: 处理技术维修问题 & 实时资讯查询
- **本地工具**: `query_knowledge`（调用知识库后端检索私域知识）
- **MCP 工具**: `bailian_web_search`（通用联网搜索）
- **工作流**: 实时资讯 → 直接联网；技术问题 → 先查知识库 → 无结果再联网

#### 执行层 — Service Agent（业务服务专家）
- **模型**: qwen3-max（阿里百炼 API）
- **职责**: 服务站查询 & 地点导航
- **本地工具**: `resolve_user_location_from_text`（智能定位：地理编码 / STUN IP / 默认坐标）、`query_nearest_repair_shops_by_coords`（Haversine 公式计算最近服务站）
- **MCP 工具**: 百度地图 MCP（地理编码、地点搜索、路线规划）

### 2.3 交互流程

```
用户 → API /query → MultiAgentService
  → 加载历史会话（SessionService）
  → 运行 Orchestrator Agent（Runner.run_streamed）
     → 识别任务 → 调用对应 function_tool
        → Technical Agent / Service Agent
     → 工具返回结果
  → process_stream_response（SSE 流式输出）
     → ANSWER / THINKING / PROCESS 事件
  → 保存对话历史
```

### 2.4 SSE 流式响应协议

后端通过 SSE (Server-Sent Events) 向前端推送数据，每条消息格式为 `data: {...}\n\n`：

- **ContentKind.THINKING**: 推理过程（折叠区域展示）
- **ContentKind.PROCESS**: 系统流程/工具调用（折叠区域展示）
- **ContentKind.ANSWER**: 最终回答（主聊天气泡展示）
- **Finish 信号**: `sagegpt/finish` 类型标示流结束

### 2.5 关键配置

| 配置项 | 说明 |
|--------|------|
| MAIN_MODEL_NAME | Qwen3-32B（调度模型，硅基流动） |
| SUB_MODEL_NAME | qwen3-max（子任务模型，阿里百炼） |
| MCP 通用搜索 | 通义千问 DashScope 联网搜索 |
| MCP 百度地图 | 百度地图 MCP 服务（地理编码、POI 搜索、路线规划） |
| MySQL | 服务站数据（地址、经纬度、电话、品牌等） |
| KNOWLEDGE_BASE_URL | 知识库后端地址 |

---

## 三、后端知识库 — Knowledge (`backend/knowledge/`)

### 3.1 架构

```
knowledge/
├── api/                          # FastAPI 接口
│   ├── main.py                   # 应用入口（端口 8001）
│   └── routers.py                # /upload（文件上传）、/query（知识查询）
├── cli/
│   ├── crawl_cli.py              # 网络爬虫 CLI
│   └── upload_cli.py             # 文件上传 CLI
├── config/
│   └── settings.py               # 配置（ChromaDB、嵌入模型、LLM 模型）
├── repositories/
│   ├── file_repository.py        # 文件元数据存储（JSON）
│   └── vector_store_respository.py  # ChromaDB 向量存储（嵌入、检索、去重）
├── schemas/
│   └── schema.py                 # 请求/响应模型
├── services/
│   ├── retrieval_service.py      # 多路检索服务（向量检索 + 关键词检索 + 重排序）
│   ├── query_service.py          # LLM 问答生成（基于检索结果生成自然语言回答）
│   ├── crawler/
│   │   ├── client.py             # 爬虫客户端
│   │   └── parser.py             # HTML → Markdown 解析器
│   └── ingestion/
│       └── ingestion_processor.py # 文档摄入（加载 → 分块 → 向量化 → 存储）
├── utils/
│   ├── markdown_utils.py         # Markdown 工具（从多个 MD 文件提取标题、路径）
│   └── text_utils.py             # 文本工具（非法字符清洗）
└── data/
    └── crawl/                     # 爬虫抓取的 Markdown 知识文档（500+ 篇技术文档）
```

### 3.2 多路检索流程

```
用户问题 → RetrievalService.retrieval()
  ├── 路线1: 向量检索（ChromaDB + Sentence-Transformer 嵌入相似度）
  └── 路线2: 关键词检索（Jieba 分词 + 精确匹配）
       ↓ 合并 & 去重
       ↓ 重排序（cosine_similarity 语义重打分）
       ↓ 长文档分块处理（RecursiveCharacterTextSplitter）
       ↓ Top-K 文档
       ↓ QueryService.generate_answer()（LLM 基于检索上下文生成回答）
```

### 3.3 文档摄入流程

```
文件上传 → IngestionProcessor.ingest_file()
  → TextLoader 加载
  → RecursiveCharacterTextSplitter 分块（chunk_size + overlap）
  → ChromaDB 去重检查（MD5 + 内容哈希）
  → Sentence-Transformer 嵌入向量化
  → ChromaDB 向量存储
```

---

## 四、前端 — Agent Web UI (`front/agent_web_ui/`)

### 4.1 技术栈
- Vue 3 + Vite
- Element Plus UI 组件库
- marked (Markdown 渲染)
- SSE (EventSource) 流式对话

### 4.2 功能特性
- **登录系统**: 用户名/密码登录（测试用户 root1/root2/root3）
- **多会话管理**: 新建/切换对话（Ctrl+K 快捷键），侧边栏展示历史会话
- **流式对话**: 基于 SSE 实时显示 Assistant 回答（支持 Markdown 渲染）
- **推理过程展示**: 可折叠的推理过程区域（THINKING 事件）和系统流程区域（PROCESS 事件）
- **功能导航**: 知识库、联网搜索、服务站查询快捷入口
- **响应式布局**: 可收缩侧边栏 + 自适应主区域

---

## 五、前端 — 知识平台管理 UI (`front/knowlege_platform_ui/`)

### 5.1 技术栈
- Vue 3 + Vite + Vue Router
- Element Plus UI 组件库
- Axios 网络请求
- marked (Markdown 渲染)

### 5.2 功能特性
- **知识库管理页面** (`/knowledge`): 文件拖拽上传、上传进度展示、上传历史记录
- **智能问答页面** (`/chat`): 基于知识库的对话界面，支持快捷提问、消息历史
- **布局**: 侧边栏菜单（知识库管理 + 智能问答）+ 面包屑导航 + 页面过渡动画

---

## 六、数据存储

| 存储 | 用途 | 技术 |
|------|------|------|
| MySQL | 服务站信息（repair_shops 表：名称、地址、经纬度、电话、品牌、评分等） | PyMySQL + DBUtils 连接池 |
| ChromaDB | 知识文档向量存储（嵌入 + 相似度检索） | Sentence-Transformer all-MiniLM-L6-v2 |
| JSON 文件 | 用户会话历史 | 本地文件系统 (`session_data/`) |
| 文件系统 | 知识文档原始文件 + 爬虫抓取数据 | Markdown 格式 |

---

## 七、外部服务集成

| 服务 | 集成方式 | 用途 |
|------|----------|------|
| 硅基流动 API | OpenAI SDK | 主调度模型 (Qwen3-32B) |
| 阿里百炼 API | OpenAI SDK + MCP | 子任务模型 (qwen3-max) + 联网搜索 |
| 百度地图 MCP | MCP SSE/HTTP 协议 | 地理编码、POI 搜索、路线规划、导航链接生成 |
| STUN | 第三方库 | 获取公网 IP 用于位置定位 |

---

## 八、项目特点总结

1. **多智能体协同**: 基于 OpenAI Agents SDK 实现"调度-执行"分离架构，Orchestrator 负责任务分发，Technical Agent 和 Service Agent 分别专注技术与服务领域
2. **Agents as Tools 模式**: 子 Agent 被封装为 function_tool 供 Orchestrator 调用，形成可组合的智能体能力
3. **双模型策略**: 调度使用 Qwen3-32B（通用模型），子任务使用 qwen3-max（更强模型），平衡性能与成本
4. **MCP 协议集成**: 通过 Model Context Protocol 标准化接入百度地图、联网搜索等外部工具
5. **多路知识检索**: 向量检索 + 关键词检索 + 语义重排序的三阶段检索策略
6. **SSE 流式协议**: 自定义 `THINKING/PROCESS/ANSWER` 三通道流式响应，前端分区域渲染
7. **模块化工程**: 清晰的四层架构（API → Service → Infrastructure → Repository），易于扩展和维护

---

## 九、开发环境与启动

### 后端启动
```bash
# ITS App (端口 8000)
cd backend/app
python -m api.main

# Knowledge 知识库服务 (端口 8001)
cd backend/knowledge
python -m api.main
```

### 前端启动
```bash
# Agent Web UI (对话界面)
cd front/agent_web_ui
npm run dev

# 知识平台管理 UI
cd front/knowlege_platform_ui
npm run dev
```

### 环境变量配置
后端通过 `.env` 文件配置所有敏感信息，包括 API Key、数据库连接、模型名称等（参考 `backend/app/config/settings.py`）。
