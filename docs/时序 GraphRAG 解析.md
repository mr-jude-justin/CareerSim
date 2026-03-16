# 时序 GraphRAG 深度解析

> MiroFish 的核心技术
> 在 CareerSim 中的应用价值

---

## 🎯 什么是 GraphRAG？

### 先理解 RAG

**RAG = Retrieval-Augmented Generation（检索增强生成）**

```
传统 LLM 的问题：
- 知识截止于训练数据
- 不知道你的私有数据
- 会"幻觉"（胡说八道）

RAG 的解决方案：
1. 把外部数据存成向量数据库
2. 用户提问时，先检索相关数据
3. 把检索结果 + 问题一起给 LLM
4. LLM 基于真实数据回答

示例：
用户问："公司去年营收多少？"
→ 检索：找到财报文档
→ 生成："根据 2025 财报，公司营收 XXX 亿"
```

---

### GraphRAG = Graph + RAG

**GraphRAG 用知识图谱替代向量数据库**

```
向量 RAG：
文档 → 向量 → 相似度检索

GraphRAG：
文档 → 知识图谱（实体 + 关系） → 图遍历检索
```

**为什么用图谱？**

| 维度 | 向量 RAG | GraphRAG |
|------|---------|---------|
| **检索方式** | 相似度匹配 | 关系遍历 |
| **优势** | 语义相似 | 关联推理 |
| **缺点** | 丢失结构信息 | 构建成本高 |
| **适用** | 文档问答 | 复杂关系分析 |

**示例：**

```
用户问："张三的工作会受到 AI 冲击吗？"

向量 RAG：
- 找与"张三"+"AI 冲击"相似的文档
- 可能找到不相关的"AI 技术介绍"

GraphRAG：
- 张三 → (职业) → 软件工程师 → (AI 暴露度) → 高
- 张三 → (技能) → Python → (可自动化) → 是
- 推理：张三的工作会受到 AI 冲击
```

---

## ⏰ 时序 GraphRAG 是什么？

### 核心创新

**时序 GraphRAG = 知识图谱 + 时间维度**

```
传统图谱：
张三 --(职业)--> 软件工程师
        ↓
    (静态关系)

时序图谱：
张三 --(2020-2023, 职业)--> 初级工程师
        --(2023-2025, 职业)--> 高级工程师
        --(2025-, 职业)--> 架构师
            ↓
        (动态演化)
```

---

### MiroFish 如何使用时序 GraphRAG？

**场景：舆情演化模拟**

```
种子事件（T=0）：
"某高校发布新政策"

智能体记忆（随时间累积）：
T=0: 用户 A 看到帖子
T=10min: 用户 A 点赞
T=30min: 用户 A 评论"支持"
T=1h: 用户 A 转发
T=1d: 用户 A 再次评论" reconsider..."

图谱演化：
事件 --(T=0)--> 用户 A --(T=10min)--> 点赞
                          --(T=30min)--> 评论
                          --(T=1h)--> 转发
                          --(T=1d)--> 再次评论
```

**为什么需要时序？**

```
1. 记忆是有时间顺序的
   - 先看到帖子 → 再点赞 → 再评论
   
2. 记忆会随时间衰减
   - 刚看到的事件影响大
   - 久了就忘了

3. 行为有因果关系
   - 因为看到了负面评论 → 所以改变态度

4. 预测需要历史轨迹
   - 过去的行为模式 → 预测未来行为
```

---

## 🏗️ 时序 GraphRAG 技术架构

### 核心组件

