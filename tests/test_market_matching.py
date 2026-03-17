"""
Phase 1 核心单元测试（测试先行）

三个核心场景验证市场匹配算法的正确性：
1. 满岗匹配：技能最强的人拿到最好岗位
2. 岗位不足：多余求职者状态为 UNEMPLOYED
3. AI 冲击：高风险岗位裁员率上升
"""

import pytest
from simulation.clock import SimClock
from simulation.agents.worker import WorkerAgent, WorkerStatus
from simulation.agents.company import CompanyAgent, JobSlot
from simulation.market import LaborMarket


class TestMarketMatching:
    """测试1：满岗匹配 — 技能最强的人拿到最好岗位"""

    def test_best_skill_gets_best_job(self):
        """技能匹配度最高的 Worker 应优先录用"""
        clock = SimClock()

        # 3 个 Worker，Python 技能不同
        strong = WorkerAgent({"id": "w1", "name": "强者", "skills": {"Python": 0.9}}, clock)
        medium = WorkerAgent({"id": "w2", "name": "中者", "skills": {"Python": 0.5}}, clock)
        weak   = WorkerAgent({"id": "w3", "name": "弱者", "skills": {"Python": 0.2}}, clock)

        # 1 个岗位，只需要 Python
        company = CompanyAgent({"id": "c1", "name": "科技公司", "slots": [
            JobSlot(required_skills={"Python": 0.6}, salary=30000)
        ]}, clock)

        market = LaborMarket(clock)
        market.add_workers([strong, medium, weak])
        market.add_companies([company])
        market.match()

        # 只有强者满足要求（0.9 >= 0.6），应该被录用
        assert strong.status == WorkerStatus.EMPLOYED
        assert strong.company == "c1"
        assert medium.status == WorkerStatus.UNEMPLOYED
        assert weak.status == WorkerStatus.UNEMPLOYED


class TestUnemployment:
    """测试2：岗位不足 — 多余求职者状态为 UNEMPLOYED"""

    def test_excess_workers_remain_unemployed(self):
        """岗位数 < 求职人数时，多余的人保持 UNEMPLOYED"""
        clock = SimClock()

        # 5 个同等技能的 Worker
        workers = [
            WorkerAgent({"id": f"w{i}", "name": f"Worker{i}", "skills": {"Java": 0.7}}, clock)
            for i in range(5)
        ]

        # 只有 2 个岗位
        company = CompanyAgent({"id": "c1", "name": "互联网公司", "slots": [
            JobSlot(required_skills={"Java": 0.6}, salary=25000),
            JobSlot(required_skills={"Java": 0.6}, salary=25000),
        ]}, clock)

        market = LaborMarket(clock)
        market.add_workers(workers)
        market.add_companies([company])
        market.match()

        employed = [w for w in workers if w.status == WorkerStatus.EMPLOYED]
        unemployed = [w for w in workers if w.status == WorkerStatus.UNEMPLOYED]

        assert len(employed) == 2
        assert len(unemployed) == 3


class TestAIShock:
    """测试3：AI 冲击 — 高风险岗位裁员率上升"""

    def test_high_risk_workers_get_fired_after_shock(self):
        """AI 冲击后，automation_risk 高的岗位裁员率应显著上升"""
        clock = SimClock()

        # 高风险 Worker（纯数据录入）
        high_risk = WorkerAgent({
            "id": "w1", "name": "数据录入员",
            "skills": {"数据录入": 0.8},
            "automation_risk": 0.9
        }, clock)

        # 低风险 Worker（AI 工程师）
        low_risk = WorkerAgent({
            "id": "w2", "name": "AI工程师",
            "skills": {"机器学习": 0.8},
            "automation_risk": 0.1
        }, clock)

        # 两人都有工作
        high_risk.status = WorkerStatus.EMPLOYED
        high_risk.company = "c1"
        low_risk.status = WorkerStatus.EMPLOYED
        low_risk.company = "c1"

        # 企业所在行业设为"数据处理"，与冲击行业匹配
        company = CompanyAgent({"id": "c1", "name": "传统企业", "industry": "数据处理", "slots": []}, clock)
        company.workers = [high_risk, low_risk]

        market = LaborMarket(clock)
        market.add_workers([high_risk, low_risk])
        market.add_companies([company])

        # 触发 AI 冲击（强度 1.0，确保 automation_risk=0.9 的 Worker 必然被裁）
        shock = {
            "trigger": True,
            "affected_industries": ["数据处理"],
            "shock_intensity": 1.0,
            "duration_rounds": 6
        }
        market.apply_ai_shock(shock)

        # 高风险 Worker 应被裁员（automation_risk=0.9，概率=1.0×0.9=90%，强度1.0时必然触发）
        # 低风险 Worker（automation_risk=0.1）应大概率保留
        assert high_risk.status in (WorkerStatus.UNEMPLOYED, WorkerStatus.RETRAINING)
        assert low_risk.status == WorkerStatus.EMPLOYED
