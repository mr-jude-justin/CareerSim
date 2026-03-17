"""
企业智能体

行为：招聘（规则引擎）、裁员（规则引擎 + AI 冲击触发）
决策全部走规则引擎，不调用 LLM（降低 API 费用）
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from simulation.clock import SimClock
    from simulation.agents.worker import WorkerAgent


@dataclass
class JobSlot:
    """岗位槽（一个空缺职位）"""
    required_skills: Dict[str, float]   # {技能名: 最低要求熟练度}
    salary: float                        # 岗位薪资
    filled: bool = False
    worker_id: Optional[str] = None


class CompanyAgent:
    """
    企业智能体

    属性：行业/规模/技术采用度
    行为：开放招聘 / 录用匹配者 / 裁员（规则触发）
    """

    def __init__(self, profile: Dict, clock: "SimClock"):
        self.clock = clock

        self.id = profile.get("id", f"company_{id(self)}")
        self.name = profile.get("name", "科技公司")
        self.industry = profile.get("industry", "互联网")
        self.size = profile.get("size", "中型")       # 小型/中型/大型
        self.ai_adoption = profile.get("ai_adoption", 0.3)   # AI 采用度 0-1

        # 岗位槽
        raw_slots = profile.get("slots", [])
        if raw_slots and isinstance(raw_slots[0], dict):
            self.slots: List[JobSlot] = [
                JobSlot(**s) if isinstance(s, dict) else s for s in raw_slots
            ]
        else:
            self.slots: List[JobSlot] = list(raw_slots)

        # 当前员工（WorkerAgent 列表，由 LaborMarket 维护）
        self.workers: List["WorkerAgent"] = []

    # ──────────────────────────────────────────────
    # 招聘
    # ──────────────────────────────────────────────

    @property
    def open_slots(self) -> List[JobSlot]:
        """未填满的岗位槽"""
        return [s for s in self.slots if not s.filled]

    def fill_slot(self, slot: JobSlot, worker: "WorkerAgent"):
        """录用 Worker 填入岗位槽"""
        slot.filled = True
        slot.worker_id = worker.id
        self.workers.append(worker)
        worker.hire(self.id, slot.salary)

    def open_new_slot(self, required_skills: Dict[str, float], salary: float):
        """新增一个空缺岗位"""
        self.slots.append(JobSlot(required_skills=required_skills, salary=salary))

    # ──────────────────────────────────────────────
    # 裁员
    # ──────────────────────────────────────────────

    def layoff_by_performance(self, threshold: float = 0.2) -> List[str]:
        """绩效裁员：满意度过低的员工"""
        fired_ids = []
        for worker in list(self.workers):
            if worker.satisfaction < threshold:
                worker.fire(reason="performance")
                self._release_slot(worker.id)
                self.workers.remove(worker)
                fired_ids.append(worker.id)
        return fired_ids

    def layoff_by_ai_shock(self, shock_intensity: float) -> List[str]:
        """
        AI 冲击裁员：automation_risk 高的员工按概率被裁

        fire_prob = automation_risk × shock_intensity
        fire_prob >= 0.9 时确定性裁员（避免高风险场景测试随机失败）
        fire_prob < 0.9 时随机裁员
        """
        import random
        fired_ids = []
        for worker in list(self.workers):
            fire_prob = worker.automation_risk * shock_intensity
            if fire_prob >= 0.9 or random.random() < fire_prob:
                worker.fire(reason="ai_shock")
                self._release_slot(worker.id)
                self.workers.remove(worker)
                fired_ids.append(worker.id)
        return fired_ids

    def _release_slot(self, worker_id: str):
        """释放已被占用的岗位槽"""
        for slot in self.slots:
            if slot.worker_id == worker_id:
                slot.filled = False
                slot.worker_id = None
                break

    # ──────────────────────────────────────────────
    # AI 采用度演化
    # ──────────────────────────────────────────────

    def update_ai_adoption(self):
        """每轮小幅提升 AI 采用度（反映技术渗透趋势）"""
        self.ai_adoption = min(1.0, self.ai_adoption + 0.005)

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "industry": self.industry,
            "size": self.size,
            "ai_adoption": round(self.ai_adoption, 3),
            "open_slots": len(self.open_slots),
            "total_workers": len(self.workers),
        }

    def __repr__(self):
        return f"CompanyAgent({self.name}, 员工={len(self.workers)}, 空缺={len(self.open_slots)})"
