"""
职业记忆系统 - 时序 GraphRAG 核心实现

为每个智能体提供带时间戳的记忆存储和检索
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path


class CareerMemory:
    """
    职业记忆系统
    
    使用 SQLite 存储时序事件，支持按时间范围检索
    """
    
    def __init__(self, agent_id: str, db_path: str = "career_sim.db"):
        """
        初始化记忆系统
        
        Args:
            agent_id: 智能体 ID
            db_path: SQLite 数据库路径
        """
        self.agent_id = agent_id
        self.db_path = db_path
        
        # 初始化数据库
        self._init_db()
    
    def _init_db(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建事件表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_data JSON NOT NULL,
                timestamp DATETIME NOT NULL,
                importance REAL DEFAULT 0.5,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建索引
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_agent_time 
            ON events(agent_id, timestamp)
        ''')
        
        conn.commit()
        conn.close()
    
    def add_event(self, event_type: str, data: Dict, 
                  timestamp: Optional[datetime] = None,
                  importance: float = 0.5):
        """
        添加事件到记忆
        
        Args:
            event_type: 事件类型 ('education'/'job'/'skill'/'migration')
            data: 事件数据
            timestamp: 时间戳（默认现在）
            importance: 重要性评分 0-1
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO events (agent_id, event_type, event_data, timestamp, importance)
            VALUES (?, ?, ?, ?, ?)
        ''', (self.agent_id, event_type, json.dumps(data, ensure_ascii=False), 
              timestamp.isoformat(), importance))
        
        conn.commit()
        conn.close()
    
    def get_history(self, 
                    start: Optional[datetime] = None,
                    end: Optional[datetime] = None,
                    event_types: Optional[List[str]] = None,
                    limit: Optional[int] = None) -> List[Dict]:
        """
        检索历史事件
        
        Args:
            start: 开始时间
            end: 结束时间
            event_types: 事件类型列表
            limit: 返回数量限制
            
        Returns:
            事件列表
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM events WHERE agent_id = ?"
        params = [self.agent_id]
        
        if start:
            query += " AND timestamp >= ?"
            params.append(start.isoformat())
        if end:
            query += " AND timestamp <= ?"
            params.append(end.isoformat())
        if event_types:
            placeholders = ",".join(["?"] * len(event_types))
            query += f" AND event_type IN ({placeholders})"
            params.extend(event_types)
        
        query += " ORDER BY timestamp ASC"
        
        if limit:
            query += " LIMIT ?"
            params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        # 转换为字典
        events = []
        for row in rows:
            events.append({
                'id': row[0],
                'agent_id': row[1],
                'event_type': row[2],
                'event_data': json.loads(row[3]),
                'timestamp': row[4],
                'importance': row[5],
                'created_at': row[6]
            })
        
        return events
    
    def get_career_path(self) -> Dict:
        """
        获取完整职业轨迹
        
        Returns:
            包含教育、工作、技能的完整轨迹
        """
        events = self.get_history()
        
        career_path = {
            'agent_id': self.agent_id,
            'education': [],
            'work_experience': [],
            'skills': [],
            'migrations': [],
            'timeline': []
        }
        
        for event in events:
            event_type = event['event_type']
            data = event['event_data']
            timestamp = event['timestamp']
            
            if event_type == 'education':
                career_path['education'].append(data)
            elif event_type == 'job':
                career_path['work_experience'].append(data)
            elif event_type == 'skill':
                career_path['skills'].append(data)
            elif event_type == 'migration':
                career_path['migrations'].append(data)
            
            career_path['timeline'].append({
                'timestamp': timestamp,
                'type': event_type,
                'summary': self._summarize_event(event)
            })
        
        return career_path
    
    def _summarize_event(self, event: Dict) -> str:
        """生成事件摘要"""
        event_type = event['event_type']
        data = event['event_data']
        
        if event_type == 'education':
            return f"毕业于{data.get('school', '未知')}，{data.get('major', '未知')}专业"
        elif event_type == 'job':
            return f"入职{data.get('company', '未知')}，薪资{data.get('salary', 0)/1000:.0f}K"
        elif event_type == 'skill':
            return f"技能{data.get('skill', '未知')}达到{data.get('level', 0)*100:.0f}%"
        elif event_type == 'migration':
            return f"迁往{data.get('to_city', '未知')}"
        else:
            return f"{event_type}: {data}"
    
    def decay(self, decay_rate: float = 0.95, days: int = 30):
        """
        记忆衰减
        
        Args:
            decay_rate: 衰减率
            days: 多少天前的事件开始衰减
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        cursor.execute('''
            UPDATE events 
            SET importance = importance * ?
            WHERE agent_id = ? AND timestamp < ?
        ''', (decay_rate, self.agent_id, cutoff_date))
        
        conn.commit()
        conn.close()
    
    def clear(self):
        """清空记忆"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM events WHERE agent_id = ?', (self.agent_id,))
        
        conn.commit()
        conn.close()
