"""
劳动者智能体

核心设计：
- 状态机：UNEMPLOYED → EMPLOYED → PROMOTED，含 RETRAINING
- 混合决策：普通轮用规则引擎（零 LLM），关键事件才调用 LLM
- 时间戳全部来自 SimClock，不使用 datetime.now()
"""

from enum import Enum
from typing import Dict, List, Optional, TYPE_CHECKING
from dataclasses import dataclass, field

if TYPE_CHECKING:
    from simulation.clock import SimClock
    from simulation.memory.career_memory import CareerMemory


class WorkerStatus(str, Enum):
    UNEMPLOYED = "UNEMPLOYED"
    EMPLOYED   = "EMPLOYED"
    PROMOTED   = "PROMOTED"
    RETRAINING = "RETRAINING"


# 合法的动作列表（状态守卫）
VALID_TRANSITIONS: Dict[str, List[str]] = {
    "UNEMPLOYED":  ["APPLY_JOB"],
    "EMPLOYED":    ["LEARN_SKILL", "RESIGN", "BUILD_RELATIONSHIP",
                    "COMPLETE_TASK", "GET_FIRED", "GET_PROMOTED"],
    "PROMOTED":    ["LEARN_SKILL", "RESIGN", "BUILD_RELATIONSHIP",
                    "COMPLETE_TASK", "GET_FIRED", "GET_PROMOTED"],  # 支持多次晋升
    "RETRAINING":  ["COMPLETE_TRAINING"],
}

# 状态转换结果表：(当前状态, 动作) → 新状态
TRANSITION_RESULT: Dict[tuple, str] = {
    ("UNEMPLOYED",  "APPLY_JOB"):          "EMPLOYED",
    ("EMPLOYED",    "GET_PROMOTED"):        "PROMOTED",
    ("EMPLOYED",    "GET_FIRED"):           "UNEMPLOYED",
    ("EMPLOYED",    "RESIGN"):              "UNEMPLOYED",
    ("PROMOTED",    "GET_PROMOTED"):        "PROMOTED",
    ("PROMOTED",    "GET_FIRED"):           "UNEMPLOYED",
    ("PROMOTED",    "RESIGN"):              "UNEMPLOYED",
    ("RETRAINING",  "COMPLETE_TRAINING"):   "UNEMPLOYED",
}

# 触发 LLM 决策的关键事件
KEY_EVENTS = {"PROMOTION_OPPORTUNITY", "LAYOFF_RISK", "JOB_OFFER", "AI_SHOCK", "CAREER_CROSSROADS"}


@dataclass
class Action:
    type: str
    params: Dict = field(default_factory=dict)