```
┌─────────────────────────────────────────────────────────┐
│                  时序 GraphRAG                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ① 时序知识图谱                                         │
│  ├── 节点：实体（人/事件/内容）                        │
│  ├── 边：关系（参与/影响/引用）                        │
│  └── 时间戳：每个节点/边都有时间属性                  │
│                                                         │
│  ② 记忆系统                                             │
│  ├── 短期记忆：最近 N 条交互                           │
│  ├── 长期记忆：压缩存储的重要事件                      │
│  ├── 记忆衰减：随时间降低权重                          │
│  └── 记忆检索：基于时间 + 内容 + 关系                  │
│                                                         │
│  ③ 检索引擎                                             │
│  ├── 时间范围查询："过去 1 小时的事件"                │
│  ├── 关系遍历："A 影响了谁？"                         │
│  ├── 路径查询："事件如何传播到 B？"                   │
│  └── 时序模式："先...后..."                           │
│                                                         │
│  ④ LLM 集成                                             │
│  ├── 输入：检索到的时序图谱片段                       │
│  ├── Prompt：包含时间信息                             │
│  └── 输出：基于时间线的推理/预测                      │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

### 技术实现（MiroFish 可能的方式）

```python
# 时序图谱节点
class TemporalNode:
    entity_id: str
    entity_type: str  # 人/事件/内容
    properties: Dict
    created_at: datetime  # 创建时间
    updated_at: datetime  # 更新时间

# 时序图谱边
class TemporalEdge:
    source_id: str
    target_id: str
    relation_type: str  # 参与/影响/引用
    timestamp: datetime  # 关系发生时间
    weight: float  # 随时间衰减

# 记忆系统
class MemorySystem:
    def __init__(self):
        self.short_term = []  # 最近 N 条
        self.long_term = []   # 重要事件
        self.decay_rate = 0.95  # 衰减率
    
    def add(self, event):
        # 添加到短期记忆
        self.short_term.append(event)
        
        # 重要事件转入长期记忆
        if event.importance > threshold:
            self.long_term.append(event)
        
        # 衰减
        self.decay()
    
    def retrieve(self, query, time_range=None):
        # 基于时间范围检索
        if time_range:
            events = [e for e in self.short_term 
                     if e.timestamp in time_range]
        # 基于关系检索
        # 基于内容检索
        return events
```

---

## 🎯 在 CareerSim 中的应用

### CareerSim 为什么需要时序 GraphRAG？

**核心需求：**

```
职业发展是一个**时间序列过程**：

2020: 高中毕业 → 选择计算机专业
2024: 大学毕业 → 入职互联网公司
2026: 跳槽 → 薪资 +50%
2028: AI 冲击 → 部分工作被替代
2030: 学习新技能 → 转型 AI 工程师
...

每个决策都基于：
- 过去的经历（教育/工作经验）
- 当前的状态（技能/薪资/城市）
- 未来的预期（行业趋势/AI 风险）
```

---

### 应用场景

#### 场景 1：个人职业轨迹模拟

```
输入：
"18 岁，刚高考完，选什么专业？"

时序图谱：
2026: 高中毕业
      ↓ (选择)
2026-2030: 大学（专业 X）
      ↓ (就业)
2030: 第一份工作（职业 Y，城市 Z）
      ↓ (发展)
2030-2035: 职业路径模拟
      ↓ (AI 冲击)
2035: 状态评估

输出：
- 10 年职业轨迹
- 关键节点（跳槽/学习/转行）
- 薪资变化曲线
- AI 风险评估
```

**技术实现：**

```python
# 劳动者智能体的时序记忆
class WorkerMemory:
    education_history: List[Education]
    # [{school, major, start, end, degree}]
    
    work_history: List[Job]
    # [{company, position, start, end, salary}]
    
    skill_history: List[SkillChange]
    # [{skill, level, acquired_at, changed_at}]
    
    def get_career_path(self):
        # 返回完整职业轨迹
        return timeline
    
    def predict_future(self, scenario):
        # 基于历史预测未来
        # 考虑 AI 冲击等场景
        return future_path
```

---

#### 场景 2：技能演化追踪

```
技能不是静态的，而是随时间变化：

2020: 学习 Python（熟练度 0→0.3）
2021: 做项目（熟练度 0.3→0.6）
2022: 工作中使用（熟练度 0.6→0.8）
2023: 很少用（熟练度 0.8→0.7，技能折旧）
2024: AI 辅助编程（Python 价值下降）

时序 GraphRAG 可以：
- 追踪技能获取时间
- 追踪技能使用情况
- 追踪技能折旧
- 追踪外部冲击（AI 技术）
```

**技术实现：**

```python
class SkillTimeline:
    skill_name: str
    changes: List[SkillChange]
    
class SkillChange:
    timestamp: datetime
    old_level: float
    new_level: float
    reason: str  # "学习"/"使用"/"折旧"/"AI 冲击"
    
