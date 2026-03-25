# 赛博养娃 (Family Simulation AI) - 技术架构设计

## 一、 系统总体架构 (System Overview)

本系统是一个基于多智能体协同 (Multi-Agent System) 和大语言模型 (LLM) 的教育沙盘演练平台。系统采用分层架构设计，将 AI 推理能力、业务状态管理、长期记忆存储和前端交互进行解耦集成。

```mermaid
graph TD
    UI[客户端交互层 Client/Web] --> API[网关与业务层 API Gateway]
    
    subgraph Core Engine [核心推演引擎 Sandbox Engine]
        API --> Director[Director Agent 导演/协调器]
        Director --> AgentNode[多智能体网络 Agent Network]
        Director --> StateManager[状态与数值引擎 State Manager]
        Director --> Evaluator[总结评估器 Evaluator]
    end
    
    subgraph Agent System [多智能体系统]
        AgentNode --> Father[Father Agent]
        AgentNode --> Mother[Mother Agent]
        AgentNode --> Child[Child Agent]
        AgentNode --> Env[Environment/Event Agent]
    end
    
    subgraph Data & Memory [记忆与数据层]
        Father <--> Memory[大语言模型与记忆库]
        Mother <--> Memory
        Child <--> Memory
        Memory --> VectorDB[(向量数据库 Vector DB - 情节记忆)]
        Memory --> Redis[(Redis - 对话上下文缓存)]
        StateManager --> RDB[(关系型数据库 RDB - 状态/数值属性)]
    end
```

---

## 二、 系统模块拆解与职责

### 1. 客户端交互层 (Client UI)
*   **家庭建模台**: 收集父母性格（通过表单或测试问卷）、教育理念倾向、孩子基础属性（如起步阶段的敏锐度、活泼度）。
*   **沙盘推演面板**: 以“时间线（Timeline）”的形式展示事件节点，可视化展示 Agent 间的对话与互动记录。
*   **数据大屏（状态监控）**: 雷达图展示孩子当期心理状态数值（自信心/安全感/自驱力/叛逆度等）。
*   **育儿报告产出**: 每一轮重要推演结束后的结构化报告呈现。

### 2. 核心推演引擎 (Sandbox Engine - Controller 层)
*   **Director Agent (导演/场控)**: 
    *   负责事件的分发（从剧本库抽取事件触发互动）。
    *   控制对话的轮次（限制在合理回合内，避免 Agent 无限死循环）。
    *   判断当前事件节点是否完结。
*   **状态引擎 (State Engine)**: 
    *   管理孩子的数值面板。
    *   接收 Evaluator 处理后的数值微积分，更新当前状态存入数据库。
    *   生成更新后的系统提示词 (System Prompt)，供下一轮循环使用。
*   **Evaluator (评估器)**: 
    *   监控每次互动的文本记录，使用独立 LLM (如采用特定 Prompt) 分析事件的影响。
    *    输出数值上的变化规律（如打骂导致：自尊 -2，叛逆 +3）以及状态描述。

### 3. 多智能体系统 (Multi-Agent System)
*   **Character Agents (人物节点)**:
    *   **Child Agent**: 具备“成长性”的动态 Agent。随着时间推移，基于状态引擎下发的最新 Prompt 作为核心人格（比如“由于上周期遭遇父母忽视，目前表现为性格孤僻和敏感”）。
    *   **Parent Agents (父母)**: 用户数字分身或预设模板。依据用户设定的策略执行动作，对孩子的反馈做出回应。
    *   **Environment Agent (环境)**: 负责提供上下文，如老师的反馈评价、同辈的欺凌或诱惑事件。

### 4. 记忆层与持久化 (Memory & Persistence)
*   **状态记忆 (State Memory)**: 关系型数据库存储（PostgreSQL/MySQL），记录随时间变化的显性数值与层级属性。
*   **短期上下文记忆 (Short-term Context)**: 随推演记录保存在会话缓存中（如 Redis），维持当前事件多轮对话的连贯性。
*   **情节与长期记忆 (Episodic LTM)**: 向量数据库（Milvus/ChromaDB）。随着孩子长到 10 岁，若发生了类似 3 岁的事件，Agent 会从向量库检索出历史记忆：“妈妈曾在我小时候也这样吼过我...”，并在 Prompt 中触发旧事件联想。

