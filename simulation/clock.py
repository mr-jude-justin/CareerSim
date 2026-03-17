"""
模拟时钟

所有 Agent 事件时间戳统一使用 SimClock，
避免 datetime.now() 导致模拟时序失效。

1 轮 = 1 个月的模拟时间
"""

from datetime import datetime, timedelta


class SimClock:
    """
    全局模拟时钟：1 轮 = 1 个月

    使用方式：
        clock = SimClock(start_year=2026)
        clock.now()    → datetime(2026, 1, 1)
        clock.tick()
        clock.now()    → datetime(2026, 2, 1)
    """

    def __init__(self, start_year: int = 2026):
        self.round = 0
        self.sim_date = datetime(start_year, 1, 1)

    def tick(self):
        """推进一轮（+1 个月）"""
        self.round += 1
        self.sim_date += timedelta(days=30)

    def now(self) -> datetime:
        """当前模拟时间（替代 datetime.now()）"""
        return self.sim_date

    def months_since(self, past_date: datetime) -> int:
        """计算模拟时间间隔（月数）"""
        delta = self.sim_date - past_date
        return max(0, delta.days // 30)

    def year(self) -> int:
        return self.sim_date.year

    def month(self) -> int:
        return self.sim_date.month

    def __repr__(self):
        return f"SimClock(round={self.round}, date={self.sim_date.strftime('%Y-%m')})"