# 查询
skill_history = worker.get_skill_timeline("Python")
# 输出：
# 2020: 0 → 0.3 (学习)
# 2021: 0.3 → 0.6 (项目)
# 2022: 0.6 → 0.8 (工作)
# 2023: 0.8 → 0.7 (折旧)
# 2024: 0.7 → 0.5 (AI 冲击)
```

---

#### 场景 3：城市人才流动

```
人才流动是时间序列过程：

2020: 大学毕业 → 北京（追求机会）
2022: 买房压力大 → 考虑离开
2023: 杭州 offer → 跳槽
2024: 杭州定居 → 生活质量提升

时序图谱：
人 --(2020, 迁徙)--> 北京
   --(2022, 考虑离开)--> [心理状态]
   --(2023, 迁徙)--> 杭州
   --(2024, 定居)--> 杭州
```

**技术实现：**

```python
class MigrationHistory:
    person_id: str
    moves: List[Move]
    
class Move:
    timestamp: datetime
    from_city: str
    to_city: str
    reason: str  # "工作"/"房价"/"家庭"
    salary_change: float
```

---

#### 场景 4：AI 冲击的时序分析

```
AI 冲击不是一蹴而就，而是渐进过程：

2024: GPT-4 → 部分文案工作被替代
2025: GPT-5 → 初级编程被替代
2026: 多模态 AI → 设计工作被冲击
2027: 具身智能 → 蓝领工作被影响

时序 GraphRAG 可以：
- 记录每次 AI 技术进步
- 记录受影响的职业
- 追踪从业者应对策略
- 预测下一波冲击
```

---

### 与 MiroFish 的对比

| 维度 | MiroFish（舆情） | CareerSim（职业） |
|------|----------------|-----------------|
| **时间尺度** | 分钟/小时/天 | 月/年/十年 |
| **关键事件** | 发帖/评论/转发 | 跳槽/学习/迁徙 |
| **记忆重点** | 情绪/态度变化 | 技能/经验积累 |
| **预测目标** | 舆情走向 | 职业发展 |
| **图谱复杂度** | 高（百万智能体） | 中（10 万智能体） |

---

## 🛠️ 技术选型

### 方案 1：使用 Zep（MiroFish 选择）

**Zep Cloud：** https://www.getzep.com/

```
优点：
- 专为 LLM 记忆设计
- 支持时序记忆
- 有图谱功能
- 托管服务（易用）

缺点：
- 付费（免费额度有限）
- 定制性受限
- 依赖外部服务
```

**适用：** 快速原型，预算充足

---

### 方案 2：使用 Neo4j + 时间插件

```
优点：
- 成熟的图数据库
- 支持时间属性
- 查询强大（Cypher）
- 开源免费

缺点：
- 需要自己部署
- 学习曲线陡
- 与 LLM 集成需自己实现
```

**适用：** 长期项目，需要定制

---

### 方案 3：SQLite + 网络库（推荐）⭐

```python
# 用 SQLite 存储时序数据
# 用 NetworkX 处理图谱关系

import sqlite3
import networkx as nx

