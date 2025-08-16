#!/usr/bin/env python3
"""
CrewAI通訊橋接器
解決AI無法互相通訊的核心問題 - 重建CrewAI協作機制
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class AgentRole(Enum):
    """AI智體角色定義"""
    MANAGER = "manager"           # 專案經理
    ARCHITECT = "architect"       # 架構師
    DEVELOPER = "developer"       # 開發者
    TESTER = "tester"            # 測試員
    ANALYST = "analyst"          # 分析師
    COORDINATOR = "coordinator"   # 協調員

class TaskStatus(Enum):
    """任務狀態"""
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class AIAgent:
    """AI智體定義"""
    id: str
    name: str
    role: AgentRole
    capabilities: List[str]
    status: str = "available"
    current_task: Optional[str] = None
    communication_endpoint: Optional[str] = None
    
class Task:
    """任務定義"""
    def __init__(self, task_id: str, title: str, description: str, 
                 required_role: AgentRole, priority: int = 5):
        self.task_id = task_id
        self.title = title
        self.description = description
        self.required_role = required_role
        self.priority = priority
        self.status = TaskStatus.PENDING
        self.assigned_agent = None
        self.created_at = datetime.now()
        self.result = None

class CrewAICommunicationBridge:
    """CrewAI通訊橋接器 - 重建AI間通訊機制"""
    
    def __init__(self):
        self.agents: Dict[str, AIAgent] = {}
        self.tasks: Dict[str, Task] = {}
        self.communication_channels = {}
        self.collaboration_sessions = {}
        
        # 註冊一個系統智體，用於發送系統消息
        self.register_agent(AIAgent("system", "System", AgentRole.COORDINATOR, ["system_notifications"]))
        
    def register_agent(self, agent: AIAgent) -> bool:
        """註冊AI智體到協作系統"""
        try:
            self.agents[agent.id] = agent
            
            # 建立通訊通道
            self.communication_channels[agent.id] = {
                "inbox": [],
                "outbox": [],
                "status": "active",
                "last_heartbeat": datetime.now()
            }
            
            logger.info(f"✅ AI智體已註冊: {agent.name} ({agent.role.value})")
            return True
            
        except Exception as e:
            logger.error(f"❌ AI智體註冊失敗: {e}")
            return False
    
    def create_task(self, title: str, description: str, required_role: AgentRole, 
                   priority: int = 5) -> str:
        """創建新任務"""
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.tasks)}"
        
        task = Task(task_id, title, description, required_role, priority)
        self.tasks[task_id] = task
        
        logger.info(f"📋 新任務已創建: {title} (需要: {required_role.value})")
        return task_id
    
    def assign_task(self, task_id: str, agent_id: Optional[str] = None) -> bool:
        """分配任務給AI智體"""
        if task_id not in self.tasks:
            logger.error(f"❌ 任務不存在: {task_id}")
            return False
        
        task = self.tasks[task_id]
        
        # 如果沒有指定智體，自動選擇最適合的
        if not agent_id:
            agent_id = self._find_best_agent_for_task(task)
        
        if not agent_id or agent_id not in self.agents:
            logger.error(f"❌ 找不到合適的AI智體執行任務: {task.title}")
            return False
        
        agent = self.agents[agent_id]
        
        # 檢查智體是否可用
        if agent.status != "available":
            logger.warning(f"⚠️ AI智體 {agent.name} 當前不可用")
            return False
        
        # 分配任務
        task.status = TaskStatus.ASSIGNED
        task.assigned_agent = agent_id
        agent.current_task = task_id
        agent.status = "busy"
        
        # 發送任務通知
        self._send_message(agent_id, {
            "type": "task_assignment",
            "task_id": task_id,
            "title": task.title,
            "description": task.description,
            "priority": task.priority
        })
        
        logger.info(f"✅ 任務已分配: {task.title} → {agent.name}")
        return True
    
    def _find_best_agent_for_task(self, task: Task) -> Optional[str]:
        """為任務找到最適合的AI智體"""
        suitable_agents = [
            agent for agent in self.agents.values()
            if agent.role == task.required_role and agent.status == "available"
        ]
        
        if not suitable_agents:
            # 如果沒有完全匹配的，找相關角色
            suitable_agents = [
                agent for agent in self.agents.values()
                if agent.status == "available"
            ]
        
        # 按優先級排序（這裡可以加入更複雜的匹配邏輯）
        if suitable_agents:
            return suitable_agents[0].id
        
        return None
    
    def send_agent_message(self, from_agent_id: str, to_agent_id: str, 
                          message: Dict[str, Any]) -> bool:
        """AI智體間發送消息"""
        try:
            if from_agent_id not in self.agents or to_agent_id not in self.agents:
                logger.error("❌ 發送方或接收方AI智體不存在")
                return False
            
            # 添加消息元數據
            message_with_metadata = {
                "from": from_agent_id,
                "to": to_agent_id,
                "timestamp": datetime.now().isoformat(),
                "message_id": f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "content": message
            }
            
            # 發送到接收方收件箱
            self.communication_channels[to_agent_id]["inbox"].append(message_with_metadata)
            
            # 添加到發送方發件箱
            self.communication_channels[from_agent_id]["outbox"].append(message_with_metadata)
            
            from_agent = self.agents[from_agent_id]
            to_agent = self.agents[to_agent_id]
            
            logger.info(f"💬 消息已發送: {from_agent.name} → {to_agent.name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ 消息發送失敗: {e}")
            return False
    
    def _send_message(self, agent_id: str, message: Dict[str, Any]):
        """系統向AI智體發送消息"""
        self.send_agent_message("system", agent_id, message)
    
    def get_agent_messages(self, agent_id: str) -> List[Dict[str, Any]]:
        """獲取AI智體的消息"""
        if agent_id not in self.communication_channels:
            return []
        
        return self.communication_channels[agent_id]["inbox"].copy()
    
    def mark_messages_read(self, agent_id: str, message_ids: List[str]):
        """標記消息為已讀"""
        if agent_id not in self.communication_channels:
            return
        
        inbox = self.communication_channels[agent_id]["inbox"]
        self.communication_channels[agent_id]["inbox"] = [
            msg for msg in inbox if msg["message_id"] not in message_ids
        ]
    
    def complete_task(self, task_id: str, result: Any, agent_id: str) -> bool:
        """完成任務"""
        if task_id not in self.tasks:
            logger.error(f"❌ 任務不存在: {task_id}")
            return False
        
        task = self.tasks[task_id]
        agent = self.agents.get(agent_id)
        
        if not agent:
            logger.error(f"❌ AI智體不存在: {agent_id}")
            return False
        
        # 更新任務狀態
        task.status = TaskStatus.COMPLETED
        task.result = result
        
        # 釋放智體
        agent.current_task = None
        agent.status = "available"
        
        logger.info(f"✅ 任務已完成: {task.title} by {agent.name}")
        
        # 通知其他相關智體
        self._notify_task_completion(task, agent)
        
        return True
    
    def _notify_task_completion(self, task: Task, completing_agent: AIAgent):
        """通知任務完成"""
        notification = {
            "type": "task_completed",
            "task_id": task.task_id,
            "title": task.title,
            "completed_by": completing_agent.name,
            "result_summary": str(task.result)[:100] if task.result else "無結果"
        }
        
        # 通知所有其他智體
        for agent_id, agent in self.agents.items():
            if agent_id != completing_agent.id:
                self._send_message(agent_id, notification)
    
    def create_collaboration_session(self, session_name: str, 
                                   participant_ids: List[str]) -> str:
        """創建協作會話"""
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.collaboration_sessions[session_id] = {
            "name": session_name,
            "participants": participant_ids,
            "created_at": datetime.now(),
            "messages": [],
            "status": "active"
        }
        
        # 通知所有參與者
        for agent_id in participant_ids:
            self._send_message(agent_id, {
                "type": "collaboration_invite",
                "session_id": session_id,
                "session_name": session_name,
                "participants": [self.agents[pid].name for pid in participant_ids if pid in self.agents]
            })
        
        logger.info(f"🤝 協作會話已創建: {session_name} ({len(participant_ids)} 參與者)")
        return session_id
    
    def send_collaboration_message(self, session_id: str, from_agent_id: str, 
                                 message: str) -> bool:
        """在協作會話中發送消息"""
        if session_id not in self.collaboration_sessions:
            logger.error(f"❌ 協作會話不存在: {session_id}")
            return False
        
        session = self.collaboration_sessions[session_id]
        
        if from_agent_id not in session["participants"]:
            logger.error(f"❌ AI智體不在協作會話中: {from_agent_id}")
            return False
        
        # 添加消息到會話
        session_message = {
            "from": from_agent_id,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        session["messages"].append(session_message)
        
        # 通知所有其他參與者
        from_agent = self.agents[from_agent_id]
        for participant_id in session["participants"]:
            if participant_id != from_agent_id:
                self._send_message(participant_id, {
                    "type": "collaboration_message",
                    "session_id": session_id,
                    "from": from_agent.name,
                    "message": message
                })
        
        logger.info(f"💬 協作消息: {from_agent.name} 在 {session['name']} 中發言")
        return True
    
    def get_system_status(self) -> Dict[str, Any]:
        """獲取系統狀態"""
        return {
            "timestamp": datetime.now().isoformat(),
            "total_agents": len(self.agents),
            "available_agents": len([a for a in self.agents.values() if a.status == "available"]),
            "busy_agents": len([a for a in self.agents.values() if a.status == "busy"]),
            "total_tasks": len(self.tasks),
            "pending_tasks": len([t for t in self.tasks.values() if t.status == TaskStatus.PENDING]),
            "active_tasks": len([t for t in self.tasks.values() if t.status in [TaskStatus.ASSIGNED, TaskStatus.IN_PROGRESS]]),
            "completed_tasks": len([t for t in self.tasks.values() if t.status == TaskStatus.COMPLETED]),
            "active_sessions": len([s for s in self.collaboration_sessions.values() if s["status"] == "active"])
        }
    
    def get_agent_status(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """獲取AI智體狀態"""
        if agent_id not in self.agents:
            return None
        
        agent = self.agents[agent_id]
        channel = self.communication_channels.get(agent_id, {})
        
        return {
            "agent_id": agent_id,
            "name": agent.name,
            "role": agent.role.value,
            "status": agent.status,
            "current_task": agent.current_task,
            "capabilities": agent.capabilities,
            "unread_messages": len(channel.get("inbox", [])),
            "last_heartbeat": channel.get("last_heartbeat")
        }

# 使用示例和測試
async def demo_crewai_communication():
    """演示CrewAI通訊橋接器"""
    print("🤖 CrewAI通訊橋接器演示")
    print("=" * 50)
    
    # 創建通訊橋接器
    bridge = CrewAICommunicationBridge()
    
    # 註冊AI智體
    agents = [
        AIAgent("agent_001", "Alice專案經理", AgentRole.MANAGER, ["專案管理", "任務分配", "進度監控"]),
        AIAgent("agent_002", "Bob架構師", AgentRole.ARCHITECT, ["系統設計", "架構規劃", "技術決策"]),
        AIAgent("agent_003", "Carol開發者", AgentRole.DEVELOPER, ["程式開發", "代碼實現", "功能測試"]),
        AIAgent("agent_004", "Dave測試員", AgentRole.TESTER, ["測試設計", "品質保證", "缺陷追蹤"])
    ]
    
    for agent in agents:
        bridge.register_agent(agent)
    
    print(f"\n✅ 已註冊 {len(agents)} 個AI智體")
    
    # 創建任務
    task_ids = [
        bridge.create_task("設計系統架構", "為新專案設計整體架構", AgentRole.ARCHITECT, 9),
        bridge.create_task("實現核心功能", "開發系統核心功能模組", AgentRole.DEVELOPER, 8),
        bridge.create_task("編寫測試用例", "為核心功能編寫測試", AgentRole.TESTER, 7)
    ]
    
    print(f"✅ 已創建 {len(task_ids)} 個任務")
    
    # 分配任務
    for task_id in task_ids:
        bridge.assign_task(task_id)
    
    # AI智體間通訊
    bridge.send_agent_message("agent_002", "agent_003", {
        "type": "technical_discussion",
        "topic": "架構設計",
        "content": "請確認核心模組的接口設計"
    })
    
    # 創建協作會話
    session_id = bridge.create_collaboration_session(
        "專案啟動會議", 
        ["agent_001", "agent_002", "agent_003", "agent_004"]
    )
    
    # 協作會話中的討論
    bridge.send_collaboration_message(session_id, "agent_001", "大家好，我們開始專案啟動會議")
    bridge.send_collaboration_message(session_id, "agent_002", "架構設計已經準備好了")
    bridge.send_collaboration_message(session_id, "agent_003", "我可以開始核心功能開發")
    
    # 顯示系統狀態
    status = bridge.get_system_status()
    print(f"\n📊 系統狀態:")
    print(f"   🤖 總智體數: {status['total_agents']}")
    print(f"   ✅ 可用智體: {status['available_agents']}")
    print(f"   🔄 忙碌智體: {status['busy_agents']}")
    print(f"   📋 總任務數: {status['total_tasks']}")
    print(f"   ⏳ 待處理任務: {status['pending_tasks']}")
    print(f"   🔄 進行中任務: {status['active_tasks']}")
    print(f"   🤝 活躍協作會話: {status['active_sessions']}")
    
    print("\n🎉 CrewAI通訊橋接器演示完成！")
    print("✅ AI智體現在可以互相通訊和協作了！")

if __name__ == "__main__":
    asyncio.run(demo_crewai_communication())