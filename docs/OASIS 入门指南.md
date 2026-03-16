# OASIS 入门指南

> Open Agent Social Interaction Simulations
> 开放智能体社会交互模拟系统

---

## 🏝️ OASIS 是什么

### 一句话定义

```
OASIS = 一个可以模拟 100 万 + 智能体社交行为的开源框架
```

### 官方信息

| 项目 | 信息 |
|------|------|
| **全称** | Open Agent Social Interaction Simulations |
| **GitHub** | https://github.com/camel-ai/oasis |
| **论文** | https://arxiv.org/abs/2411.11581 |
| **文档** | https://docs.oasis.camel-ai.org/ |
| **组织** | CAMEL-AI |
| **许可证** | Apache 2.0 |
| **发布时间** | 2024 年 11 月 |

---

## 🎯 OASIS 能做什么

### 核心能力

```
模拟社交媒体平台（如 Twitter/Reddit）上的用户行为：
- 发帖
- 评论
- 点赞/点踩
- 关注/取关
- 转发/引用
- 搜索
- ... 共 23 种动作
```

### 模拟规模

```
✅ 支持 100 万 + 智能体同时模拟
✅ 千万级交互事件
✅ 分布式架构
✅ 高性能数据库
```

### 典型应用场景

| 场景 | 描述 | 价值 |
|------|------|------|
| **舆情分析** | 模拟政策发布后的舆论反应 | 政府决策支持 |
| **信息传播** | 研究假新闻如何扩散 | 社交媒体治理 |
| **群体极化** | 观察群体如何走向极端 | 社会学研究 |
| **从众行为** | 研究羊群效应 | 经济学/心理学 |
| **产品测试** | 模拟新功能上线效果 | 企业决策 |

---

## 🏗️ OASIS 核心架构

### 三大核心组件

```
┌─────────────────────────────────────────────────────────┐
│                      OASIS                              │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ① Agent Graph（智能体图谱）                            │
│  ├── 节点：智能体（带人设、记忆、状态）                 │
│  ├── 边：社会关系（关注、好友）                        │
│  └── 属性：兴趣标签、影响力分数                        │
│                                                         │
│  ② Environment（环境）                                  │
│  ├── 平台类型：Reddit/Twitter 配置                      │
│  ├── 数据库：SQLite/PostgreSQL                         │
│  ├── 内容池：帖子、评论                                │
│  └── 算法：推荐系统、热度计算                          │
│                                                         │
│  ③ Action System（动作系统）                            │
│  ├── 社交动作：关注、拉黑、私信                        │
│  ├── 内容动作：发帖、评论、转发                        │
│  ├── 反馈动作：点赞、点踩                              │
│  └── 探索动作：搜索、刷新、趋势                        │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🤖 智能体（Agent）详解

### 智能体是什么

```
智能体 = 模拟的"人"

每个智能体有：
- 人设（Profile）：年龄、职业、兴趣、性格
- 记忆（Memory）：历史行为、看到的内容
- 状态（State）：当前情绪、关注列表
- 决策能力（LLM）：决定下一步做什么
```

### 智能体人设示例

```json
{
  "user_id": "user_001",
  "name": "张三",
  "age": 25,
  "occupation": "软件工程师",
  "location": "北京",
  "interests": ["编程", "AI", "篮球"],
  "personality": {
    "openness": 0.8,
    "extroversion": 0.6,
    "political_view": "moderate"
  },
  "bio": "一个热爱技术的程序员，关注 AI 发展"
}
```

### 智能体如何决策

```
传统方式（硬编码）：
if post.topic in agent.interests:
    agent.like(post)