# SQLite 存储事件
conn = sqlite3.connect('career_sim.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    agent_id TEXT,
    event_type TEXT,
    event_data JSON,
    timestamp DATETIME
)
''')

# NetworkX 构建关系图
G = nx.DiGraph()
G.add_node("worker_001", type="worker")
G.add_node("company_001", type="company")
G.add_edge("worker_001", "company_001", 
           relation="employed_at",
           start_date="2024-01-01",
           salary=20000)
```

**优点：**
- ✅ 轻量级
- ✅ 易部署
- ✅ Python 生态好
- ✅ 适合 10 万级智能体

**缺点：**
- ❌ 大规模性能不如专业图数据库
- ❌ 查询需要自己优化

**适用：** 你的项目（高中生，快速迭代）⭐

---

## 💡 我的建议

### CareerSim 需要时序 GraphRAG 吗？

**答案：需要，但可以简化实现！** ⭐

---

### 为什么需要？

```
1. 职业发展是时间序列过程
   - 教育 → 工作 → 跳槽 → 退休
   
2. 决策依赖历史
   - 过去的技能决定现在能做什么
   - 过去的经验影响未来选择
   
3. 预测需要轨迹
   - 不是预测"点"，是预测"线"
   
4. 因果推理
   - 因为 2025 年学习了 AI → 所以 2028 年没被替代
```

---

### 如何简化？

**MVP 阶段（第 1-4 周）：**

```python
# 简化版时序记忆
class SimpleMemory:
    def __init__(self):
        self.events = []  # 按时间排序的事件列表
    
    def add(self, event):
        self.events.append(event)
        self.events.sort(key=lambda x: x.timestamp)
    
    def get_history(self, start=None, end=None):
        # 按时间范围检索
        return [e for e in self.events 
                if (not start or e.timestamp >= start)
                and (not end or e.timestamp <= end)]
```

**不需要：**
- ❌ 复杂的图谱数据库
- ❌ 完整的 GraphRAG 系统
- ❌ 实时记忆衰减

**需要：**
- ✅ 事件按时间排序
- ✅ 能查询历史
- ✅ 能追踪状态变化

---

### 进阶阶段（第 5-8 周）：

```python
# 加入简单图谱关系
import networkx as nx

class CareerGraph:
    def __init__(self):
        self.G = nx.DiGraph()
        self.memories = {}  # agent_id -> SimpleMemory
    
    def add_worker(self, worker_id, profile):
        self.G.add_node(worker_id, type="worker", **profile)
        self.memories[worker_id] = SimpleMemory()
    
    def add_job(self, worker_id, company_id, start_date, salary):
        self.G.add_edge(worker_id, company_id,
                       relation="employed_at",
                       start_date=start_date,
                       salary=salary)
        # 记录到记忆
        self.memories[worker_id].add({
            "type": "job_change",
            "timestamp": start_date,
            "company": company_id,
            "salary": salary
        })
    
    def get_career_path(self, worker_id):
        # 获取职业轨迹
        return self.memories[worker_id].get_history()
```

---

## 🚀 行动计划

### 第 1 步：理解概念（今天）

- [x] 阅读这个文档
- [ ] 画一个时序图谱示例
- [ ] 想一个 CareerSim 的使用场景

### 第 2 步：简单实现（第 1 周）

- [ ] 实现 SimpleMemory 类
- [ ] 测试事件添加/查询
- [ ] 集成到智能体

### 第 3 步：图谱增强（第 2-3 周）

- [ ] 学习 NetworkX 基础
- [ ] 构建职业关系图
- [ ] 实现轨迹查询

### 第 4 步：LLM 集成（第 4 周）

- [ ] 用检索到的历史生成报告
- [ ] 测试 LLM 决策
- [ ] 优化 Prompt

---

## 📚 学习资源

### GraphRAG

- Microsoft GraphRAG: https://github.com/microsoft/graphrag
- 论文：《From Local to Global: A Graph RAG Approach to Query-Focused Summarization》

### 时序图谱

- 论文：《Temporal Knowledge Graphs: Concepts, Models, and Applications》
- Neo4j 时间插件：https://neo4j.com/docs/cypher-manual/current/values-and-types/temporal/

### Zep（记忆系统）

- 文档：https://docs.getzep.com/
- GitHub: https://github.com/getzep/zep

---

## 💬 总结

### 时序 GraphRAG 是什么？

```
知识图谱 + 时间维度 + 记忆系统

用于：
- 存储带时间戳的事件
- 追踪状态演化
- 基于历史推理未来
```

### 在 CareerSim 中有用吗？

**非常有用！** ⭐⭐⭐⭐⭐

```
- 追踪职业发展轨迹
- 记录技能演化
- 支持因果推理
- 生成个性化建议
```

### 需要复杂实现吗？

**不需要！** 可以从简：

```
MVP: 事件列表 + 时间排序
进阶：NetworkX 图谱
后期：Neo4j/Zep（如果需要）
```

---

**现在理解了吗？** 还有什么疑问？🐾

我可以帮你：
1. 画一个 CareerSim 的时序图谱示例
2. 写 SimpleMemory 的实现代码
3. 设计智能体的记忆系统

想从哪个开始？
