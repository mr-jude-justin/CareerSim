# 贡献指南

感谢你考虑为 CareerSim 做出贡献！

## 🎯 如何贡献

### 1. Fork 仓库

点击 GitHub 页面右上角的 "Fork" 按钮

### 2. 克隆仓库

```bash
git clone https://github.com/YOUR_USERNAME/career-sim.git
cd career-sim
```

### 3. 创建分支

```bash
git checkout -b feature/your-feature-name
```

### 4. 开发

- 编写代码
- 添加测试
- 更新文档

### 5. 提交

```bash
git add .
git commit -m "feat: add your feature description"
```

### 6. 推送

```bash
git push origin feature/your-feature-name
```

### 7. 创建 Pull Request

在 GitHub 上创建 Pull Request

---

## 📝 代码规范

### Python 代码风格

- 遵循 PEP 8
- 使用 Black 格式化
- 使用 Flake8 检查
- 使用 MyPy 类型检查

```bash
# 格式化代码
black .

# 检查代码
flake8 .

# 类型检查
mypy .
```

### Commit Message 规范

```
feat: 新功能
fix: 修复 bug
docs: 文档更新
style: 代码格式调整
refactor: 重构代码
test: 添加测试
chore: 构建/工具更新
```

示例：
```
feat: 添加劳动者智能体类
fix: 修复记忆衰减计算错误
docs: 更新 README 安装说明
```

---

## 🧪 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_memory.py

# 查看测试覆盖率
pytest --cov=career-sim
```

### 添加测试

在 `tests/` 目录下添加测试文件

```python
# tests/test_new_feature.py
def test_new_feature():
    assert new_feature() == expected_result
```

---

## 📚 文档

### 更新文档

- `README.md` - 项目说明
- `docs/` - 详细文档
- 代码注释 - 使用 docstring

### Docstring 规范

```python
def calculate_career_resilience(agent: WorkerAgent) -> float:
    """
    计算职业韧性（0-1）
    
    职业韧性 = 抗风险能力 + 转换成本
    
    Args:
        agent: 劳动者智能体
        
    Returns:
        职业韧性分数（0-1）
        
    Example:
        >>> agent = WorkerAgent(profile)
        >>> resilience = calculate_career_resilience(agent)
        >>> print(f"职业韧性：{resilience:.2f}")
    """
    pass
```

---

## 💡 贡献想法

### 代码开发

- [ ] 添加新职业类型
- [ ] 改进薪资模型
- [ ] 增加城市数据
- [ ] 优化可视化
- [ ] 性能优化

### 文档

- [ ] 完善 API 文档
- [ ] 添加使用示例
- [ ] 写教程
- [ ] 翻译文档

### 其他

- [ ] 报告 Bug
- [ ] 提出新功能建议
- [ ] 分享使用案例
- [ ] 推广项目

---

## 🙏 致谢

所有贡献者都会被记录在 [CONTRIBUTORS.md](CONTRIBUTORS.md) 中

感谢你的贡献！🎉
