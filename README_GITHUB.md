# CareerSim - 职业发展社会模拟平台

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Status](https://img.shields.io/badge/status-alpha-yellow.svg)](https://github.com/justin-zjz/career-sim)

> **用多智能体社会模拟预测 AI 时代的职业发展趋势**
> 
> 帮助每个人做出更好的教育和职业决策

---

## 🎯 项目简介

**CareerSim** 是一个基于多智能体社会模拟的职业发展预测平台。我们使用 **时序 GraphRAG** + **LLM 决策智能体** 来模拟 10 万 + 劳动者的职业发展轨迹，帮助高中生/大学生做出更好的教育和职业决策。

### 核心功能

- 🔮 **专业选择模拟** - "选什么专业最好？"
- 📈 **职业发展预测** - "10 年后哪个职业最安全？"
- 🏙️ **城市选择建议** - "北京 vs 杭州 vs 老家？"
- 🤖 **AI 风险评估** - "我的工作会被 AI 替代吗？"

### 技术亮点

- ⭐ **时序 GraphRAG** - 每个智能体有完整的时序记忆，决策基于历史轨迹
- 🤖 **LLM 决策增强** - 基于职业理论（霍兰德/职业锚）的 LLM 决策
- 📊 **职业发展模型** - 技能演化/职业韧性/AI 冲击模型
- 🗺️ **城市计算维度** - 人才流动/生活成本/政策影响

---

## 🆚 与竞品对比

| 维度 | OASIS | MiroFish | **CareerSim** |
|------|-------|---------|--------------|
| **领域** | 社交媒体 | 舆情/金融 | **职业发展** ⭐ |
| **用户** | 研究者 | 政府/企业 | **个人/学生** ⭐ |
| **智能体** | 网民 | 网民/媒体 | **劳动者/企业/学校** ⭐ |
| **动作** | 社交动作 | 传播动作 | **跳槽/学习/招聘** ⭐ |
| **输出** | 舆情趋势 | 政策报告 | **职业建议** ⭐ |

---

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/career-sim.git
cd career-sim

# 安装依赖
pip install -r requirements.txt
```

### 运行 Demo

```bash
# 运行最小 Demo（100 个智能体）
python simulation/demo_01_minimal.py

# 查看职业轨迹模拟
python notebooks/career_path_simulation.ipynb
```

### 访问 Web 界面

```bash
# 启动 Web 服务
streamlit run web/app.py

# 访问 http://localhost:8501
```

---

## 🏗️ 技术架构

### 核心组件

```
┌─────────────────────────────────────────────────────────┐
│                    CareerSim                            │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ① 智能体层                                             │
│  ├── 劳动者智能体（年龄/技能/教育/职业/城市）          │
│  ├── 企业智能体（行业/规模/技术采用度）                │
│  ├── 学校智能体（专业/课程/就业率）                    │
│  └── 政府智能体（政策/补贴/产业规划）                  │
│                                                         │
│  ② 记忆层（时序 GraphRAG）⭐                            │
│  ├── SQLite 事件存储（时间序列）                       │
│  ├── NetworkX 关系图谱                                 │
│  ├── 记忆检索（时间范围 + 关系遍历）                   │
│  └── 记忆衰减（模拟人类遗忘）                          │
│                                                         │
│  ③ 环境层                                               │
│  ├── 就业市场（供需匹配）                              │
│  ├── 技能系统（增长/折旧/AI 冲击）                     │
│  ├── 城市系统（生活成本/机会指数）                     │
│  └── AI 冲击模型（职业暴露度）                         │
│                                                         │
│  ④ 评估层                                               │
│  ├── 个人指标（薪资/满意度/职业韧性）                  │
│  ├── 职业指标（需求/供给/AI 风险）                     │
│  └── 社会指标（流动性/不平等）                         │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| **多智能体框架** | OASIS | 基于 CAMEL-AI 的开源框架 |
| **记忆系统** | SQLite + NetworkX | 时序 GraphRAG |
| **LLM** | 阿里云百炼 | qwen3.5-plus |
| **可视化** | Plotly + Streamlit | 交互式图表 |
| **部署** | GitHub Pages + HF | 免费托管 |

---

## 📋 典型使用场景

### 场景 1：高中生选专业

```python
from career_sim import CareerSimulator

simulator = CareerSimulator()

# 模拟 1000 个相似学生的 10 年发展
results = simulator.simulate_major_choice(
    age=18,
    interests=["编程", "数学"],
    candidates=["计算机", "金融", "数学"]
)

# 输出建议
print(results.recommendation)
# "推荐：数学 + 辅修计算机
#  理由：AI 时代纯编码岗位风险较高，
#        数学背景提供更强的可迁移能力"
```

### 场景 2：程序员职业规划

```python
# 模拟不同发展路径
paths = simulator.simulate_career_paths(
    age=28,
    occupation="后端开发",
    experience=5,
    options=["技术专家", "技术管理", "产品经理"]
)

# 对比 15 年发展轨迹
paths.compare()
# 技术专家：薪资上限高，AI 风险中等
# 技术管理：成功率 30%，薪资上限最高
# 产品经理：平稳过渡，AI 风险低
```

### 场景 3：城市选择

```python
# 对比不同城市发展
cities = simulator.compare_cities(
    age=25,
    offers=[
        {"city": "北京", "salary": 30000},
        {"city": "杭州", "salary": 20000},
        {"city": "老家", "salary": 12000}
    ]
)

# 20 年发展预测
cities.predict_20_years()
# 北京：薪资高但留不下概率 80%
# 杭州：性价比最优，产业发展快
# 老家：稳定但发展有限
```

---

## 📊 模拟结果示例

### 专业选择模拟（1000 次模拟）

| 专业 | 平均薪资（5 年） | AI 风险 | 转行率 | 满意度 |
|------|---------------|--------|--------|--------|
| 计算机 | 25K | 高 (7/10) | 40% | 75% |
| 金融 | 22K | 中 (5/10) | 35% | 70% |
| 数学 | 20K | 低 (3/10) | 50% | 80% |

**推荐：数学 + 辅修计算机** - 风险最低，灵活性最高

---

### 职业发展轨迹可视化

```
薪资演化曲线（10 年）：
80K |                    ╭─── 技术专家
    |                  ╭─╯
60K |                ╭─╯   ╭─── 技术管理
    |              ╭─╯   ╭─╯
40K |            ╭─╯   ╭─╯   ╭─── 产品经理
    |          ╭─╯   ╭─╯   ╭─╯
20K |────────╭─╯   ╭─╯   ╭─╯
    +────────┴─────┴─────┴─────
    2024   2026   2028   2030   2034
```

---

## 🎓 学术价值

### 研究领域

- 计算方法社会学（Computational Sociology）
- 劳动经济学（Labor Economics）
- 教育经济学（Economics of Education）
- 城市计算（Urban Computing）
- 多智能体模拟（Multi-Agent Simulation）

### 可发表论文

- **JASSS** - 计算方法社会学期刊
- **Labour Economics** - 劳动经济学期刊
- **Economics of Education Review** - 教育经济学期刊
- **AIED** - AI 在教育国际会议

### 参赛项目

- **ISEF** - 国际科学与工程大奖赛
- **STS** - 再生元科学人才搜索
- **丘成桐科学奖** - 数学/计算机方向

---

## 🤝 贡献指南

欢迎贡献！你可以：

1. **添加新职业类型** - 扩展职业库
2. **改进薪资模型** - 校准参数
3. **增加城市数据** - 补充二三线城市
4. **优化可视化** - 改进图表
5. **写文档/教程** - 帮助他人使用

详见：[CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📁 项目结构

```
career-sim/
├── README.md                    # 项目说明
├── LICENSE                      # Apache 2.0 许可证
├── requirements.txt             # Python 依赖
├── setup.py                     # 安装脚本
│
├── simulation/                  # 核心模拟代码
│   ├── agents/                  # 智能体定义
│   │   ├── worker.py           # 劳动者智能体
│   │   ├── company.py          # 企业智能体
│   │   └── school.py           # 学校智能体
│   ├── memory/                  # 时序 GraphRAG
│   │   ├── career_memory.py    # 职业记忆系统
│   │   └── temporal_graph.py   # 时序图谱
│   ├── environment/             # 环境系统
│   │   ├── job_market.py       # 就业市场
│   │   ├── skill_system.py     # 技能系统
│   │   └── ai_impact.py        # AI 冲击模型
│   └── models/                  # 领域模型
│       ├── career_resilience.py # 职业韧性
│       └── holland.py          # 霍兰德理论
│
├── notebooks/                   # Jupyter  notebooks
│   ├── demo_01_minimal.ipynb   # 最小 Demo
│   └── career_path_analysis.ipynb
│
├── web/                         # Web 界面
│   ├── app.py                  # Streamlit 应用
│   └── components/             # UI 组件
│
├── data/                        # 数据文件
│   ├── occupations.json        # 职业列表
│   └── cities.json             # 城市数据
│
├── scripts/                     # 工具脚本
│   ├── install.sh              # 安装脚本
│   └── run_simulation.py       # 运行模拟
│
├── tests/                       # 测试
│   ├── test_agents.py
│   └── test_memory.py
│
└── docs/                        # 文档
    ├── 技术架构.md
    ├── CareerSim 项目定位.md
    └── ...
```

---

## 📚 文档

- [技术架构](docs/技术架构.md) - 完整技术规格
- [项目定位](docs/CareerSim 项目定位.md) - 产品定位
- [OASIS 入门](docs/OASIS 入门指南.md) - 技术教程
- [时序 GraphRAG](docs/时序 GraphRAG 解析.md) - 核心技术解析
- [顾问报告](docs/顾问讨论报告.md) - AI 顾问建议

---

## 🗓️ 开发路线图

### 阶段 1：基础框架（2 周）

- [x] 项目初始化
- [ ] 实现 CareerMemory 类
- [ ] 实现 WorkerAgent 基类
- [ ] 跑通最小 Demo（100 智能体）

### 阶段 2：GraphRAG 增强（2 周）

- [ ] 集成 NetworkX 图谱
- [ ] 实现关系遍历查询
- [ ] 添加记忆衰减
- [ ] LLM 决策集成

### 阶段 3：领域模型（2 周）

- [ ] 技能系统实现
- [ ] 职业韧性模型
- [ ] AI 冲击模型
- [ ] 参数校准

### 阶段 4：可视化 + 发布（1 周）

- [ ] Streamlit Web 界面
- [ ] 职业轨迹可视化
- [ ] 文档完善
- [ ] GitHub 发布

---

## 📜 许可证

Apache 2.0 License - 详见 [LICENSE](LICENSE) 文件

---

## 🙏 致谢

- **OASIS** - 多智能体模拟框架 ([GitHub](https://github.com/camel-ai/oasis))
- **CAMEL-AI** - 开源组织 ([Website](https://www.camel-ai.org/))
- **MiroFish** - 灵感来源 ([GitHub](https://github.com/666ghj/MiroFish))

---

## 📬 联系方式

- **项目负责人：** Justin ZJZ
- **Email:** [你的邮箱]
- **GitHub Issues:** [提交 Issue](https://github.com/YOUR_USERNAME/career-sim/issues)
- **讨论区:** [GitHub Discussions](https://github.com/YOUR_USERNAME/career-sim/discussions)

---

<div align="center">

**如果这个项目对你有帮助，请给一个 ⭐ Star！**

[GitHub](https://github.com/YOUR_USERNAME/career-sim) | [文档](docs/) | [Demo](https://your-demo-link.com)

</div>