OASIS 方式（LLM 决策）：
prompt = f"""
你是{agent.name}，{agent.age}岁，{agent.occupation}。
你看到了这个帖子：{post.content}
你会点赞/评论/转发吗？为什么？
"""
decision = llm.generate(prompt)
```

---

## 🎮 动作系统（Action System）

### 23 种可用动作

| 类别 | 动作 | 说明 |
|------|------|------|
| **内容创作** | CREATE_POST | 发新帖 |
| | CREATE_COMMENT | 发表评论 |
| | REPOST | 转发 |
| | QUOTE | 引用转发 |
| **反馈** | LIKE_POST | 点赞帖子 |
| | DISLIKE_POST | 点踩帖子 |
| | LIKE_COMMENT | 点赞评论 |
| | DISLIKE_COMMENT | 点踩评论 |
| **社交** | FOLLOW | 关注用户 |
| | MUTE | 拉黑用户 |
| | REPORT | 举报 |
| **探索** | SEARCH_POSTS | 搜索帖子 |
| | SEARCH_USER | 搜索用户 |
| | TREND | 查看趋势 |
| | REFRESH | 刷新信息流 |
| | DO_NOTHING | 什么都不做 |
| ... | ... | 还有 8 种动作 |

---

## 🌐 平台类型

### 支持的平台

| 平台 | 说明 | 特点 |
|------|------|------|
| **Reddit** | 论坛式讨论 | 主题驱动，评论嵌套 |
| **Twitter** | 微博客 | 短内容，转发链 |
| **可扩展** | 自定义平台 | 如：职业发展平台 ⭐ |

### 平台配置示例

```python
from oasis import DefaultPlatformType

# 使用 Reddit 风格
env = oasis.make(
    agent_graph=agent_graph,
    platform=DefaultPlatformType.REDDIT,
    database_path="./reddit_simulation.db",
)

# 使用 Twitter 风格
env = oasis.make(
    agent_graph=agent_graph,
    platform=DefaultPlatformType.TWITTER,
    database_path="./twitter_simulation.db",
)

# 自定义平台（你的 CareerSim）
env = oasis.make(
    agent_graph=agent_graph,
    platform=CustomCareerPlatform(),  # 你定义的
    database_path="./career_simulation.db",
)
```

---

## 💻 快速开始

### 第 1 步：安装

```bash
# 方法 1：从 PyPI 安装
pip install camel-oasis

# 方法 2：从 GitHub 安装
pip install git+https://github.com/camel-ai/oasis.git

# 检查安装
python -c "import oasis; print(oasis.__version__)"
```

### 第 2 步：准备环境

```bash
# 设置 API Key（需要 LLM）
export OPENAI_API_KEY="your-api-key-here"

# 或使用阿里云
export LLM_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export LLM_API_KEY="your-aliyun-key"
export LLM_MODEL_NAME="qwen-plus"
```

### 第 3 步：准备智能体数据

```json
// data/user_data_10.json
[
  {
    "user_id": "user_001",
    "name": "张三",
    "age": 25,
    "occupation": "工程师",
    "interests": ["技术", "AI"]
  },
  {
    "user_id": "user_002",
    "name": "李四",
    "age": 30,
    "occupation": "产品经理",
    "interests": ["产品", "管理"]
  }
  // ... 更多用户
]
```

### 第 4 步：运行模拟

```python
import asyncio
from camel.models import ModelFactory
from camel.types import ModelPlatformType, ModelType
import oasis
from oasis import ActionType, LLMAction, ManualAction, generate_reddit_agent_graph

