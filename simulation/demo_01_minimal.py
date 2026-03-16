"""
最小 Demo - 100 个智能体的职业模拟

展示 CareerSim 的核心功能
"""

from simulation.agents.worker import WorkerAgent
from simulation.memory.career_memory import CareerMemory
from datetime import datetime, timedelta
import random


def create_random_worker():
    """创建随机劳动者"""
    profiles = [
        {
            'name': f'Worker_{i}',
            'age': random.randint(22, 35),
            'education': random.choice(['本科', '硕士', '博士']),
            'major': random.choice(['计算机', '金融', '数学', '物理']),
            'occupation': random.choice(['软件工程师', '数据分析师', '产品经理']),
            'city': random.choice(['北京', '上海', '深圳', '杭州']),
            'salary': random.randint(15000, 40000),
        }
        for i in range(100)
    ]
    
    workers = []
    for profile in profiles:
        worker = WorkerAgent(profile)
        
        # 初始化记忆
        memory = CareerMemory(worker.id)
        
        # 添加教育经历
        memory.add_event(
            event_type='education',
            data={
                'school': f'{random.choice(["北大", "清华", "复旦"])}',
                'major': profile['major'],
                'degree': profile['education'],
                'graduation_year': 2024 - (profile['age'] - 22)
            },
            timestamp=datetime.now() - timedelta(days=random.randint(365, 3650))
        )
        
        # 添加工作经历
        memory.add_event(
            event_type='job',
            data={
                'company': f'Company_{random.randint(1, 100)}',
                'position': profile['occupation'],
                'salary': profile['salary']
            },
            timestamp=datetime.now() - timedelta(days=random.randint(30, 730))
        )
        
        workers.append(worker)
    
    return workers


def simulate_one_year(workers):
    """模拟一年的职业发展"""
    print("\n=== 开始模拟一年的职业发展 ===\n")
    
    for worker in workers:
        # 随机事件
        event_type = random.choice(['stay', 'job_hop', 'learn'])
        
        if event_type == 'job_hop':
            # 跳槽
            new_salary = worker.salary * random.uniform(1.1, 1.5)
            worker.job_hop(
                new_company=f'Company_{random.randint(1, 100)}',
                new_salary=new_salary
            )
            print(f"{worker.name} 跳槽了，新薪资：{new_salary/1000:.1f}K")
        
        elif event_type == 'learn':
            # 学习新技能
            skill = random.choice(['Python', 'AI', '机器学习', '管理'])
            hours = random.randint(100, 500)
            new_level = worker.learn_skill(skill, hours)
            print(f"{worker.name} 学习了 {skill}，熟练度：{new_level*100:.1f}%")
    
    print(f"\n✓ 模拟完成，共 {len(workers)} 个智能体")


def main():
    """主函数"""
    print("=" * 60)
    print("CareerSim 最小 Demo - 100 个智能体的职业模拟")
    print("=" * 60)
    
    # 创建智能体
    print("\n创建 100 个劳动者智能体...")
    workers = create_random_worker()
    print(f"✓ 创建了 {len(workers)} 个智能体")
    
    # 模拟
    simulate_one_year(workers)
    
    # 查看某个智能体的完整轨迹
    print("\n\n=== 查看 Worker_0 的完整职业轨迹 ===")
    worker_0 = workers[0]
    memory = CareerMemory(worker_0.id)
    career_path = memory.get_career_path()
    
    print(f"\n智能体：{worker_0.name}")
    print(f"年龄：{worker_0.age}岁")
    print(f"职业：{worker_0.occupation}")
    print(f"城市：{worker_0.city}")
    print(f"薪资：{worker_0.salary/1000:.1f}K")
    
    print("\n教育背景:")
    for edu in career_path['education']:
        print(f"  - {edu['school']} {edu['major']} ({edu['degree']})")
    
    print("\n工作经历:")
    for job in career_path['work_experience']:
        print(f"  - {job['company']} {job['position']} ({job['salary']/1000:.1f}K)")
    
    print("\n技能:")
    for skill_name, level in worker_0.skills.items():
        print(f"  - {skill_name}: {level*100:.1f}%")
    
    print("\n" + "=" * 60)
    print("Demo 完成！")
    print("=" * 60)
    print("\n下一步:")
    print("1. 查看 notebooks/ 获取更多示例")
    print("2. 运行 streamlit run web/app.py 查看 Web 界面")
    print("3. 阅读 docs/ 了解完整文档")


if __name__ == "__main__":
    main()
