"""
劳动力市场（供需匹配）

核心算法：
1. 每轮收集所有 UNEMPLOYED Worker 和空缺 JobSlot
2. 按技能匹配分数排序，贪心匹配（分数最高者优先录用）
3. AI 冲击：按 automation_risk 触发企业裁员
"""

from typing import List, Dict, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from simulation.clock import SimClock
    from simulation.agents.worker import WorkerAgent
    from simulation.agents.company import CompanyAgent, JobSlot


class LaborMarket:
    """
    劳动力市场

    每轮执行：match() → 匹配空缺岗位和求职者
    冲击时执行：apply_ai_shock() → 触发企业裁员
    """

    def __init__(self, clock: "SimClock"):
        self.clock = clock
        self.workers: List["WorkerAgent"] = []
        self.companies: List["CompanyAgent"] = []

    def add_workers(self, workers: List["WorkerAgent"]):
        self.workers.extend(workers)

    def add_companies(self, companies: List["CompanyAgent"]):
        self.companies.extend(companies)

    def match(self):
        """
        供需匹配（贪心算法）

        流程：
        1. 收集所有空缺槽 + 所有求职中的 Worker
        2. 对每个空缺槽，找出所有满足技能要求的候选人
        3. 按匹配分数降序录用（最优先被录用）
        4. 已录用的 Worker 不再参与其他匹配

        时间复杂度：O(slots × workers)，适合 200 agents 规模
        """
        from simulation.agents.worker import WorkerStatus

        # 收集求职者（UNEMPLOYED 状态）
        job_seekers = [w for w in self.workers if w.status == WorkerStatus.UNEMPLOYED]

        # 收集所有空缺槽（按岗位薪资降序，薪资高的岗位先匹配）
        open_slots: List[tuple] = []  # (slot, company)
        for company in self.companies:
            for slot in company.open_slots:
                open_slots.append((slot, company))
        open_slots.sort(key=lambda x: x[0].salary, reverse=True)

        matched_worker_ids = set()

        for slot, company in open_slots:
            if not job_seekers:
                break

            # 找出满足该岗位要求的候选人，按匹配分排序
            candidates = [
                (w, w.skill_match_score(slot.required_skills))
                for w in job_seekers
                if w.id not in matched_worker_ids
                   and w.skill_match_score(slot.required_skills) > 0
            ]

            if not candidates:
                continue

            # 录用匹配分最高的候选人
            candidates.sort(key=lambda x: x[1], reverse=True)
            best_worker, score = candidates[0]

            company.fill_slot(slot, best_worker)
            matched_worker_ids.add(best_worker.id)

        return {
            "matched": len(matched_worker_ids),
            "total_seekers": len(job_seekers),
            "open_slots": len(open_slots),
        }

    def apply_ai_shock(self, shock: Dict):
        """
        执行 AI 冲击：触发企业裁员

        shock 格式：
        {
            "trigger": True,
            "affected_industries": ["制造业", "数据处理"],
            "shock_intensity": 0.7,
            "duration_rounds": 6
        }
        """
        if not shock.get("trigger"):
            return

        intensity = shock.get("shock_intensity", 0.5)
        affected = shock.get("affected_industries", [])

        total_fired = 0
        for company in self.companies:
            # 只影响受冲击行业（空列表表示全行业）
            if affected and company.industry not in affected:
                continue
            fired = company.layoff_by_ai_shock(shock_intensity=intensity)
            total_fired += len(fired)

        return {"total_fired": total_fired, "shock_intensity": intensity}

    def market_stats(self) -> Dict:
        """当前市场统计（用于 AIShockJudge 判断）"""
        from simulation.agents.worker import WorkerStatus

        total = len(self.workers)
        unemployed = sum(1 for w in self.workers if w.status == WorkerStatus.UNEMPLOYED)
        employed = total - unemployed

        salaries = [w.salary for w in self.workers if w.status != WorkerStatus.UNEMPLOYED]
        avg_salary = sum(salaries) / len(salaries) if salaries else 0

        avg_auto_risk = sum(w.automation_risk for w in self.workers) / total if total else 0

        open_slots = sum(len(c.open_slots) for c in self.companies)

        return {
            "total_workers": total,
            "unemployment_rate": unemployed / total if total else 0,
            "employed_count": employed,
            "avg_salary": avg_salary,
            "avg_automation_risk": avg_auto_risk,
            "open_slots": open_slots,
            "job_openings": open_slots,
            "market_median_salary": avg_salary,
            "months_elapsed": self.clock.round,
        }