async def main():
    # 1. 创建 LLM 模型
    model = ModelFactory.create(
        model_platform=ModelPlatformType.OPENAI,
        model_type=ModelType.GPT_4O_MINI,
    )
    
    # 2. 定义可用动作
    available_actions = [
        ActionType.LIKE_POST,
        ActionType.CREATE_POST,
        ActionType.CREATE_COMMENT,
        ActionType.FOLLOW,
    ]
    
    # 3. 生成智能体图谱
    agent_graph = await generate_reddit_agent_graph(
        profile_path="./data/user_data_10.json",
        model=model,
        available_actions=available_actions,
    )
    
    # 4. 创建环境
    env = oasis.make(
        agent_graph=agent_graph,
        platform=oasis.DefaultPlatformType.REDDIT,
        database_path="./simulation.db",
    )
    
    # 5. 运行模拟
    await env.reset()
    
    # 注入种子事件（有人发了个帖子）
    actions = {
        agent_graph.get_agent(0): ManualAction(
            action_type=ActionType.CREATE_POST,
            action_args={"content": "AI 会替代程序员吗？"}
        )
    }
    await env.step(actions)
    
    # 其他智能体自主决策
    auto_actions = {
        agent: LLMAction()
        for _, agent in agent_graph.get_agents()
    }
    await env.step(auto_actions)
    
    # 查看结果
    posts = env.get_all_posts()
    for post in posts:
        print(f"帖子：{post.content}, 点赞：{post.likes}")
    
    await env.close()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 📊 运行流程

### 完整流程图

```
┌─────────────────────────────────────────────────────────┐
│                    OASIS 运行流程                       │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ① 初始化                                               │
│     加载智能体 → 创建图谱 → 配置环境                    │
│                                                         │
│  ② Reset（重置）                                        │
│     清空数据库 → 初始化状态 → 准备就绪                  │
│                                                         │
│  ③ Step（步进）                                         │
│     注入动作（手动） → LLM 决策（自动） → 执行 → 记录  │
│                                                         │
│  ④ 循环                                                 │
│     Step 1 → Step 2 → ... → Step N                     │
│                                                         │
│  ⑤ 分析                                                 │
│     查询数据库 → 统计分析 → 可视化                      │
│                                                         │
│  ⑥ 关闭                                                 │
│     保存数据 → 清理资源                                 │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 时间步（Time Step）概念

```
每个 Step = 模拟的一个时间单位

可以是：
- 1 分钟
- 1 小时
- 1 天
- 自定义

示例：
Step 1: T=0 分钟 - 有人发帖
Step 2: T=10 分钟 - 10 个人看到并点赞
Step 3: T=30 分钟 - 100 个人看到，5 个人评论
Step 4: T=60 分钟 - 1000 个人看到，开始转发
...
```

---

## 🔧 核心 API 详解

### 1. 创建智能体图谱

```python
from oasis import generate_reddit_agent_graph

agent_graph = await generate_reddit_agent_graph(
    profile_path="./data/users.json",  # 智能体人设文件
    model=llm_model,                    # LLM 模型
    available_actions=actions,          # 可用动作列表
)
```

### 2. 创建环境

```python
env = oasis.make(
    agent_graph=agent_graph,            # 智能体图谱
    platform=platform_type,             # 平台类型
    database_path="./sim.db",          # 数据库路径
)
```

### 3. 手动动作

```python
from oasis import ManualAction, ActionType

action = ManualAction(
    action_type=ActionType.CREATE_POST,
    action_args={"content": "Hello, world!"}
)
```

### 4. LLM 自动动作

```python
from oasis import LLMAction

# 智能体用 LLM 自主决定做什么
auto_action = LLMAction()
```

### 5. 执行动作

```python
# 单步执行
await env.step(actions)

# 多步循环
for i in range(100):
    actions = {agent: LLMAction() for agent in agents}
    await env.step(actions)
```

### 6. 查询结果

```python
# 获取所有帖子
posts = env.get_all_posts()

# 获取某个用户的活动
activities = env.get_user_activities(user_id)

# 统计信息
stats = env.get_statistics()
```

---

## 📚 数据库结构

### OASIS 使用的数据库表

```sql
-- 用户表
CREATE TABLE users (
    user_id TEXT PRIMARY KEY,
    name TEXT,
    age INTEGER,
    occupation TEXT,
    ...
);

-- 帖子表
CREATE TABLE posts (
    post_id INTEGER PRIMARY KEY,
    user_id TEXT,
    content TEXT,
    created_at TIMESTAMP,
    likes INTEGER,
    ...
);