---

## 三、 技术栈选型建议

| 模块类别 | 推荐技术/工具 | 选型理由 |
| :--- | :--- | :--- |
| **基础 LLM** | GPT-4o / Claude 3.5 Sonnet | 高情商及卓越的角色扮演 (Role-play) 能力，逻辑链条稳定，避免推演崩塌。可采用国产大模型 (如 Kimi/DeepSeek-V3) 作为平替。 |
| **Agent 框架** | LangGraph / CrewAI / AutoGen | **LangGraph** 提供极强的可控图状流转和循环管理，非常适合“回合制”的状态机控制；CrewAI 适合定义角色分工；建议主控使用 LangGraph 连接大语言模型。 |
| **后端框架** | Python (FastAPI) | AI 与 Agent 生态最好，可无缝对接各类库。协程支持也适应多 Agent 异步交互。 |
| **记忆系统** | Mem0 / Zep 或自研 ChromaDB | 提供完整的长期上下文检索、实体抽取、对话摘要和向量召回支持。 |
| **状态/业务存储** | PostgreSQL + Redis | 存储剧本、家庭状态、Timeline 数据结构以及短期高频上下文。 |
| **前端交互** | React / Next.js / Vue3 + Tailwind | 构建现代化的数据罗盘和聊天时间线流。 |

---

## 四、 核心数据流控制流程 (数据循环机制)

一个标准的**“事件触发 -> 推演 -> 结果结算”**流如下：

1. **[触发] - 剧本投放**: Director 引擎抽取一个时间节点事件（例如：5岁，孩子在幼儿园因为抢玩具打了同学）。
2. **[上下文挂载]**: 系统调取该家庭的配置参数、孩子的当前数值面板、该事件涉及的历史相似记忆。
3. **[Prompt 生成]**: 动态组装 Parent Agent 和 Child Agent 的 System Prompts。
4. **[推演回合]**:
   * Parent Agent（代表用户策略，或由 AI 根据设定的父母性格代管）做出第一轮应对。
   * Child Agent 根据输入、性格数值和记忆，给出反应。
   * ...（循环进行 3-5 轮）
5. **[中断与评估]**: 达到回合限制，Director 切断对话流水。调用 Evaluator 分析对话全貌。
6. **[状态结算]**: Evaluator 产生 JSON 报告：“情绪发泄完毕，但对父母产生抗拒情绪。叛逆度 +2，沟通意愿 -1”。
7. **[数值与记忆入库]**: 更新 Child 的数值数据库，将此次经典冲突归档至向量记忆层。
8. **[UI 展示]**: 前端展示完整推演过程，更新雷达图。

---

## 五、 关键难点与解法 (Key Technical Challenges & Solutions)

### 1. 幻觉与偏离预设人格 (Agent Drifting)
**问题**: 在多轮深层交互后，Agent 容易忘记本身的“人设”，或者孩子 Agent 突然显露出成年人的说话语气。
**解法**:
   * 采用固定的多阶 Prompt 结构。
   * **强心跳机制**: 在每一论对话的外部干预，从状态引擎中将当前的人格特征直接追加到每一句的末尾：“*(内心独白：我现在5岁，我感到非常无助和恐惧)*”。

### 2. 长时间线模拟的性能与成本 (Simulation Cost)
**问题**: 完整模拟几万天的对话是不现实也极其烧钱的。
**解法**:
   * 实施**跳跃式沙盘引擎 (Time-Jump Engine)**。系统仅在特定里程碑或重要冲突事件（如升学、重大家庭变故、典型的青春期事件）触发 Agent 详细交互对撞。
   * 日常生活采用宏观总结模式，直接通过公式/LLM 一键演化半年或一年的整体数值变化，节约 API 资源。

### 3. 多分支策略对比的可维护性 (Sandbox Branching)
**问题**: 父母希望对比“从小严厉”和“从小自由”的两种打法，数据状态很容易冲突。
**解法**:
   * 参考 Git 的架构设计。推演状态必须可快照（Snapshot）和分支（Fork）。
   * 数据库层面引入 `Sim_Session_ID` 和 `Parent_Commit_ID` 以支持平行宇宙推断，保障任何一个关键节点都可以拉出副本重跑。
