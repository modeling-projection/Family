# Family Simulation AI - 赛博养娃

基于 Multi-Agent 的家庭互动与儿童成长路径模拟系统

## 项目结构

```
Family/
├── backend/                    # Python FastAPI 后端
│   ├── app/
│   │   ├── api/              # API 路由
│   │   │   ├── families.py   # 家庭管理 API
│   │   │   ├── simulation.py  # 模拟推演 API
│   │   │   └── reports.py     # 报告 API
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   ├── domain/            # 领域模型（DDD）
│   │   │   ├── family/        # 家庭限界上下文
│   │   │   │   ├── entities.py
│   │   │   │   ├── value_objects.py
│   │   │   │   └── events.py
│   │   │   ├── simulation/   # 模拟推演限界上下文
│   │   │   │   ├── entities.py
│   │   │   │   ├── services.py
│   │   │   │   └── events.py
│   │   │   └── memory/        # 记忆限界上下文
│   │   │       ├── short_term.py
│   │   │       └── long_term.py
│   │   ├── agents/            # Agent 系统
│   │   │   ├── base.py        # Base Agent
│   │   │   ├── director.py    # Director Agent
│   │   │   ├── characters/    # 角色 Agents
│   │   │   │   ├── father.py
│   │   │   │   ├── mother.py
│   │   │   │   ├── child.py
│   │   │   │   └── environment.py
│   │   │   └── evaluator.py   # Evaluator Agent
│   │   ├── memory/            # 记忆系统
│   │   │   ├── short_term.py  # Redis 短期记忆
│   │   │   └── long_term.py   # 向量数据库长期记忆
│   │   ├── services/          # 应用服务
│   │   │   ├── simulation_service.py
│   │   │   └── report_service.py
│   │   └── infrastructure/   # 基础设施
│   │       ├── database.py
│   │       ├── cache.py
│   │       └── vector_store.py
│   ├── main.py                # 应用入口
│   ├── requirements.txt
│   └── pyproject.toml
│
├── frontend/                  # React/Next.js 前端
│   ├── src/
│   │   ├── components/       # UI 组件
│   │   │   ├── family/       # 家庭建模组件
│   │   │   ├── simulation/  # 模拟推演组件
│   │   │   └── reports/     # 报告组件
│   │   ├── hooks/            # 自定义 Hooks
│   │   ├── services/        # API 服务
│   │   ├── stores/           # 状态管理
│   │   └── types/           # TypeScript 类型
│   ├── package.json
│   └── tailwind.config.js
│
└── docs/                     # 文档
    ├── ADR/                  # 架构决策记录
    └── api/                  # API 文档
```

## 快速开始

### 后端启动

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env  # 配置环境变量
python -m uvicorn main:app --reload
```

### 前端启动

```bash
cd frontend
npm install
npm run dev
```

## 技术栈

- **后端**: Python 3.11+, FastAPI, LangGraph, PostgreSQL, Redis
- **前端**: Next.js 14, React, TypeScript, Tailwind CSS
- **AI**: OpenAI GPT-4o / Claude 3.5 / DeepSeek
- **向量数据库**: Milvus / ChromaDB
