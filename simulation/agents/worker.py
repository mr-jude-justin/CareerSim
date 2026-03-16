"""
劳动者智能体

职业发展社会模拟的核心智能体
"""

from datetime import datetime
from typing import Dict, List, Optional
import json


class WorkerAgent:
    """
    劳动者智能体
    
    模拟现实中的劳动者，具有教育背景、技能、职业经历等属性
    """
    
    def __init__(self, profile: Dict):
        """
        初始化劳动者智能体
        
        Args:
            profile: 智能体档案，包含基本信息
        """
        # 基本信息
        self.id = profile.get('id', f'worker_{id(self)}')
        self.name = profile.get('name', 'Anonymous')
        self.age = profile.get('age', 25)
        self.gender = profile.get('gender', 'other')
        
        # 教育背景
        self.education = profile.get('education', '本科')
        self.major = profile.get('major', '计算机')
        self.graduation_year = profile.get('graduation_year', 2024)
        
        # 技能系统
        self.skills: Dict[str, float] = profile.get('skills', {})
        # 技能熟练度范围：0.0 (新手) - 1.0 (专家)
        
        # 职业状态
        self.occupation = profile.get('occupation', '软件工程师')
        self.company = profile.get('company', None)
        self.city = profile.get('city', '北京')
        self.salary = profile.get('salary', 20000)  # 月薪
        
        # 心理状态
        self.satisfaction = 0.5  # 工作满意度 0-1
        self.stress = 0.3        # 压力水平 0-1
        self.ambition = 0.7      # 野心 0-1
        
        # 职业理论标签
        self.holland_code = profile.get('holland_code', 'IRC')  # 霍兰德代码
        self.career_anchor = profile.get('career_anchor', 'technical')  # 职业锚
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'education': self.education,
            'major': self.major,
            'skills': self.skills,
            'occupation': self.occupation,
            'company': self.company,
            'city': self.city,
            'salary': self.salary,
            'satisfaction': self.satisfaction,
            'holland_code': self.holland_code,
            'career_anchor': self.career_anchor
        }
    
    def learn_skill(self, skill_name: str, hours: int) -> float:
        """
        学习技能
        
        Args:
            skill_name: 技能名称
            hours: 学习时长（小时）
            
        Returns:
            新的熟练度
        """
        old_level = self.skills.get(skill_name, 0.0)
        # 每 1000 小时提升 0.1，上限 1.0
        new_level = min(1.0, old_level + hours / 10000)
        
        self.skills[skill_name] = new_level
        return new_level
    
    def job_hop(self, new_company: str, new_salary: float, 
                new_city: Optional[str] = None) -> Dict:
        """
        跳槽
        
        Args:
            new_company: 新公司
            new_salary: 新薪资
            new_city: 新城市（可选）
            
        Returns:
            跳槽事件记录
        """
        event = {
            'type': 'job_hop',
            'timestamp': datetime.now().isoformat(),
            'old_company': self.company,
            'new_company': new_company,
            'old_salary': self.salary,
            'new_salary': new_salary,
            'salary_change_percent': (new_salary - self.salary) / self.salary,
        }
        
        self.company = new_company
        self.salary = new_salary
        
        if new_city:
            event['old_city'] = self.city
            event['new_city'] = new_city
            self.city = new_city
        
        return event
    
    def __repr__(self):
        return f"WorkerAgent({self.name}, {self.age}岁，{self.occupation})"