class WorkerAgent:
    """
    劳动者智能体

    决策层级：
        run_round() → [普通轮] routine_update() + rule_decide()
                    → [关键事件] routine_update() + llm_decide()
    """

    def __init__(self, profile: Dict, clock: "SimClock"):
        self.clock = clock

        # 基本信息
        self.id = profile.get("id", f"worker_{id(self)}")
        self.name = profile.get("name", "Anonymous")
        self.age = profile.get("age", 25)
        self._birth_round = clock.round  # 记录初始轮次，用于计算年龄增长

        # 教育背景
        self.education = profile.get("education", "本科")
        self.major = profile.get("major", "计算机")

        # 技能字典：{技能名: 熟练度 0.0-1.0}
        raw_skills = profile.get("skills", {})
        if isinstance(raw_skills, list):
            # 兼容简历解析出的 List[str]，默认熟练度 0.5
            self.skills: Dict[str, float] = {s: 0.5 for s in raw_skills}
        else:
            self.skills = dict(raw_skills)

        # 职业状态
        self.status = WorkerStatus.UNEMPLOYED
        self.occupation = profile.get("occupation", "软件工程师")
        self.company: Optional[str] = None
        self.city = profile.get("city", "北京")
        self.salary = profile.get("salary", 20000)
        self.months_in_role = 0

        # AI 冲击风险（0-1，由技能组合和行业决定）
        self.automation_risk = profile.get("automation_risk", 0.3)

        # 心理状态
        self.satisfaction = 0.5
        self.stress = 0.3
        self.ambition = profile.get("ambition", 0.7)

        # 职业理论标签
        self.holland_code = profile.get("holland_code", "IRC")
        self.career_anchor = profile.get("career_anchor", "technical")

        # 记忆（延迟初始化，避免循环导入）
        self._memory: Optional["CareerMemory"] = None

    # ──────────────────────────────────────────────
    # 状态机
    # ──────────────────────────────────────────────

    def guard(self, action: str) -> bool:
        """检查动作是否合法"""
        return action in VALID_TRANSITIONS.get(self.status.value, [])

    def transition(self, action: str) -> WorkerStatus:
        """执行状态转换（需先通过 guard）"""
        key = (self.status.value, action)
        new_status_str = TRANSITION_RESULT.get(key, self.status.value)
        self.status = WorkerStatus(new_status_str)
        return self.status

    def hire(self, company_id: str, salary: float):
        """被录用"""
        if not self.guard("APPLY_JOB"):
            raise ValueError(f"{self.name} 当前状态 {self.status} 不能被录用")
        self.company = company_id
        self.salary = salary
        self.months_in_role = 0
        self.satisfaction = 0.6
        self.transition("APPLY_JOB")

    def fire(self, reason: str = "layoff"):
        """被裁员"""
        if not self.guard("GET_FIRED"):
            return
        self.company = None
        self.months_in_role = 0
        self.satisfaction = 0.2
        self.stress = 0.8
        # AI 冲击裁员且高风险 → 进入培训而非直接失业
        if reason == "ai_shock" and self.automation_risk > 0.7:
            self.status = WorkerStatus.RETRAINING
        else:
            self.transition("GET_FIRED")

    def promote(self, salary_increase: float = 0.2):
        """晋升"""
        if not self.guard("GET_PROMOTED"):
            return
        self.salary *= (1 + salary_increase)
        self.months_in_role = 0
        self.satisfaction = min(1.0, self.satisfaction + 0.2)
        self.transition("GET_PROMOTED")

    # ──────────────────────────────────────────────
    # 决策层（混合引擎）
    # ──────────────────────────────────────────────

    def run_round(self, context: Dict, key_events: Optional[List[str]] = None) -> Action:
        """
        每轮决策入口（由 LaborMarket 调用）

        普通轮：routine_update() + rule_decide() → 零 LLM
        关键事件轮：routine_update() + llm_decide()（返回 NEEDS_LLM 信号）
        """
        self.routine_update(context)

        triggered = [e for e in (key_events or []) if e in KEY_EVENTS]
        if triggered:
            return self.llm_decide(context, triggered)
        return self.rule_decide(context)

    def routine_update(self, context: Dict):
        """普通轮：规则更新（无 LLM）"""
        # 技能增长（正在使用的技能）
        active_skills = context.get("active_skills", list(self.skills.keys())[:2])
        for skill in active_skills:
            if skill in self.skills:
                self.skills[skill] = min(1.0, self.skills[skill] + 0.01)

        # 技能折旧（高 AI 暴露度的技能）
        ai_exposure = context.get("ai_exposure", {})
        for skill, exposure in ai_exposure.items():
            if skill in self.skills and exposure > 0.7:
                self.skills[skill] = max(0.0, self.skills[skill] * 0.99)

        # 资历增长
        if self.status in (WorkerStatus.EMPLOYED, WorkerStatus.PROMOTED):
            self.months_in_role += 1

        # 满意度受压力影响
        if self.stress > 0.6:
            self.satisfaction = max(0.1, self.satisfaction - 0.01)

    def rule_decide(self, context: Dict) -> Action:
        """
        规则引擎决策（普通轮，零 LLM）

        优先级：
        1. 满意度极低 + 市场有机会 → 跳槽
        2. 有高折旧风险技能 → 学习新技能
        3. 薪资低于市场中位数 20% + 有机会 → 跳槽
        4. 否则 → 留下
        """
        market_median = context.get("market_median_salary", self.salary)
        job_openings = context.get("job_openings", 0)

        if self.status == WorkerStatus.UNEMPLOYED:
            if job_openings > 0:
                return Action("APPLY_JOB", {"target_salary": market_median})
            return Action("LEARN_SKILL", {"skill": self._pick_skill_to_learn(context)})

        if self.satisfaction < 0.3 and job_openings > 0:
            return Action("APPLY_JOB", {"target_salary": self.salary * 1.2})

        ai_exposure = context.get("ai_exposure", {})
        risky_skills = [s for s in self.skills if ai_exposure.get(s, 0) > 0.7]
        if risky_skills:
            safe_skill = self._pick_skill_to_learn(context)
            return Action("LEARN_SKILL", {"skill": safe_skill})

        if self.salary < market_median * 0.8 and job_openings > 0:
            return Action("APPLY_JOB", {"target_salary": market_median})

        return Action("STAY", {})

    def llm_decide(self, context: Dict, key_events: List[str]) -> Action:
        """
        LLM 决策（仅关键事件轮）
        实际 LLM 调用由上层 HybridEngine 执行，这里返回 NEEDS_LLM 信号
        """
        return Action("NEEDS_LLM", {"key_events": key_events, "context": context})

    # ──────────────────────────────────────────────
    # 技能操作
    # ──────────────────────────────────────────────

    def learn_skill(self, skill_name: str, hours: int = 10):
        """学习技能（每 10000 小时达到满级）"""
        old_level = self.skills.get(skill_name, 0.0)
        new_level = min(1.0, old_level + hours / 10000)
        self.skills[skill_name] = new_level

        if self._memory:
            self._memory.add_event("skill", {
                "skill": skill_name,
                "old_level": old_level,
                "new_level": new_level,
                "hours": hours
            }, sim_time=self.clock.now())

        return new_level

    def job_hop(self, new_company: str, new_salary: float, new_city: Optional[str] = None):
        """跳槽（由 LaborMarket 在匹配成功后调用）"""
        old_company = self.company
        old_salary = self.salary

        self.company = new_company
        self.salary = new_salary
        self.months_in_role = 0
        self.satisfaction = 0.65
        self.status = WorkerStatus.EMPLOYED

        if new_city:
            old_city = self.city
            self.city = new_city
            if self._memory:
                self._memory.add_event("migration", {
                    "from_city": old_city, "to_city": new_city, "reason": "job"
                }, sim_time=self.clock.now())

        if self._memory:
            change_pct = (new_salary - old_salary) / old_salary if old_salary else 0
            self._memory.add_event("job", {
                "company": new_company, "position": self.occupation,
                "salary": new_salary, "previous_company": old_company,
                "previous_salary": old_salary, "change_percent": round(change_pct, 3)
            }, sim_time=self.clock.now())

    # ──────────────────────────────────────────────
    # 辅助方法
    # ──────────────────────────────────────────────

    def skill_match_score(self, required: Dict[str, float]) -> float:
        """
        计算与岗位要求的匹配分数
        所有必要技能必须满足最低要求，否则返回 0
        超出要求的部分作为加分（决定在同等候选人中的优先级）
        """
        if not required:
            return 1.0
        for skill, min_level in required.items():
            if self.skills.get(skill, 0.0) < min_level:
                return 0.0
        total_excess = sum(
            self.skills.get(s, 0) - lvl
            for s, lvl in required.items()
        )
        return 1.0 + total_excess / len(required)

    def _pick_skill_to_learn(self, context: Dict) -> str:
        """选择要学习的技能（优先高需求、低 AI 风险）"""
        market_skills = context.get("hot_skills", [])
        ai_exposure = context.get("ai_exposure", {})
        for skill in market_skills:
            if ai_exposure.get(skill, 0) < 0.5:
                return skill
        return market_skills[0] if market_skills else "AI应用"

    def current_age(self) -> int:
        """根据模拟轮次计算当前年龄"""
        months_passed = self.clock.round - self._birth_round
        return self.age + months_passed // 12

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "age": self.current_age(),
            "status": self.status.value,
            "occupation": self.occupation,
            "company": self.company,
            "city": self.city,
            "salary": self.salary,
            "skills": self.skills,
            "automation_risk": self.automation_risk,
            "satisfaction": self.satisfaction,
            "months_in_role": self.months_in_role,
        }

    def __repr__(self):
        return f"WorkerAgent({self.name}, {self.occupation}, {self.status.value})"