-- 评论表
CREATE TABLE comments (
    comment_id INTEGER PRIMARY KEY,
    post_id INTEGER,
    user_id TEXT,
    content TEXT,
    created_at TIMESTAMP,
    ...
);

-- 动作历史表
CREATE TABLE actions (
    action_id INTEGER PRIMARY KEY,
    user_id TEXT,
    action_type TEXT,
    target_id TEXT,
    created_at TIMESTAMP,
    ...
);
```

---

## 🎯 如何用到你的项目

### CareerSim vs OASIS

| 组件 | OASIS（社交媒体） | CareerSim（职业发展） |
|------|-----------------|---------------------|
| **智能体** | 网民 | 劳动者/企业/学校 |
| **平台** | Reddit/Twitter | 就业市场 |
| **动作** | 发帖/评论/点赞 | 跳槽/招聘/学习 |
| **内容** | 帖子/评论 | 职位/简历 |
| **关系** | 关注/粉丝 | 雇佣/竞争 |
| **指标** | 点赞数/转发数 | 薪资/满意度 |

### 改造思路

```
1. 继承 OASIS 的 Agent 类
   class WorkerAgent(Agent):
       # 添加职业相关属性
       skills: List[Skill]
       salary: float
       city: str

2. 定义新动作
   class CareerActionType(Enum):
       JOB_HOP = "job_hop"        # 跳槽
       LEARN = "learn"            # 学习
       HIRE = "hire"              # 招聘
       FIRE = "fire"              # 裁员

3. 自定义环境
   class CareerEnvironment(Environment):
       # 就业市场逻辑
       def match_jobs(self): ...
       def determine_salary(self): ...

4. 运行模拟
   # 类似 OASIS，但模拟职业发展
```

---

## 📖 学习资源

### 官方资源

| 资源 | 链接 | 说明 |
|------|------|------|
| **GitHub** | https://github.com/camel-ai/oasis | 源码 + 示例 |
| **文档** | https://docs.oasis.camel-ai.org/ | API 文档 |
| **论文** | https://arxiv.org/abs/2411.11581 | 学术论文 |
| **Demo** | https://www.camel-ai.org/ | 在线演示 |

### 学习路径

```
第 1 天：安装 + 跑通示例
第 2-3 天：阅读文档，理解 API
第 4-5 天：阅读论文，理解原理
第 6-7 天：修改示例，尝试自定义
第 2 周：开始 CareerSim 设计
```

---

## 🚀 实践练习

### 练习 1：运行官方示例

```bash
# 1. 克隆仓库
git clone https://github.com/camel-ai/oasis
cd oasis

# 2. 安装依赖
pip install -e .

# 3. 运行示例
python examples/reddit_demo.py
```

### 练习 2：修改智能体人设

```python
# 创建你自己的用户数据
# data/career_users.json
[
  {
    "user_id": "worker_001",
    "name": "程序员小王",
    "age": 25,
    "occupation": "后端开发",
    "skills": ["Python", "Java"],
    "city": "北京"
  }
]
```

### 练习 3：添加新动作

```python
from oasis import ActionType

# 定义职业相关动作
class CareerActionType(ActionType):
    JOB_HOP = "job_hop"
    LEARN_SKILL = "learn_skill"
    APPLY_JOB = "apply_job"
```

---

## 💡 下一步

### 学完 OASIS 后

```
✅ 理解多智能体模拟原理
✅ 会用 OASIS API
✅ 知道如何扩展
✅ 准备开始 CareerSim 开发
```

### 立即行动

```bash
# 1. 安装 OASIS
pip install camel-oasis

# 2. 跑通示例
# 参考官方文档

# 3. 遇到问题
# 随时问我！
```

---

**创建日期：** 2026-03-16  
**适用对象：** CareerSim 项目初学者  
**前置知识：** Python 基础
